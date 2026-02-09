"""Paper analysis and upload endpoints."""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Optional
import httpx

from app.agents import run_genealogy_analysis
from app.models import Paper, AnalysisResponse
from app.core import get_vector_store, get_pdf_processor

router = APIRouter(prefix="/papers", tags=["papers"])


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_paper(file: UploadFile = File(...)):
    """
    Upload a PDF and analyze its genealogy.
    Returns the paper's DNA, relationships to existing papers, and any discovered bridge papers.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        pdf_bytes = await file.read()
        result = await run_genealogy_analysis(pdf_bytes)
        
        # Store the analyzed paper in the user collection
        vector_store = get_vector_store()
        pdf_processor = get_pdf_processor()
        text = pdf_processor.extract_text(pdf_bytes)
        vector_store.add_paper(result.paper, text, collection="user")
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-url", response_model=AnalysisResponse)
async def analyze_paper_from_url(url: str):
    """
    Analyze a paper from a URL (e.g., arXiv PDF link).
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30.0, follow_redirects=True)
            response.raise_for_status()
            pdf_bytes = response.content
        
        result = await run_genealogy_analysis(pdf_bytes)
        
        # Store the analyzed paper
        vector_store = get_vector_store()
        pdf_processor = get_pdf_processor()
        text = pdf_processor.extract_text(pdf_bytes)
        vector_store.add_paper(result.paper, text, collection="user")
        
        return result
    except httpx.HTTPError as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch PDF: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=list[dict])
async def list_papers():
    """List all papers in the database."""
    vector_store = get_vector_store()
    
    global_papers = vector_store.get_all_papers(collection="global")
    user_papers = vector_store.get_all_papers(collection="user")
    
    return global_papers + user_papers


@router.get("/{paper_id}")
async def get_paper(paper_id: str):
    """Get details for a specific paper."""
    vector_store = get_vector_store()
    
    # Check global collection
    try:
        result = vector_store.global_collection.get(ids=[paper_id], include=["metadatas", "documents"])
        if result["ids"]:
            return {
                "id": paper_id,
                "title": result["metadatas"][0]["title"],
                "year": result["metadatas"][0]["year"],
                "document": result["documents"][0] if result["documents"] else None,
            }
    except Exception:
        pass
    
    # Check user collection
    try:
        result = vector_store.user_collection.get(ids=[paper_id], include=["metadatas", "documents"])
        if result["ids"]:
            return {
                "id": paper_id,
                "title": result["metadatas"][0]["title"],
                "year": result["metadatas"][0]["year"],
                "document": result["documents"][0] if result["documents"] else None,
            }
    except Exception:
        pass
    
    raise HTTPException(status_code=404, detail="Paper not found")
