"""
Session Papers Store.

Tracks papers added during the current session that haven't been checkpointed yet.
These papers appear in the "History" panel and can be added to the main graph
by checkpointing or directly from the history.
"""
from typing import List, Dict, Optional
from pydantic import BaseModel
from datetime import datetime
from app.models import Paper, Edge


class SessionPaper(BaseModel):
    """A paper in the current session, not yet checkpointed."""
    paper: Dict  # Paper data
    edges: List[Dict] = []  # Related edges
    added_at: datetime
    is_checkpointed: bool = False


# In-memory session storage (resets on server restart)
_session_papers: Dict[str, SessionPaper] = {}
_session_edges: List[Dict] = []


def add_session_paper(paper: Dict, edges: List[Dict] = None):
    """Add a paper to the current session."""
    paper_id = paper.get("id", str(datetime.utcnow().timestamp()))
    _session_papers[paper_id] = SessionPaper(
        paper=paper,
        edges=edges or [],
        added_at=datetime.utcnow()
    )
    if edges:
        _session_edges.extend(edges)
    return paper_id


def get_session_papers() -> List[SessionPaper]:
    """Get all papers in the current session."""
    return list(_session_papers.values())


def get_uncheckpointed_papers() -> List[SessionPaper]:
    """Get papers that haven't been checkpointed yet."""
    return [p for p in _session_papers.values() if not p.is_checkpointed]


def get_session_edges() -> List[Dict]:
    """Get all edges added in this session."""
    return _session_edges


def mark_as_checkpointed(paper_ids: List[str]):
    """Mark papers as checkpointed after save."""
    for pid in paper_ids:
        if pid in _session_papers:
            _session_papers[pid].is_checkpointed = True


def add_paper_from_history(paper_id: str) -> bool:
    """Add an uncheckpointed paper directly to the main graph."""
    if paper_id in _session_papers:
        _session_papers[paper_id].is_checkpointed = True
        return True
    return False


def clear_session():
    """Clear all session data (called on new session)."""
    global _session_papers, _session_edges
    _session_papers = {}
    _session_edges = []
