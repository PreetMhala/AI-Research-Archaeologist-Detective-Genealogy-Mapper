"""
LangGraph-based Genealogy Analysis Pipeline.

This is the core brain of The Archaeologist.
It orchestrates multiple agents to analyze a new paper and find its place in history.
"""
from typing import TypedDict, List, Optional, Annotated
from langgraph.graph import StateGraph, END
import operator
import asyncio

from app.models.schemas import (
    Paper, Edge, PaperDNA, EdgeType, NodeType, AnalysisResponse
)
from app.core.gemini_client import get_gemini_client
from app.core.pdf_processor import get_pdf_processor, PDFProcessor
from app.core.vector_store import get_vector_store
from app.core.semantic_scholar import get_semantic_scholar_client
from app.core.serper_client import get_serper_client


# ============================================================================
# STATE DEFINITION
# ============================================================================

class GenealogyState(TypedDict):
    """State that flows through the genealogy analysis graph."""
    # Input
    pdf_bytes: bytes
    
    # Extracted from PDF
    raw_text: str
    paper: Optional[Paper]
    images: List[tuple]  # (page_num, image_bytes)
    
    # DNA Analysis
    dna: Optional[PaperDNA]
    
    # Candidate Search
    candidates: List[dict]  # Papers from vector search
    bridge_candidates: List[dict]  # Papers from Semantic Scholar
    
    # Relationship Analysis
    edges: Annotated[List[Edge], operator.add]  # Accumulate edges
    discovered_papers: Annotated[List[Paper], operator.add]  # Ghost nodes
    
    # Final Output
    reasoning: str
    error: Optional[str]


# ============================================================================
# AGENT NODES
# ============================================================================

async def extractor_node(state: GenealogyState) -> dict:
    """
    Agent A: The Extractor
    Reads the PDF and extracts basic metadata + full text.
    """
    pdf_processor = get_pdf_processor()
    
    try:
        # Extract text and images
        text = pdf_processor.extract_text(state["pdf_bytes"])
        images = pdf_processor.extract_images(state["pdf_bytes"])
        
        # Create paper object with basic metadata
        paper = pdf_processor.process_pdf(state["pdf_bytes"], NodeType.USER)
        
        return {
            "raw_text": text,
            "paper": paper,
            "images": images,
        }
    except Exception as e:
        return {"error": f"PDF extraction failed: {str(e)}"}


async def dna_analyzer_node(state: GenealogyState) -> dict:
    """
    Agent B: The DNA Analyzer
    Uses Gemini to extract the 'DNA Fingerprint' from the paper.
    Now also classifies domain, sub_domain, and generates topic weights.
    """
    if state.get("error"):
        return {}
    
    gemini = get_gemini_client()
    
    try:
        dna_dict = await gemini.extract_dna(state["raw_text"])
        
        # Extract DNA fields (exclude domain-related ones)
        dna = PaperDNA(
            villain=dna_dict.get("villain", "Could not extract"),
            hero=dna_dict.get("hero", "Could not extract"),
            outcome=dna_dict.get("outcome", "Could not extract"),
            key_concepts=dna_dict.get("key_concepts", [])
        )
        
        # Update paper with DNA and domain classification
        paper = state["paper"]
        paper.dna = dna
        
        # Set domain classification from Gemini
        paper.domain = dna_dict.get("domain", "LLM")
        paper.sub_domain = dna_dict.get("sub_domain", "General")
        paper.topic_weights = dna_dict.get("topic_weights", {})
        
        # Use sub_domain as problem_cluster (for backwards compatibility)
        paper.problem_cluster = paper.sub_domain or "General"
        
        return {"dna": dna, "paper": paper}
    except Exception as e:
        return {"error": f"DNA extraction failed: {str(e)}"}


async def surveyor_node(state: GenealogyState) -> dict:
    """
    Agent C: The Surveyor (Librarian)
    Searches the vector database for semantically similar papers.
    """
    if state.get("error"):
        return {}
    
    vector_store = get_vector_store()
    dna = state["dna"]
    
    # Build query from DNA
    query_parts = []
    if dna:
        query_parts.append(f"Problem: {dna.villain}")
        query_parts.append(f"Method: {dna.hero}")
        query_parts.extend(dna.key_concepts)
    
    if state["paper"] and state["paper"].abstract:
        query_parts.append(state["paper"].abstract[:500])
    
    query = " ".join(query_parts)
    
    # Search both global and user collections
    candidates = vector_store.search_similar(
        query_text=query,
        n_results=10,
        include_global=True,
        include_user=True
    )
    
    return {"candidates": candidates}


async def detective_node(state: GenealogyState) -> dict:
    """
    Agent D: The Detective (Missing Link Finder)
    
    Enhanced with:
    1. Extract citations from uploaded PDF
    2. Look up cited papers via Semantic Scholar  
    3. Find bridge papers between year gaps
    4. Use Serper for web search fallback
    5. Use Gemini long-context to identify best bridge papers
    """
    if state.get("error"):
        return {}
    
    paper = state["paper"]
    dna = state["dna"]
    candidates = state.get("candidates", [])
    raw_text = state.get("raw_text", "")
    
    bridge_candidates = []
    cited_papers = []
    
    # =========================================================================
    # STEP 1: Extract citations from the uploaded PDF
    # =========================================================================
    try:
        pdf_citations = PDFProcessor.extract_references(raw_text)
        print(f"Extracted {len(pdf_citations)} citations from PDF")
    except Exception as e:
        print(f"Citation extraction error: {e}")
        pdf_citations = []
    
    # =========================================================================
    # STEP 2: Look up cited papers in Semantic Scholar
    # =========================================================================
    ss_client = get_semantic_scholar_client()
    
    for citation_title in pdf_citations[:10]:  # Limit to avoid rate limits
        try:
            results = await ss_client.search_paper(citation_title, limit=1)
            if results:
                cited_papers.append(results[0])
            await asyncio.sleep(0.3)  # Rate limiting
        except Exception as e:
            print(f"S2 lookup error for '{citation_title[:30]}...': {e}")
            continue
    
    print(f"Found {len(cited_papers)} cited papers in Semantic Scholar")
    
    # =========================================================================
    # STEP 3: Find bridge papers for year gaps
    # =========================================================================
    if candidates and dna and paper:
        # Find the oldest related paper
        oldest_candidate = min(candidates, key=lambda x: x.get("year", 9999), default=None)
        
        if oldest_candidate:
            year_gap = paper.year - oldest_candidate.get("year", paper.year)
            
            # Search for bridges if gap > 2 years
            if year_gap > 2:
                try:
                    s2_bridges = await ss_client.find_bridge_papers(
                        old_paper_title=oldest_candidate.get("title", ""),
                        new_paper_title=paper.title,
                        old_year=oldest_candidate.get("year", paper.year - 3),
                        new_year=paper.year,
                        concepts=dna.key_concepts[:3]
                    )
                    bridge_candidates.extend(s2_bridges)
                    print(f"Found {len(s2_bridges)} bridge papers from S2")
                except Exception as e:
                    print(f"Bridge search error: {e}")
    
    # =========================================================================
    # STEP 4: Serper fallback if S2 doesn't find enough bridges
    # =========================================================================
    if len(bridge_candidates) < 3 and dna:
        serper_client = get_serper_client()
        
        if serper_client.enabled:
            try:
                # Search for papers related to key concepts
                for concept in dna.key_concepts[:2]:
                    serper_results = await serper_client.find_missing_links_via_web(
                        concept=concept,
                        start_year=paper.year - 5,
                        end_year=paper.year - 1,
                        problem=dna.villain[:100]
                    )
                    
                    # Add Serper results that aren't already in bridge_candidates
                    existing_titles = {b.get("title", "").lower() for b in bridge_candidates}
                    for result in serper_results:
                        if result["title"].lower() not in existing_titles:
                            bridge_candidates.append(result)
                            existing_titles.add(result["title"].lower())
                
                print(f"Added {len(serper_results)} papers from Serper")
            except Exception as e:
                print(f"Serper fallback error: {e}")
    
    # =========================================================================
    # STEP 5: Use Gemini long-context to rank bridge papers
    # =========================================================================
    if len(bridge_candidates) > 5 and dna:
        gemini = get_gemini_client()
        
        try:
            # Build abstracts for long-context analysis
            candidate_abstracts = []
            for i, bridge in enumerate(bridge_candidates[:30]):  # Limit to 30
                candidate_abstracts.append({
                    "id": bridge.get("paperId") or f"bridge_{i}",
                    "title": bridge.get("title", "Unknown"),
                    "year": bridge.get("year", 0),
                    "abstract": bridge.get("abstract", "")[:500]
                })
            
            # Create summaries for start and end papers
            start_summary = f"Title: {candidates[0]['title']}\nYear: {candidates[0].get('year')}\nProblem: {dna.villain[:200]}"
            end_summary = f"Title: {paper.title}\nYear: {paper.year}\nMethod: {dna.hero[:200]}"
            
            # Use long-context to find best bridges
            best_bridge_ids = await gemini.find_missing_links(
                start_paper=start_summary,
                end_paper=end_summary,
                candidate_abstracts=candidate_abstracts
            )
            
            print(f"Gemini identified {len(best_bridge_ids)} key bridge papers")
            
            # Reorder bridge_candidates based on Gemini's ranking
            if best_bridge_ids:
                id_to_paper = {(p.get("paperId") or f"bridge_{i}"): p 
                              for i, p in enumerate(bridge_candidates)}
                ranked = [id_to_paper[pid] for pid in best_bridge_ids if pid in id_to_paper]
                remaining = [p for p in bridge_candidates if p not in ranked]
                bridge_candidates = ranked + remaining[:10]
                
        except Exception as e:
            print(f"Gemini long-context error: {e}")
    
    # Add cited papers to bridge candidates (they're direct ancestors)
    bridge_candidates = cited_papers[:5] + bridge_candidates[:15]
    
    return {"bridge_candidates": bridge_candidates}


async def historian_node(state: GenealogyState) -> dict:
    """
    Agent E: The Historian (The Judge)
    
    Enhanced to:
    1. Create edges from existing papers → uploaded paper
    2. Create ghost papers from bridge candidates with full metadata
    3. Create edges from ghost papers → uploaded paper
    4. Analyze ghost papers against existing papers for additional edges
    5. Generate contribution summaries for discovered papers
    """
    if state.get("error"):
        return {}
    
    gemini = get_gemini_client()
    paper = state["paper"]
    candidates = state.get("candidates", [])
    bridge_candidates = state.get("bridge_candidates", [])
    
    edges = []
    discovered_papers = []
    reasoning_parts = []
    
    # =========================================================================
    # STEP 1: Analyze relationship with existing candidates (global papers)
    # =========================================================================
    print(f"Analyzing relationships with {len(candidates)} candidate papers...")
    
    for candidate in candidates[:5]:  # Limit to top 5 for speed
        try:
            result = await gemini.judge_relationship(
                new_paper_text=state["raw_text"][:8000],
                candidate_text=candidate.get("document", "")[:8000],
                new_paper_title=paper.title,
                candidate_title=candidate.get("title", "Unknown")
            )
            
            if result["edge_type"] != "none" and result.get("confidence", 0) > 0.5:
                edge = Edge(
                    source_id=candidate["id"],
                    target_id=paper.id,
                    edge_type=EdgeType(result["edge_type"]),
                    label=result["label"],
                    evidence=result.get("evidence"),
                    weight=result.get("confidence", 0.8)
                )
                edges.append(edge)
                reasoning_parts.append(
                    f"- {candidate['title']} ({candidate['year']}): {result['label']}"
                )
        except Exception as e:
            print(f"Relationship analysis error: {e}")
            continue
    
    # =========================================================================
    # STEP 2: Process bridge candidates as ghost nodes WITH full metadata
    # =========================================================================
    print(f"Processing {len(bridge_candidates)} discovered papers...")
    
    for i, bridge in enumerate(bridge_candidates[:5]):  # Limit to 5 discovered
        if not bridge.get("title") or not bridge.get("year"):
            continue
        
        # Determine discovery source
        source = bridge.get("source", "semantic_scholar")
        if source == "serper":
            discovery_source = "web_search"
        elif bridge.get("paperId"):
            discovery_source = "semantic_scholar"
        else:
            discovery_source = "pdf_citation"
        
        # Build paper URL
        paper_url = None
        if bridge.get("paperId"):
            paper_url = f"https://www.semanticscholar.org/paper/{bridge['paperId']}"
        elif bridge.get("arxiv_id"):
            paper_url = f"https://arxiv.org/abs/{bridge['arxiv_id']}"
        elif bridge.get("url"):
            paper_url = bridge["url"]
        
        # Create ghost paper with full metadata
        ghost_id = bridge.get("paperId", "")[:12] or f"ghost_{abs(hash(bridge['title'])) % 10000000}"
        
        ghost = Paper(
            id=ghost_id,
            title=bridge["title"],
            year=bridge["year"],
            abstract=bridge.get("abstract"),
            node_type=NodeType.GHOST,
            semantic_scholar_id=bridge.get("paperId"),
            url=paper_url,
            discovery_source=discovery_source,
            discovered_via=paper.id,  # The uploaded paper led to this discovery
        )
        
        # =====================================================================
        # STEP 3: Analyze relationship: Ghost → Uploaded Paper
        # =====================================================================
        try:
            ghost_text = f"Title: {bridge['title']}\nYear: {bridge['year']}\nAbstract: {bridge.get('abstract', 'No abstract available')}"
            
            relationship = await gemini.judge_relationship(
                new_paper_text=state["raw_text"][:6000],
                candidate_text=ghost_text,
                new_paper_title=paper.title,
                candidate_title=bridge["title"]
            )
            
            # Create edge: Ghost → Uploaded Paper
            if relationship["edge_type"] != "none" and relationship.get("confidence", 0) > 0.3:
                ghost_to_new_edge = Edge(
                    source_id=ghost_id,
                    target_id=paper.id,
                    edge_type=EdgeType(relationship["edge_type"]),
                    label=relationship["label"],
                    evidence=relationship.get("evidence"),
                    weight=relationship.get("confidence", 0.7)
                )
                edges.append(ghost_to_new_edge)
                
                # Save contribution summary to ghost paper
                ghost.contribution_summary = relationship["label"]
                
                reasoning_parts.append(
                    f"⬆️ Discovered: {bridge['title']} ({bridge['year']}) → {paper.title}: {relationship['label']}"
                )
        except Exception as e:
            print(f"Ghost→New analysis error: {e}")
        
        # =====================================================================
        # STEP 4: Analyze relationship: Ghost ↔ Existing Global Papers
        # =====================================================================
        for candidate in candidates[:3]:  # Check against top 3 global papers
            try:
                candidate_text = candidate.get("document", "")[:4000]
                ghost_text = f"Title: {bridge['title']}\nYear: {bridge['year']}\nAbstract: {bridge.get('abstract', '')}"
                
                # Determine direction based on year
                ghost_year = bridge.get("year", 2020)
                candidate_year = candidate.get("year", 2020)
                
                if ghost_year >= candidate_year:
                    # Ghost is newer, so candidate → ghost
                    rel = await gemini.judge_relationship(
                        new_paper_text=ghost_text,
                        candidate_text=candidate_text,
                        new_paper_title=bridge["title"],
                        candidate_title=candidate.get("title", "Unknown")
                    )
                    if rel["edge_type"] != "none" and rel.get("confidence", 0) > 0.4:
                        edge = Edge(
                            source_id=candidate["id"],
                            target_id=ghost_id,
                            edge_type=EdgeType(rel["edge_type"]),
                            label=rel["label"],
                            evidence=rel.get("evidence"),
                            weight=rel.get("confidence", 0.6)
                        )
                        edges.append(edge)
                        reasoning_parts.append(
                            f"🔗 {candidate['title']} → {bridge['title']}: {rel['label']}"
                        )
                else:
                    # Ghost is older, so ghost → candidate
                    rel = await gemini.judge_relationship(
                        new_paper_text=candidate_text,
                        candidate_text=ghost_text,
                        new_paper_title=candidate.get("title", "Unknown"),
                        candidate_title=bridge["title"]
                    )
                    if rel["edge_type"] != "none" and rel.get("confidence", 0) > 0.4:
                        edge = Edge(
                            source_id=ghost_id,
                            target_id=candidate["id"],
                            edge_type=EdgeType(rel["edge_type"]),
                            label=rel["label"],
                            evidence=rel.get("evidence"),
                            weight=rel.get("confidence", 0.6)
                        )
                        edges.append(edge)
                        reasoning_parts.append(
                            f"🔗 {bridge['title']} → {candidate['title']}: {rel['label']}"
                        )
                        
                await asyncio.sleep(0.2)  # Rate limiting
                
            except Exception as e:
                print(f"Ghost↔Global analysis error: {e}")
                continue
        
        discovered_papers.append(ghost)
    
    # =========================================================================
    # STEP 5: Build final reasoning summary
    # =========================================================================
    if reasoning_parts:
        reasoning = "## Genealogy Analysis\n\n" + "\n".join(reasoning_parts)
    else:
        reasoning = "No clear lineage connections found."
    
    print(f"Created {len(edges)} edges and discovered {len(discovered_papers)} papers")
    
    return {
        "edges": edges,
        "discovered_papers": discovered_papers,
        "reasoning": reasoning,
    }


async def cartographer_node(state: GenealogyState) -> dict:
    """
    Agent F: The Cartographer
    Calculates positions and finalizes the paper placement.
    
    Uses domain-based column layout:
    - LLM: Column 1 (X=200)
    - CV: Column 2 (X=500)
    - VLM: Column 3 (X=800)
    - Audio: Column 4 (X=1100)
    """
    if state.get("error"):
        return {}
    
    paper = state["paper"]
    edges = state.get("edges", [])
    
    # Calculate Y position based on year (timeline)
    base_year = 2012  # AlexNet year
    paper.y = (paper.year - base_year) * 120  # 120px per year
    
    # Calculate X position based on DOMAIN (column layout)
    domain_positions = {
        "LLM": 200,       # Column 1
        "CV": 500,        # Column 2
        "VLM": 800,       # Column 3
        "Audio": 1100,    # Column 4
        "Multimodal": 650,  # Between CV and VLM
    }
    
    paper.x = domain_positions.get(paper.domain, 650)  # Default to center
    
    # Add random offset within column to prevent exact overlaps (±80px)
    import random
    paper.x += random.randint(-80, 80)
    
    return {"paper": paper}


# ============================================================================
# GRAPH CONSTRUCTION
# ============================================================================

def create_genealogy_graph() -> StateGraph:
    """Create the LangGraph workflow for genealogy analysis."""
    
    # Build the graph
    graph = StateGraph(GenealogyState)
    
    # Add nodes
    graph.add_node("extractor", extractor_node)
    graph.add_node("dna_analyzer", dna_analyzer_node)
    graph.add_node("surveyor", surveyor_node)
    graph.add_node("detective", detective_node)
    graph.add_node("historian", historian_node)
    graph.add_node("cartographer", cartographer_node)
    
    # Define edges (the flow)
    graph.set_entry_point("extractor")
    graph.add_edge("extractor", "dna_analyzer")
    graph.add_edge("dna_analyzer", "surveyor")
    graph.add_edge("surveyor", "detective")
    graph.add_edge("detective", "historian")
    graph.add_edge("historian", "cartographer")
    graph.add_edge("cartographer", END)
    
    return graph.compile()


# ============================================================================
# PUBLIC API
# ============================================================================

async def run_genealogy_analysis(pdf_bytes: bytes) -> AnalysisResponse:
    """
    Main entry point: Analyze a PDF and return its genealogy.
    
    Args:
        pdf_bytes: Raw bytes of the PDF file
        
    Returns:
        AnalysisResponse with paper, edges, and discovered papers
    """
    # Create the graph
    graph = create_genealogy_graph()
    
    # Initialize state
    initial_state: GenealogyState = {
        "pdf_bytes": pdf_bytes,
        "raw_text": "",
        "paper": None,
        "images": [],
        "dna": None,
        "candidates": [],
        "bridge_candidates": [],
        "edges": [],
        "discovered_papers": [],
        "reasoning": "",
        "error": None,
    }
    
    # Run the graph
    final_state = await graph.ainvoke(initial_state)
    
    # Check for errors
    if final_state.get("error"):
        raise Exception(final_state["error"])
    
    # Build response
    return AnalysisResponse(
        paper=final_state["paper"],
        edges=final_state["edges"],
        discovered_papers=final_state["discovered_papers"],
        reasoning=final_state["reasoning"],
    )
