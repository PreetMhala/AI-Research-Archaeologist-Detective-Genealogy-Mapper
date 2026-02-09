"""
RAG Chatbot Router.

Provides a conversational interface with indexed papers:
- Context-aware responses using RAG
- Section-level citations with clickable references
- Conversation history management
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.core.vector_store import get_vector_store
from app.core.gemini_client import get_gemini_client

router = APIRouter(prefix="/chat", tags=["chatbot"])


class ChatMessage(BaseModel):
    """A single message in the conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Citation(BaseModel):
    """A citation reference to a paper in the map."""
    paper_id: str
    paper_title: str
    section: Optional[str] = None
    page: Optional[int] = None
    highlight_text: Optional[str] = None
    relevance_score: float = 0.0


class ConnectedPaper(BaseModel):
    """A paper connected to the selected paper."""
    id: str
    relationship: str = "connected"
    label: str = ""


class ChatRequest(BaseModel):
    """Request to chat with the indexed papers."""
    query: str
    history: List[ChatMessage] = Field(default_factory=list)
    include_foundational: bool = True  # Search global papers
    include_user_papers: bool = True   # Search user papers
    max_sources: int = 5
    # Paper context - when user has selected a specific paper
    paper_id: Optional[str] = None
    paper_title: Optional[str] = None
    connected_papers: List[ConnectedPaper] = Field(default_factory=list)


class ChatResponse(BaseModel):
    """Response from the chatbot with citations."""
    message: str
    citations: List[Citation] = Field(default_factory=list)
    sources_used: List[Dict[str, Any]] = Field(default_factory=list)


class ConversationSummary(BaseModel):
    """Summary of a conversation for history."""
    conversation_id: str
    title: str
    created_at: datetime
    message_count: int


# In-memory conversation storage (for MVP - would use DB in production)
_conversations: Dict[str, List[ChatMessage]] = {}


@router.post("", response_model=ChatResponse)
async def chat_with_papers(request: ChatRequest):
    """
    RAG-enhanced chat with indexed papers.
    
    Searches the vector store for relevant context,
    then generates a response using Gemini with citations.
    Now supports paper context for focused conversations.
    """
    vector_store = get_vector_store()
    gemini = get_gemini_client()
    
    # Build search query - include paper title for better context if available
    search_query = request.query
    if request.paper_title:
        search_query = f"{request.paper_title}: {request.query}"
    
    # Search for relevant paper chunks
    relevant_chunks = vector_store.search_similar(
        query_text=search_query,
        n_results=request.max_sources,
        include_global=request.include_foundational,
        include_user=request.include_user_papers
    )
    
    # If a specific paper is selected, prioritize its chunks
    if request.paper_id and relevant_chunks:
        target_chunks = [c for c in relevant_chunks if c['id'] == request.paper_id]
        other_chunks = [c for c in relevant_chunks if c['id'] != request.paper_id]
        # Put target paper first, then others
        relevant_chunks = target_chunks + other_chunks[:max(0, request.max_sources - len(target_chunks))]
    
    if not relevant_chunks:
        return ChatResponse(
            message="I don't have any relevant papers indexed to answer your question. "
                    "Try uploading some papers first!",
            citations=[],
            sources_used=[]
        )
    
    # Build context from relevant chunks
    context_parts = []
    citations = []
    
    for i, chunk in enumerate(relevant_chunks):
        context_parts.append(f"""
[Source {i+1}: {chunk['title']} ({chunk['year']})]
{chunk.get('document', 'No content available')[:1500]}
""")
        citations.append(Citation(
            paper_id=chunk['id'],
            paper_title=chunk['title'],
            relevance_score=1.0 - chunk.get('distance', 0.5)
        ))
    
    context = "\n---\n".join(context_parts)
    
    # Build conversation history for context
    history_text = ""
    if request.history:
        history_text = "\n\nPrevious conversation:\n"
        for msg in request.history[-5:]:  # Last 5 messages
            history_text += f"{msg.role.upper()}: {msg.content}\n"
    
    # Build paper context section if a paper is selected
    paper_context = ""
    if request.paper_title:
        paper_context = f"\n\nCURRENT PAPER FOCUS: The user is asking about \"{request.paper_title}\". "
        paper_context += "Prioritize information from this paper when answering."
        if request.connected_papers:
            connections = ", ".join([f"{p.label} ({p.relationship})" for p in request.connected_papers[:3]])
            paper_context += f"\nConnected papers: {connections}"
    
    # Generate response with Gemini
    prompt = f"""You are a research assistant helping with academic papers. 
Answer the user's question based ONLY on the provided sources.
Always cite your sources using [Source N] notation.
If you cannot answer from the sources, say so.
{paper_context}
{history_text}

SOURCES:
{context}

USER QUESTION: {request.query}

Provide a helpful, accurate response with citations:"""

    try:
        response = await gemini.generate_content(prompt)
        response_text = response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate response: {e}")
    
    return ChatResponse(
        message=response_text,
        citations=citations,
        sources_used=relevant_chunks
    )


@router.post("/ask-about-paper/{paper_id}", response_model=ChatResponse)
async def ask_about_specific_paper(paper_id: str, request: ChatRequest):
    """
    Ask a question about a specific paper.
    
    Focuses the RAG search on a particular paper node.
    """
    vector_store = get_vector_store()
    gemini = get_gemini_client()
    
    # Try to find the paper in the vector store
    # First search includes the paper_id as part of query for specificity
    relevant_chunks = vector_store.search_similar(
        query_text=f"{paper_id} {request.query}",
        n_results=3,
        include_global=True,
        include_user=True
    )
    
    # Filter to prioritize the target paper
    target_chunks = [c for c in relevant_chunks if c['id'] == paper_id]
    other_chunks = [c for c in relevant_chunks if c['id'] != paper_id]
    
    # Combine with target paper first
    ordered_chunks = target_chunks + other_chunks[:2]
    
    if not ordered_chunks:
        return ChatResponse(
            message=f"I couldn't find paper {paper_id} in the index.",
            citations=[],
            sources_used=[]
        )
    
    # Build context
    context_parts = []
    citations = []
    
    for i, chunk in enumerate(ordered_chunks):
        is_target = chunk['id'] == paper_id
        context_parts.append(f"""
[Source {i+1}{' (TARGET PAPER)' if is_target else ''}: {chunk['title']} ({chunk['year']})]
{chunk.get('document', 'No content available')[:2000]}
""")
        citations.append(Citation(
            paper_id=chunk['id'],
            paper_title=chunk['title'],
            relevance_score=1.0 if is_target else (1.0 - chunk.get('distance', 0.5))
        ))
    
    context = "\n---\n".join(context_parts)
    
    prompt = f"""You are a research assistant. The user is asking about a specific paper.
Answer based on the sources, with special focus on the TARGET PAPER.
Cite sources using [Source N] notation.

SOURCES:
{context}

QUESTION: {request.query}

Answer:"""

    try:
        response = await gemini.generate_content(prompt)
        response_text = response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate response: {e}")
    
    return ChatResponse(
        message=response_text,
        citations=citations,
        sources_used=ordered_chunks
    )


@router.post("/explain-connection", response_model=ChatResponse)
async def explain_connection(source_id: str, target_id: str):
    """
    Explain the relationship between two papers.
    
    This powers the "Connection Explainer" hover feature.
    """
    vector_store = get_vector_store()
    gemini = get_gemini_client()
    
    # Get both papers
    all_papers_global = vector_store.get_all_papers("global")
    all_papers_user = vector_store.get_all_papers("user")
    all_papers = all_papers_global + all_papers_user
    
    source_paper = next((p for p in all_papers if p['id'] == source_id), None)
    target_paper = next((p for p in all_papers if p['id'] == target_id), None)
    
    if not source_paper or not target_paper:
        return ChatResponse(
            message="Could not find one or both papers.",
            citations=[],
            sources_used=[]
        )
    
    # Search for content about both papers
    combined_query = f"{source_paper['title']} {target_paper['title']}"
    chunks = vector_store.search_similar(combined_query, n_results=4)
    
    context = "\n".join([
        f"[{c['title']}]: {c.get('document', '')[:1000]}"
        for c in chunks
    ])
    
    prompt = f"""Explain the intellectual relationship between these two research papers:

PAPER A: {source_paper['title']} ({source_paper['year']})
PAPER B: {target_paper['title']} ({target_paper['year']})

Context from the papers:
{context}

Explain in 2-3 sentences how these papers are connected (e.g., does B build on A? 
Do they solve similar problems differently? Does B cite A?):"""

    try:
        response = await gemini.generate_content(prompt)
        explanation = response.text
    except Exception as e:
        explanation = f"Could not generate explanation: {e}"
    
    return ChatResponse(
        message=explanation,
        citations=[
            Citation(paper_id=source_id, paper_title=source_paper['title']),
            Citation(paper_id=target_id, paper_title=target_paper['title'])
        ],
        sources_used=chunks
    )
