"""
Checkpoint models for Memory Checkpointing System.

Implements delta-based storage for efficient checkpoint management,
similar to Git for research maps.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Literal, Any
from datetime import datetime
from enum import Enum
import uuid


class FilterDecision(str, Enum):
    """User decision on discovered paper links."""
    ACCEPT = "accept"
    DISMISS = "dismiss"
    PENDING = "pending"


class Position(BaseModel):
    """2D position on the graph canvas."""
    x: float
    y: float


class ViewportState(BaseModel):
    """Current view state of the graph canvas."""
    x: float = 0.0
    y: float = 0.0
    zoom: float = 1.0


class NodeModification(BaseModel):
    """Track individual node changes by user."""
    paper_id: str
    position: Optional[Position] = None
    custom_label: Optional[str] = None
    color_override: Optional[str] = None
    manual_connections: List[str] = Field(default_factory=list)


class Annotation(BaseModel):
    """User annotation on a paper."""
    paper_id: str
    note: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    highlight_color: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class EdgeDelta(BaseModel):
    """Delta for edge changes."""
    source_id: str
    target_id: str
    edge_type: str
    label: str
    is_manual: bool = False  # User-created vs auto-discovered


class FilterRecord(BaseModel):
    """Record of a filter decision on a discovered paper."""
    paper_id: str
    decision: FilterDecision
    decided_at: datetime = Field(default_factory=datetime.utcnow)
    reason: Optional[str] = None


class CheckpointDelta(BaseModel):
    """
    Delta changes for efficient checkpoint storage.
    
    Instead of storing full graph state, we store only what changed.
    Full state can be reconstructed by replaying deltas from root.
    """
    checkpoint_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    parent_id: Optional[str] = None  # For branching history
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_label: str = Field(default="Auto-save")
    
    # Node changes
    nodes_added: List[str] = Field(default_factory=list)  # Paper IDs
    nodes_removed: List[str] = Field(default_factory=list)
    nodes_modified: List[NodeModification] = Field(default_factory=list)
    
    # Edge changes
    edges_added: List[EdgeDelta] = Field(default_factory=list)
    edges_removed: List[str] = Field(default_factory=list)  # "source_id:target_id"
    
    # User annotations
    annotations_changed: List[Annotation] = Field(default_factory=list)
    
    # Filter decisions (Tick/Cross)
    filter_decisions: List[FilterRecord] = Field(default_factory=list)
    
    # View state
    viewport: Optional[ViewportState] = None
    collapsed_clusters: List[str] = Field(default_factory=list)
    
    # NEW: Full paper data for papers not in graph DB
    papers_data: List[Dict[str, Any]] = Field(default_factory=list)


class CheckpointSummary(BaseModel):
    """Summary view of a checkpoint for listing."""
    checkpoint_id: str
    parent_id: Optional[str]
    user_label: str
    timestamp: datetime
    nodes_count: int
    edges_count: int
    has_annotations: bool


class CheckpointCreateRequest(BaseModel):
    """Request to create a new checkpoint."""
    label: str = Field(default="Manual save")
    nodes_added: List[str] = Field(default_factory=list)
    nodes_removed: List[str] = Field(default_factory=list)
    nodes_modified: List[NodeModification] = Field(default_factory=list)
    edges_added: List[EdgeDelta] = Field(default_factory=list)
    edges_removed: List[str] = Field(default_factory=list)
    annotations: List[Annotation] = Field(default_factory=list)
    filter_decisions: List[FilterRecord] = Field(default_factory=list)
    viewport: Optional[ViewportState] = None
    # NEW: Store full paper data for papers not in graph DB
    papers_data: Optional[List[Dict]] = Field(default_factory=list)


class CheckpointLoadResponse(BaseModel):
    """Response when loading a checkpoint - full reconstructed state."""
    checkpoint_id: str
    user_label: str
    timestamp: datetime
    
    # Full graph state at this checkpoint
    node_ids: List[str]
    edges: List[EdgeDelta]
    annotations: Dict[str, Annotation]  # paper_id -> annotation
    filter_states: Dict[str, FilterDecision]  # paper_id -> decision
    viewport: ViewportState
    collapsed_clusters: List[str]
    # NEW: Full paper data for papers not in graph DB
    papers_data: List[Dict[str, Any]] = Field(default_factory=list)


class BranchCreateRequest(BaseModel):
    """Request to create a branch from a checkpoint."""
    from_checkpoint_id: str
    branch_label: str
