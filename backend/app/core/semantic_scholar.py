"""Semantic Scholar API client for citation data."""
import httpx
from typing import Optional, List, Dict
import asyncio

from app.core.config import get_settings


class SemanticScholarClient:
    """Client for Semantic Scholar API to fetch citation graphs."""
    
    BASE_URL = "https://api.semanticscholar.org/graph/v1"
    
    def __init__(self):
        settings = get_settings()
        self.api_key = settings.semantic_scholar_api_key
        self.headers = {}
        if self.api_key:
            self.headers["x-api-key"] = self.api_key
    
    async def search_paper(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search for papers by title or keywords.
        Returns list of paper metadata.
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/paper/search",
                    params={
                        "query": query,
                        "limit": limit,
                        "fields": "paperId,title,year,abstract,citationCount,authors"
                    },
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
            except Exception as e:
                print(f"Semantic Scholar search error: {e}")
                return []
    
    async def get_paper_citations(
        self, 
        paper_id: str, 
        limit: int = 50
    ) -> List[Dict]:
        """
        Get papers that cite this paper (forward citations).
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/paper/{paper_id}/citations",
                    params={
                        "limit": limit,
                        "fields": "paperId,title,year,abstract"
                    },
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                return [c.get("citingPaper", {}) for c in data.get("data", [])]
            except Exception as e:
                print(f"Semantic Scholar citations error: {e}")
                return []
    
    async def get_paper_references(
        self, 
        paper_id: str, 
        limit: int = 50
    ) -> List[Dict]:
        """
        Get papers that this paper cites (backward references).
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/paper/{paper_id}/references",
                    params={
                        "limit": limit,
                        "fields": "paperId,title,year,abstract"
                    },
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                return [r.get("citedPaper", {}) for r in data.get("data", [])]
            except Exception as e:
                print(f"Semantic Scholar references error: {e}")
                return []
    
    async def get_papers_between_years(
        self,
        query: str,
        start_year: int,
        end_year: int,
        limit: int = 20
    ) -> List[Dict]:
        """
        Search for papers in a specific year range.
        Useful for finding 'missing links' between two papers.
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/paper/search",
                    params={
                        "query": query,
                        "year": f"{start_year}-{end_year}",
                        "limit": limit,
                        "fields": "paperId,title,year,abstract,citationCount"
                    },
                    headers=self.headers,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                return data.get("data", [])
            except Exception as e:
                print(f"Semantic Scholar year search error: {e}")
                return []
    
    async def find_bridge_papers(
        self,
        old_paper_title: str,
        new_paper_title: str,
        old_year: int,
        new_year: int,
        concepts: List[str]
    ) -> List[Dict]:
        """
        Find papers that might bridge two concepts across years.
        Uses key concepts to search for intermediate work.
        """
        bridge_papers = []
        
        # Search for each concept in the year range
        for concept in concepts[:3]:  # Limit to avoid rate limits
            papers = await self.get_papers_between_years(
                query=concept,
                start_year=old_year + 1,
                end_year=new_year - 1,
                limit=10
            )
            bridge_papers.extend(papers)
            await asyncio.sleep(0.5)  # Rate limiting
        
        # Deduplicate by paper ID
        seen_ids = set()
        unique_papers = []
        for paper in bridge_papers:
            if paper.get("paperId") and paper["paperId"] not in seen_ids:
                seen_ids.add(paper["paperId"])
                unique_papers.append(paper)
        
        # Sort by citation count (most influential first)
        unique_papers.sort(key=lambda x: x.get("citationCount", 0), reverse=True)
        
        return unique_papers[:20]


# Singleton instance
_ss_client: Optional[SemanticScholarClient] = None


def get_semantic_scholar_client() -> SemanticScholarClient:
    """Get or create the Semantic Scholar client singleton."""
    global _ss_client
    if _ss_client is None:
        _ss_client = SemanticScholarClient()
    return _ss_client
