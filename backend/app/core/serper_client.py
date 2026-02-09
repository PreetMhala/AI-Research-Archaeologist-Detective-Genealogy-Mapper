"""Google Serper API client for web search fallback."""
import httpx
from typing import Optional, List, Dict
import re

from app.core.config import get_settings


class SerperClient:
    """Client for Google Serper API to find papers via web search."""
    
    BASE_URL = "https://google.serper.dev/search"
    
    def __init__(self):
        settings = get_settings()
        self.api_key = settings.serper_api_key
        self.enabled = bool(self.api_key)
    
    async def search_papers(
        self, 
        query: str, 
        num_results: int = 10
    ) -> List[Dict]:
        """
        Search for research papers using Google Serper.
        Returns list of paper metadata from search results.
        """
        if not self.enabled:
            print("Serper API key not configured, skipping web search")
            return []
        
        # Craft a research-focused query
        search_query = f"{query} research paper site:arxiv.org OR site:semanticscholar.org OR site:aclweb.org"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.BASE_URL,
                    headers={
                        "X-API-KEY": self.api_key,
                        "Content-Type": "application/json"
                    },
                    json={
                        "q": search_query,
                        "num": num_results
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()
                
                return self._parse_results(data)
            except Exception as e:
                print(f"Serper search error: {e}")
                return []
    
    def _parse_results(self, data: dict) -> List[Dict]:
        """Parse Serper results into paper metadata."""
        papers = []
        
        for result in data.get("organic", []):
            title = result.get("title", "")
            snippet = result.get("snippet", "")
            link = result.get("link", "")
            
            # Try to extract year from title or snippet
            year_match = re.search(r'\b(201[5-9]|202[0-6])\b', f"{title} {snippet}")
            year = int(year_match.group(1)) if year_match else None
            
            # Extract arxiv ID if present
            arxiv_match = re.search(r'arxiv\.org/abs/(\d+\.\d+)', link)
            arxiv_id = arxiv_match.group(1) if arxiv_match else None
            
            # Clean title (remove site artifacts)
            title = re.sub(r'\s*\|.*$', '', title)  # Remove "| arXiv" etc.
            title = re.sub(r'\s*-\s*arXiv.*$', '', title, flags=re.I)
            title = re.sub(r'^\[\d+\.\d+\]\s*', '', title)  # Remove arxiv ID prefix
            
            if title and len(title) > 10:
                papers.append({
                    "title": title.strip(),
                    "year": year,
                    "abstract": snippet,
                    "url": link,
                    "arxiv_id": arxiv_id,
                    "source": "serper"
                })
        
        return papers
    
    async def find_missing_links_via_web(
        self,
        concept: str,
        start_year: int,
        end_year: int,
        problem: str = ""
    ) -> List[Dict]:
        """
        Use web search to find papers that might be missing links.
        Crafts a specific query to find influential intermediate papers.
        """
        if not self.enabled:
            return []
        
        # Craft a targeted query
        query = f"{concept} {problem} breakthrough paper {start_year}-{end_year}"
        
        return await self.search_papers(query, num_results=8)


# Singleton instance
_serper_client: Optional[SerperClient] = None


def get_serper_client() -> SerperClient:
    """Get or create the Serper client singleton."""
    global _serper_client
    if _serper_client is None:
        _serper_client = SerperClient()
    return _serper_client
