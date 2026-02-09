"""Core package for configuration and shared utilities."""
from .config import get_settings, Settings
from .gemini_client import get_gemini_client, GeminiClient
from .pdf_processor import get_pdf_processor, PDFProcessor
from .vector_store import get_vector_store, VectorStore
from .semantic_scholar import get_semantic_scholar_client, SemanticScholarClient
from .serper_client import get_serper_client, SerperClient

__all__ = [
    "get_settings", 
    "Settings",
    "get_gemini_client",
    "GeminiClient",
    "get_pdf_processor",
    "PDFProcessor",
    "get_vector_store",
    "VectorStore",
    "get_semantic_scholar_client",
    "SemanticScholarClient",
    "get_serper_client",
    "SerperClient",
]

