"""Graph data endpoints for the frontend visualization."""
from fastapi import APIRouter
from typing import List, Optional

from app.models import GenealogyGraph, Paper, Edge, EdgeType, NodeType, PaperDNA
from app.core import get_vector_store
from app.core.checkpoint_store import get_checkpoint_store
from app.core.session_store import (
    get_session_papers, 
    get_session_edges,
    get_uncheckpointed_papers
)
from seed_golden_set import get_golden_edges

router = APIRouter(prefix="/graph", tags=["graph"])


# Persistent edge storage (loaded from checkpoint, modified in session)
_edges: List[Edge] = []
_checkpointed_user_paper_ids: set = set()  # User papers from checkpoint
_golden_edges_loaded = False  # Track if we've loaded base edges


def _ensure_golden_edges():
    """Ensure golden edges are loaded into memory."""
    global _edges, _golden_edges_loaded
    if not _golden_edges_loaded:
        golden = get_golden_edges()
        for edge in golden:
            add_edge(edge)
        _golden_edges_loaded = True


def add_edge(edge: Edge):
    """Add an edge to the in-memory store."""
    global _edges
    # Avoid duplicates
    for existing in _edges:
        if existing.source_id == edge.source_id and existing.target_id == edge.target_id:
            return
    _edges.append(edge)


def load_from_checkpoint(node_ids: List[str], edges: List[dict]):
    """Load graph state from a checkpoint."""
    global _edges, _checkpointed_user_paper_ids, _golden_edges_loaded
    _checkpointed_user_paper_ids = set(node_ids)
    _edges = [Edge(**e) if isinstance(e, dict) else e for e in edges]
    # Re-add golden edges after loading checkpoint edges
    _golden_edges_loaded = False
    _ensure_golden_edges()


@router.get("/", response_model=GenealogyGraph)
async def get_graph(
    include_session: bool = True, 
    checkpoint_id: Optional[str] = None,
    user_id: str = ""
):
    """
    Get the complete genealogy graph for visualization.
    
    Args:
        include_session: Include uncheckpointed session papers (in different style)
        checkpoint_id: Load specific checkpoint state (uses latest if not specified)
        user_id: Clerk user ID - if provided, only show papers for this user's checkpoints
    
    Returns all nodes (papers) and edges (relationships).
    Base 10 global papers and their edges are always included.
    For new users with no checkpoints, only base papers are shown.
    """
    # Ensure golden edges are always present
    _ensure_golden_edges()
    
    vector_store = get_vector_store()
    store = get_checkpoint_store()
    
    # --- Always load base global papers (foundational 10) ---
    global_papers = vector_store.get_all_papers(collection="global")
    
    # Get checkpoint state FOR THIS USER ONLY
    checkpoint_state = None
    if checkpoint_id:
        checkpoint_state = store.reconstruct_state(checkpoint_id)
    elif user_id:
        # Try to get latest checkpoint for this specific user
        latest_id = store.get_latest_checkpoint_id(user_id=user_id)
        if latest_id:
            checkpoint_state = store.reconstruct_state(latest_id)
    
    # Get checkpointed user paper IDs
    checkpointed_ids = set()
    checkpoint_edges = []
    checkpoint_filter_states = {}
    
    if checkpoint_state:
        checkpointed_ids = set(checkpoint_state.node_ids)
        checkpoint_edges = checkpoint_state.edges
        checkpoint_filter_states = checkpoint_state.filter_states or {}
    
    # Convert to Paper models with positions
    nodes = []
    base_year = 2012  # AlexNet year
    
    # Domain-based column positions (matching frontend useAutoLayout.js - 180px spacing)
    domain_positions = {
        "LLM": 300,       # Column 1
        "CV": 480,        # Column 2 (180px gap)
        "VLM": 660,       # Column 3 (180px gap)
        "Audio": 840,     # Column 4 (180px gap)
        "Multimodal": 570,  # Between CV and VLM
    }
    
    # Track papers per year per domain to prevent overlap
    year_domain_count = {}
    
    # Add global papers (always present)
    for i, p in enumerate(global_papers):
        domain = p.get("domain", "LLM")
        year = p["year"]
        
        # Get count for offset
        key = f"{year}_{domain}"
        count = year_domain_count.get(key, 0)
        year_domain_count[key] = count + 1
        
        # Calculate position with offset per year/domain group
        offset = (count - 1) * 60 if count > 1 else 0
        
        # Build DNA if present
        dna_data = p.get("dna")
        dna = PaperDNA(**dna_data) if dna_data else None
        
        node = Paper(
            id=p["id"],
            title=p["title"],
            year=year,
            authors=p.get("authors", []),
            abstract=p.get("abstract"),
            problem_cluster=p.get("problem_cluster", "General"),
            domain=domain,
            sub_domain=p.get("sub_domain", "General"),
            topic_weights=p.get("topic_weights", {}),
            dna=dna,
            node_type=NodeType.GLOBAL,
            arxiv_id=p.get("arxiv_id"),
            semantic_scholar_id=p.get("semantic_scholar_id"),
            url=p.get("url"),
            x=domain_positions.get(domain, 400) + offset,
            y=(year - base_year) * 150,
        )
        nodes.append(node)
    
    # Add checkpointed user papers from vector store
    # IMPORTANT: For new users with no checkpoints, do NOT show any user papers
    # This ensures a fresh start with only the 10 base papers
    if checkpoint_state:
        user_papers = vector_store.get_all_papers(collection="user")
        for i, p in enumerate(user_papers):
            paper_id = p["id"]
            
            # Only include papers that are in this user's checkpoint
            if paper_id not in checkpointed_ids:
                continue
            
            # Check filter state (dismissed papers)
            filter_state = checkpoint_filter_states.get(paper_id)
            
            # Get domain for column positioning
            domain = p.get("domain", "LLM")
            year = p["year"]
            
            # Get count for offset
            key = f"{year}_{domain}"
            count = year_domain_count.get(key, 0)
            year_domain_count[key] = count + 1
            offset = (count - 1) * 60 if count > 1 else 0
            
            # Build DNA if present
            dna_data = p.get("dna")
            dna = PaperDNA(**dna_data) if dna_data else None
            
            node = Paper(
                id=paper_id,
                title=p["title"],
                year=year,
                authors=p.get("authors", []),
                abstract=p.get("abstract"),
                problem_cluster=p.get("problem_cluster", "General"),
                domain=domain,
                sub_domain=p.get("sub_domain", "General"),
                topic_weights=p.get("topic_weights", {}),
                dna=dna,
                node_type=NodeType.USER,
                arxiv_id=p.get("arxiv_id"),
                semantic_scholar_id=p.get("semantic_scholar_id"),
                url=p.get("url"),
                discovery_source=p.get("discovery_source"),
                discovered_via=p.get("discovered_via"),
                contribution_summary=p.get("contribution_summary"),
                x=domain_positions.get(domain, 400) + offset,
                y=(year - base_year) * 150,
                dismissed=(filter_state == "dismiss") if filter_state else False
            )
            nodes.append(node)
    
    # Get edges from checkpoint + session
    all_edges = []
    
    # Add checkpoint edges
    if checkpoint_edges:
        for e in checkpoint_edges:
            edge_dict = e.model_dump() if hasattr(e, 'model_dump') else e
            all_edges.append(Edge(**edge_dict) if isinstance(edge_dict, dict) else e)
    
    # Add in-memory edges (for session)
    for edge in _edges:
        # Avoid duplicates
        exists = any(e.source_id == edge.source_id and e.target_id == edge.target_id 
                    for e in all_edges)
        if not exists:
            all_edges.append(edge)
    
    return GenealogyGraph(nodes=nodes, edges=all_edges)


@router.get("/session-papers")
async def get_session_papers_endpoint():
    """Get papers added in this session that haven't been checkpointed."""
    uncheckpointed = get_uncheckpointed_papers()
    return [
        {
            "paper": p.paper,
            "edges": p.edges,
            "added_at": p.added_at.isoformat(),
            "is_checkpointed": p.is_checkpointed
        }
        for p in uncheckpointed
    ]


@router.post("/edges")
async def add_edges(edges: List[Edge]):
    """Add edges to the graph (called after analysis)."""
    for edge in edges:
        add_edge(edge)
    return {"status": "ok", "edges_added": len(edges)}


@router.delete("/reset")
async def reset_graph():
    """Reset the in-memory edge storage."""
    global _edges, _golden_edges_loaded
    _edges = []
    _golden_edges_loaded = False
    return {"status": "graph reset"}


@router.delete("/clear-user-papers")
async def clear_user_papers():
    """
    Clear all user-uploaded papers from the database.
    
    Use this to remove test papers and start fresh.
    Base 10 global papers are preserved.
    """
    vector_store = get_vector_store()
    success = vector_store.clear_collection("user")
    
    if success:
        return {"status": "ok", "message": "All user papers cleared. Only base 10 global papers remain."}
    else:
        return {"status": "error", "message": "Failed to clear user papers"}
