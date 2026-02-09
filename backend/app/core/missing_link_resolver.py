"""
Missing Link Resolver.

Multi-source cascading resolution for papers not found in primary sources.
Implements the "Hybrid Graph Construction" approach:

1. Primary: Semantic Scholar API
2. Secondary: CrossRef API
3. Fallback: Serper Web Search
4. Last Resort: LLM-based reference parsing
"""
import hashlib
import logging
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass

from app.core.semantic_scholar import get_semantic_scholar_client
from app.core.crossref_client import get_crossref_client
from app.core.serper_client import get_serper_client
from app.core.gemini_client import get_gemini_client
from app.models.schemas import Paper, NodeType

logger = logging.getLogger(__name__)


@dataclass
class ResolutionResult:
    """Result from attempting to resolve a citation."""
    paper: Optional[Paper]
    source: str  # "semantic_scholar", "crossref", "serper", "llm_parse"
    confidence: float  # 0.0 - 1.0
    needs_verification: bool


class MissingLinkResolver:
    """
    Cascading resolution for papers not found in primary sources.
    
    Tries multiple sources in order of reliability:
    1. Semantic Scholar (highest confidence)
    2. CrossRef (high confidence)
    3. Serper Web Search (medium confidence, creates ghost nodes)
    4. LLM Reference Parsing (low confidence, creates ghost nodes)
    """
    
    def __init__(self):
        self.semantic_scholar = get_semantic_scholar_client()
        self.crossref = get_crossref_client()
        self.serper = get_serper_client()
        self.gemini = get_gemini_client()
    
    async def resolve_citation(
        self, 
        citation_text: str,
        context: Optional[str] = None
    ) -> ResolutionResult:
        """
        Resolve a citation to a Paper object using cascading sources.
        
        Args:
            citation_text: The citation string (title, or full citation)
            context: Optional context about where citation was found
            
        Returns:
            ResolutionResult with paper (or None) and metadata
        """
        # Step 1: Try Semantic Scholar
        logger.info(f"Resolving citation: {citation_text[:50]}...")
        
        paper = await self._try_semantic_scholar(citation_text)
        if paper:
            logger.info(f"Found in Semantic Scholar: {paper.title}")
            return ResolutionResult(
                paper=paper,
                source="semantic_scholar",
                confidence=0.95,
                needs_verification=False
            )
        
        # Step 2: Try CrossRef
        paper = await self._try_crossref(citation_text)
        if paper:
            logger.info(f"Found in CrossRef: {paper.title}")
            return ResolutionResult(
                paper=paper,
                source="crossref",
                confidence=0.85,
                needs_verification=False
            )
        
        # Step 3: Try Serper Web Search
        paper = await self._try_serper(citation_text)
        if paper:
            logger.info(f"Found via Serper: {paper.title}")
            return ResolutionResult(
                paper=paper,
                source="serper",
                confidence=0.60,
                needs_verification=True
            )
        
        # Step 4: Try LLM-based parsing
        paper = await self._try_llm_parse(citation_text, context)
        if paper:
            logger.info(f"Parsed via LLM: {paper.title}")
            return ResolutionResult(
                paper=paper,
                source="llm_parse",
                confidence=0.40,
                needs_verification=True
            )
        
        # All sources failed
        logger.warning(f"Could not resolve citation: {citation_text[:50]}")
        return ResolutionResult(
            paper=None,
            source="none",
            confidence=0.0,
            needs_verification=False
        )
    
    async def resolve_batch(
        self, 
        citations: List[str],
        context: Optional[str] = None
    ) -> List[ResolutionResult]:
        """
        Resolve multiple citations.
        
        Args:
            citations: List of citation strings
            context: Optional shared context
            
        Returns:
            List of ResolutionResults in same order
        """
        results = []
        for citation in citations:
            result = await self.resolve_citation(citation, context)
            results.append(result)
        return results
    
    async def _try_semantic_scholar(self, citation_text: str) -> Optional[Paper]:
        """Attempt resolution via Semantic Scholar."""
        try:
            results = await self.semantic_scholar.search_paper(citation_text, limit=3)
            if results:
                # Take best match
                best = results[0]
                return Paper(
                    id=self._generate_id(best.get("title", citation_text)),
                    title=best.get("title", "Unknown"),
                    year=best.get("year", 0),
                    authors=best.get("authors", []),
                    abstract=best.get("abstract"),
                    node_type=NodeType.GHOST,
                    semantic_scholar_id=best.get("paperId"),
                    url=best.get("url"),
                    discovery_source="semantic_scholar"
                )
        except Exception as e:
            logger.error(f"Semantic Scholar failed: {e}")
        return None
    
    async def _try_crossref(self, citation_text: str) -> Optional[Paper]:
        """Attempt resolution via CrossRef."""
        try:
            results = await self.crossref.search_by_title(citation_text, limit=3)
            if results:
                best = results[0]
                return Paper(
                    id=self._generate_id(best.title),
                    title=best.title,
                    year=best.year or 0,
                    authors=best.authors,
                    abstract=best.abstract,
                    node_type=NodeType.GHOST,
                    url=best.url,
                    discovery_source="crossref"
                )
        except Exception as e:
            logger.error(f"CrossRef failed: {e}")
        return None
    
    async def _try_serper(self, citation_text: str) -> Optional[Paper]:
        """Attempt resolution via Serper web search."""
        try:
            client = self.serper
            if client is None:
                return None
            
            # Search for academic sources
            query = f"{citation_text} research paper arxiv OR semanticscholar"
            results = await client.search(query)
            
            if results and len(results) > 0:
                # Try to extract paper info from search results
                paper_info = await self._extract_paper_from_search(results, citation_text)
                if paper_info:
                    return paper_info
        except Exception as e:
            logger.error(f"Serper failed: {e}")
        return None
    
    async def _extract_paper_from_search(
        self, 
        results: List[Dict], 
        original_query: str
    ) -> Optional[Paper]:
        """Extract paper metadata from search results using Gemini."""
        try:
            # Build context from search results
            context = ""
            for r in results[:5]:
                context += f"Title: {r.get('title', '')}\n"
                context += f"Snippet: {r.get('snippet', '')}\n"
                context += f"URL: {r.get('link', '')}\n\n"
            
            prompt = f"""Given these search results for the paper "{original_query}", 
extract the paper metadata:

{context}

Return JSON with:
- title: string (exact paper title)
- year: int (publication year)
- authors: list[str] (author names)
- url: string (best URL to paper)

Only return the JSON, nothing else. If you can't find the paper, return {{"error": "not found"}}"""

            response = await self.gemini.generate_content(prompt)
            
            import json
            data = json.loads(response.text)
            
            if "error" in data:
                return None
            
            return Paper(
                id=self._generate_id(data.get("title", original_query)),
                title=data.get("title", original_query),
                year=data.get("year", 0),
                authors=data.get("authors", []),
                node_type=NodeType.GHOST,
                url=data.get("url"),
                discovery_source="serper"
            )
        except Exception as e:
            logger.error(f"Failed to extract paper from search: {e}")
        return None
    
    async def _try_llm_parse(
        self, 
        citation_text: str, 
        context: Optional[str]
    ) -> Optional[Paper]:
        """
        Last resort: Use LLM to parse the citation string directly.
        Creates a low-confidence ghost node.
        """
        try:
            prompt = f"""Parse this citation into paper metadata:

Citation: {citation_text}
{f"Context: {context}" if context else ""}

Extract:
- title: The paper title
- year: Publication year (best guess if not explicit)
- authors: List of author names

Return JSON only. If you cannot parse it, return {{"error": "cannot parse"}}"""

            response = await self.gemini.generate_content(prompt)
            
            import json
            data = json.loads(response.text)
            
            if "error" in data:
                return None
            
            return Paper(
                id=self._generate_id(data.get("title", citation_text)),
                title=data.get("title", citation_text),
                year=data.get("year", 0),
                authors=data.get("authors", []),
                node_type=NodeType.GHOST,
                discovery_source="llm_parse"
            )
        except Exception as e:
            logger.error(f"LLM parse failed: {e}")
        return None
    
    def _generate_id(self, title: str) -> str:
        """Generate a deterministic ID from title."""
        return hashlib.md5(title.lower().encode()).hexdigest()[:12]


# Singleton instance
_resolver: Optional[MissingLinkResolver] = None


def get_missing_link_resolver() -> MissingLinkResolver:
    """Get or create the Missing Link Resolver singleton."""
    global _resolver
    if _resolver is None:
        _resolver = MissingLinkResolver()
    return _resolver
