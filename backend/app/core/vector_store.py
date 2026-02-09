"""Vector database operations using ChromaDB."""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Optional
import os

from app.core.config import get_settings
from app.models.schemas import Paper


class VectorStore:
    """ChromaDB vector store for semantic search of papers."""
    
    def __init__(self):
        settings = get_settings()
        persist_dir = settings.chroma_persist_directory
        
        # Ensure directory exists
        os.makedirs(persist_dir, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Global collection for famous papers
        self.global_collection = self.client.get_or_create_collection(
            name="global_papers",
            metadata={"description": "Pre-seeded famous papers"}
        )
        
        # User collection for personal uploads
        self.user_collection = self.client.get_or_create_collection(
            name="user_papers",
            metadata={"description": "User uploaded papers"}
        )
    
    def add_paper(
        self, 
        paper: Paper, 
        text_content: str,
        collection: str = "user"
    ) -> None:
        """Add a paper to the vector store."""
        collection_obj = self.user_collection if collection == "user" else self.global_collection
        
        # Create embedding text from abstract + DNA
        embedding_text = paper.abstract or ""
        if paper.dna:
            embedding_text += f"\nProblem: {paper.dna.villain}"
            embedding_text += f"\nMethod: {paper.dna.hero}"
            embedding_text += f"\nOutcome: {paper.dna.outcome}"
            embedding_text += f"\nConcepts: {', '.join(paper.dna.key_concepts)}"
        
        # Store DNA as JSON string for retrieval
        import json
        dna_json = None
        if paper.dna:
            dna_json = json.dumps({
                "villain": paper.dna.villain,
                "hero": paper.dna.hero,
                "outcome": paper.dna.outcome,
                "key_concepts": paper.dna.key_concepts
            })
        
        # Store with full metadata including abstract, authors, dna
        collection_obj.add(
            ids=[paper.id],
            documents=[embedding_text[:5000]],  # Limit for embedding
            metadatas=[{
                "title": paper.title,
                "year": paper.year,
                "problem_cluster": paper.problem_cluster,
                "node_type": paper.node_type.value,
                "domain": paper.domain,
                "sub_domain": paper.sub_domain or "General",
                "abstract": paper.abstract or "",
                "authors": json.dumps(paper.authors) if paper.authors else "[]",
                "dna": dna_json or "",
                "url": paper.url or "",
                "arxiv_id": paper.arxiv_id or "",
                "semantic_scholar_id": paper.semantic_scholar_id or "",
                "discovery_source": paper.discovery_source or "",
                "discovered_via": paper.discovered_via or "",
                "contribution_summary": paper.contribution_summary or "",
            }]
        )
    
    def search_similar(
        self, 
        query_text: str, 
        n_results: int = 5,
        include_global: bool = True,
        include_user: bool = True
    ) -> List[dict]:
        """
        Search for semantically similar papers.
        Returns list of {id, title, year, distance, collection}
        """
        results = []
        
        if include_global:
            global_results = self.global_collection.query(
                query_texts=[query_text],
                n_results=n_results
            )
            for i, doc_id in enumerate(global_results["ids"][0]):
                results.append({
                    "id": doc_id,
                    "title": global_results["metadatas"][0][i]["title"],
                    "year": global_results["metadatas"][0][i]["year"],
                    "distance": global_results["distances"][0][i] if global_results.get("distances") else 0,
                    "collection": "global",
                    "document": global_results["documents"][0][i] if global_results.get("documents") else ""
                })
        
        if include_user:
            try:
                user_results = self.user_collection.query(
                    query_texts=[query_text],
                    n_results=n_results
                )
                for i, doc_id in enumerate(user_results["ids"][0]):
                    results.append({
                        "id": doc_id,
                        "title": user_results["metadatas"][0][i]["title"],
                        "year": user_results["metadatas"][0][i]["year"],
                        "distance": user_results["distances"][0][i] if user_results.get("distances") else 0,
                        "collection": "user",
                        "document": user_results["documents"][0][i] if user_results.get("documents") else ""
                    })
            except Exception:
                pass  # User collection might be empty
        
        # Sort by distance (lower is better)
        results.sort(key=lambda x: x["distance"])
        return results[:n_results]
    
    def get_all_papers(self, collection: str = "global") -> List[dict]:
        """Get all papers from a collection with full metadata."""
        collection_obj = self.user_collection if collection == "user" else self.global_collection
        
        try:
            import json
            results = collection_obj.get()
            papers = []
            for i, doc_id in enumerate(results["ids"]):
                metadata = results["metadatas"][i]
                
                # Parse JSON fields
                authors = []
                try:
                    authors_str = metadata.get("authors", "[]")
                    if authors_str:
                        authors = json.loads(authors_str)
                except:
                    pass
                
                dna = None
                try:
                    dna_str = metadata.get("dna", "")
                    if dna_str:
                        dna = json.loads(dna_str)
                except:
                    pass
                
                papers.append({
                    "id": doc_id,
                    "title": metadata["title"],
                    "year": metadata["year"],
                    "problem_cluster": metadata.get("problem_cluster", "General"),
                    "node_type": metadata.get("node_type", "global"),
                    "domain": metadata.get("domain", "LLM"),
                    "sub_domain": metadata.get("sub_domain", "General"),
                    "abstract": metadata.get("abstract", ""),
                    "authors": authors,
                    "dna": dna,
                    "url": metadata.get("url", ""),
                    "arxiv_id": metadata.get("arxiv_id", ""),
                    "semantic_scholar_id": metadata.get("semantic_scholar_id", ""),
                    "discovery_source": metadata.get("discovery_source", ""),
                    "discovered_via": metadata.get("discovered_via", ""),
                    "contribution_summary": metadata.get("contribution_summary", ""),
                })
            return papers
        except Exception:
            return []
    
    def paper_exists(self, paper_id: str) -> bool:
        """Check if a paper already exists in any collection."""
        try:
            result = self.global_collection.get(ids=[paper_id])
            if result["ids"]:
                return True
        except Exception:
            pass
        
        try:
            result = self.user_collection.get(ids=[paper_id])
            if result["ids"]:
                return True
        except Exception:
            pass
        
        return False
    
    def clear_collection(self, collection: str = "user"):
        """Clear all papers from a collection."""
        try:
            if collection == "user":
                # Delete and recreate the collection
                self.client.delete_collection("user_papers")
                self.user_collection = self.client.get_or_create_collection(
                    name="user_papers",
                    metadata={"description": "User uploaded papers"}
                )
                return True
        except Exception as e:
            print(f"Error clearing collection: {e}")
            return False


# Singleton instance
_vector_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    """Get or create the vector store singleton."""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStore()
    return _vector_store
