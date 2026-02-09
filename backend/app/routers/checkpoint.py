"""
Checkpoint API Router.

Provides REST endpoints for memory checkpoint operations:
- Save/Load checkpoints (per user)
- List checkpoint history
- Create branches
- Delete checkpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from app.models.checkpoint import (
    CheckpointDelta,
    CheckpointSummary,
    CheckpointLoadResponse,
    CheckpointCreateRequest,
    BranchCreateRequest
)
from app.core.checkpoint_store import get_checkpoint_store

router = APIRouter(prefix="/checkpoints", tags=["checkpoints"])


@router.post("", response_model=dict)
async def create_checkpoint(
    request: CheckpointCreateRequest,
    user_id: str = Query("", description="Clerk user ID for user isolation")
):
    """
    Save a new checkpoint of the current research map state.
    
    The checkpoint stores delta changes from the previous state.
    Checkpoints are isolated per user.
    """
    store = get_checkpoint_store()
    
    delta = CheckpointDelta(
        user_label=request.label,
        nodes_added=request.nodes_added,
        nodes_removed=request.nodes_removed,
        nodes_modified=request.nodes_modified,
        edges_added=request.edges_added,
        edges_removed=request.edges_removed,
        annotations_changed=request.annotations,
        filter_decisions=request.filter_decisions,
        viewport=request.viewport,
        papers_data=request.papers_data or [],  # Store full paper data
    )
    
    checkpoint_id = store.save_checkpoint(delta, user_id=user_id)
    
    return {
        "checkpoint_id": checkpoint_id,
        "message": f"Checkpoint '{request.label}' saved successfully"
    }


@router.get("", response_model=List[CheckpointSummary])
async def list_checkpoints(
    user_id: str = Query("", description="Clerk user ID for filtering"),
    limit: int = 50
):
    """
    List all checkpoints in reverse chronological order for a specific user.
    
    Args:
        user_id: Clerk user ID for filtering checkpoints
        limit: Maximum number of checkpoints to return (default 50)
    """
    store = get_checkpoint_store()
    return store.list_checkpoints(user_id=user_id, limit=limit)


@router.get("/latest", response_model=CheckpointLoadResponse)
async def get_latest_checkpoint(
    user_id: str = Query("", description="Clerk user ID for filtering")
):
    """
    Get the most recent checkpoint's full state for a user.
    
    Used on page load to restore the last saved session.
    Returns 404 if no checkpoints exist for this user (fresh start).
    """
    store = get_checkpoint_store()
    latest_id = store.get_latest_checkpoint_id(user_id=user_id)
    
    if not latest_id:
        raise HTTPException(status_code=404, detail="No checkpoints found")
    
    state = store.reconstruct_state(latest_id)
    if not state:
        raise HTTPException(status_code=404, detail="Failed to reconstruct state")
    
    return state


@router.get("/{checkpoint_id}", response_model=CheckpointLoadResponse)
async def load_checkpoint(checkpoint_id: str):
    """
    Load a specific checkpoint and reconstruct full graph state.
    
    Returns the complete state of the research map at that checkpoint,
    reconstructed by walking the delta chain.
    """
    store = get_checkpoint_store()
    state = store.reconstruct_state(checkpoint_id)
    
    if not state:
        raise HTTPException(status_code=404, detail="Checkpoint not found")
    
    return state


@router.post("/{checkpoint_id}/branch", response_model=dict)
async def create_branch(checkpoint_id: str, request: BranchCreateRequest):
    """
    Create a new branch from an existing checkpoint.
    
    Useful for exploring alternative research paths without
    losing the original exploration.
    """
    store = get_checkpoint_store()
    new_id = store.create_branch(checkpoint_id, request.branch_label)
    
    if not new_id:
        raise HTTPException(status_code=404, detail="Source checkpoint not found")
    
    return {
        "checkpoint_id": new_id,
        "message": f"Branch '{request.branch_label}' created from {checkpoint_id}"
    }


@router.delete("/{checkpoint_id}", response_model=dict)
async def delete_checkpoint(checkpoint_id: str):
    """
    Delete a checkpoint.
    
    Cannot delete checkpoints that have child checkpoints depending on them.
    """
    store = get_checkpoint_store()
    success = store.delete_checkpoint(checkpoint_id)
    
    if not success:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete checkpoint with dependents"
        )
    
    return {"message": f"Checkpoint {checkpoint_id} deleted"}
