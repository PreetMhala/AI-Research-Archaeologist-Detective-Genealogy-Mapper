"""
CrossRef API Client.

Provides DOI resolution and title-based paper search as a
secondary data source for the Missing Link discovery system.
"""
import httpx
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class CrossRefPaper:
    """Paper metadata from CrossRef."""
    doi: str
    title: str
    year: Optional[int]
    authors: List[str]
    abstract: Optional[str]
    url: Optional[str]
    citation_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "doi": self.doi,
            "title": self.title,
            "year": self.year,
            "authors": self.authors,
            "abstract": self.abstract,
            "url": self.url or f"https://doi.org/{self.doi}",
            "citation_count": self.citation_count,
            "source": "crossref"
        }


class CrossRefClient:
    """Client for CrossRef API."""
    
    BASE_URL = "https://api.crossref.org"
    
    def __init__(self, email: Optional[str] = None):
        """
        Initialize CrossRef client.
        
        Args:
            email: Optional email for polite pool (faster rate limits)
        """
        self.email = email
        self.headers = {
            "User-Agent": f"TheArchaeologist/1.0 (mailto:{email})" if email 
                          else "TheArchaeologist/1.0"
        }
    
    async def search_by_title(
        self, 
        title: str, 
        limit: int = 5
    ) -> List[CrossRefPaper]:
        """
        Search for papers by title.
        
        Args:
            title: Paper title to search for
            limit: Maximum results to return
            
        Returns:
            List of matching papers
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/works",
                    params={
                        "query.title": title,
                        "rows": limit,
                        "select": "DOI,title,author,published,abstract,link,is-referenced-by-count"
                    },
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                papers = []
                for item in data.get("message", {}).get("items", []):
                    paper = self._parse_work(item)
                    if paper:
                        papers.append(paper)
                
                return papers
                
            except Exception as e:
                logger.error(f"CrossRef search failed: {e}")
                return []
    
    async def get_by_doi(self, doi: str) -> Optional[CrossRefPaper]:
        """
        Get paper metadata by DOI.
        
        Args:
            doi: Digital Object Identifier
            
        Returns:
            Paper metadata or None
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # Clean DOI
                doi = doi.strip().replace("https://doi.org/", "")
                
                response = await client.get(
                    f"{self.BASE_URL}/works/{doi}",
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                return self._parse_work(data.get("message", {}))
                
            except Exception as e:
                logger.error(f"CrossRef DOI lookup failed: {e}")
                return None
    
    async def get_references(self, doi: str) -> List[Dict[str, Any]]:
        """
        Get references cited by a paper.
        
        Args:
            doi: DOI of the paper
            
        Returns:
            List of reference metadata
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                doi = doi.strip().replace("https://doi.org/", "")
                
                response = await client.get(
                    f"{self.BASE_URL}/works/{doi}",
                    headers=self.headers
                )
                response.raise_for_status()
                data = response.json()
                
                references = data.get("message", {}).get("reference", [])
                return [
                    {
                        "doi": ref.get("DOI"),
                        "title": ref.get("article-title") or ref.get("unstructured"),
                        "year": ref.get("year"),
                        "author": ref.get("author"),
                    }
                    for ref in references
                    if ref.get("DOI") or ref.get("article-title")
                ]
                
            except Exception as e:
                logger.error(f"CrossRef references lookup failed: {e}")
                return []
    
    def _parse_work(self, item: Dict[str, Any]) -> Optional[CrossRefPaper]:
        """Parse a CrossRef work item into a CrossRefPaper."""
        try:
            doi = item.get("DOI")
            title_list = item.get("title", [])
            title = title_list[0] if title_list else None
            
            if not doi or not title:
                return None
            
            # Extract year from published date
            year = None
            published = item.get("published") or item.get("published-print") or item.get("published-online")
            if published:
                date_parts = published.get("date-parts", [[]])[0]
                if date_parts:
                    year = date_parts[0]
            
            # Extract authors
            authors = []
            for author in item.get("author", []):
                name_parts = []
                if author.get("given"):
                    name_parts.append(author["given"])
                if author.get("family"):
                    name_parts.append(author["family"])
                if name_parts:
                    authors.append(" ".join(name_parts))
            
            # Get abstract
            abstract = item.get("abstract")
            if abstract:
                # Clean JATS XML tags
                import re
                abstract = re.sub(r'<[^>]+>', '', abstract)
            
            # Get URL
            url = None
            links = item.get("link", [])
            if links:
                url = links[0].get("URL")
            
            return CrossRefPaper(
                doi=doi,
                title=title,
                year=year,
                authors=authors,
                abstract=abstract,
                url=url,
                citation_count=item.get("is-referenced-by-count", 0)
            )
            
        except Exception as e:
            logger.error(f"Failed to parse CrossRef work: {e}")
            return None


# Singleton instance
_crossref_client: Optional[CrossRefClient] = None


def get_crossref_client() -> CrossRefClient:
    """Get or create the CrossRef client singleton."""
    global _crossref_client
    if _crossref_client is None:
        _crossref_client = CrossRefClient()
    return _crossref_client
