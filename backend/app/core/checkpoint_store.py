"""
SQLite-backed Checkpoint Store.

Provides persistent storage for research map checkpoints with:
- Delta-based storage for efficiency
- Full state reconstruction
- Branching support
- Query by timestamp or label
"""
import sqlite3
import json
import os
from typing import Optional, List, Dict
from datetime import datetime
from contextlib import contextmanager

from app.core.config import get_settings
from app.models.checkpoint import (
    CheckpointDelta,
    CheckpointSummary,
    CheckpointLoadResponse,
    ViewportState,
    Annotation,
    FilterDecision,
    EdgeDelta,
    NodeModification,
    FilterRecord
)


class CheckpointStore:
    """SQLite-backed checkpoint storage with delta compression."""
    
    def __init__(self):
        settings = get_settings()
        db_dir = os.path.dirname(settings.chroma_persist_directory)
        self.db_path = os.path.join(db_dir, "checkpoints.db")
        self._init_db()
    
    def _init_db(self):
        """Initialize the SQLite database schema."""
        with self._get_connection() as conn:
            # Create table with user_id column (for new installations)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS checkpoints (
                    checkpoint_id TEXT PRIMARY KEY,
                    parent_id TEXT,
                    user_id TEXT NOT NULL DEFAULT '',
                    user_label TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    delta_json TEXT NOT NULL,
                    FOREIGN KEY (parent_id) REFERENCES checkpoints(checkpoint_id)
                )
            """)
            
            # Migration: Add user_id column if table already exists (for existing installations)
            try:
                conn.execute("ALTER TABLE checkpoints ADD COLUMN user_id TEXT NOT NULL DEFAULT ''")
                print("Migration: Added user_id column to checkpoints table")
            except Exception as e:
                # Column already exists or migration already done
                pass
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_timestamp 
                ON checkpoints(timestamp DESC)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_parent 
                ON checkpoints(parent_id)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_user_id 
                ON checkpoints(user_id)
            """)
            conn.commit()
    
    @contextmanager
    def _get_connection(self):
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def save_checkpoint(self, delta: CheckpointDelta, user_id: str = "") -> str:
        """
        Save a new checkpoint delta.
        
        Args:
            delta: The checkpoint delta to save
            user_id: Clerk user ID for user isolation
            
        Returns:
            The checkpoint ID
        """
        with self._get_connection() as conn:
            # If no parent specified, find the latest checkpoint FOR THIS USER
            if delta.parent_id is None and user_id:
                cursor = conn.execute(
                    "SELECT checkpoint_id FROM checkpoints WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1",
                    (user_id,)
                )
                row = cursor.fetchone()
                if row:
                    delta.parent_id = row["checkpoint_id"]
            
            delta_dict = delta.model_dump(mode="json")
            delta_json = json.dumps(delta_dict)
            
            conn.execute("""
                INSERT INTO checkpoints (checkpoint_id, parent_id, user_id, user_label, timestamp, delta_json)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                delta.checkpoint_id,
                delta.parent_id,
                user_id,
                delta.user_label,
                delta.timestamp.isoformat(),
                delta_json
            ))
            conn.commit()
            
        return delta.checkpoint_id
    
    def list_checkpoints(self, user_id: str = "", limit: int = 50) -> List[CheckpointSummary]:
        """
        List checkpoints in reverse chronological order for a specific user.
        
        Args:
            user_id: Clerk user ID for filtering
            limit: Maximum number of checkpoints to return
            
        Returns:
            List of checkpoint summaries
        """
        with self._get_connection() as conn:
            cursor = conn.execute("""
                SELECT checkpoint_id, parent_id, user_label, timestamp, delta_json
                FROM checkpoints
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (user_id, limit))
            
            summaries = []
            for row in cursor.fetchall():
                delta_dict = json.loads(row["delta_json"])
                summaries.append(CheckpointSummary(
                    checkpoint_id=row["checkpoint_id"],
                    parent_id=row["parent_id"],
                    user_label=row["user_label"],
                    timestamp=datetime.fromisoformat(row["timestamp"]),
                    nodes_count=len(delta_dict.get("nodes_added", [])),
                    edges_count=len(delta_dict.get("edges_added", [])),
                    has_annotations=len(delta_dict.get("annotations_changed", [])) > 0
                ))
            
            return summaries
    
    def get_latest_checkpoint_id(self, user_id: str = "") -> Optional[str]:
        """Get the ID of the most recent checkpoint for a user."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT checkpoint_id FROM checkpoints WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1",
                (user_id,)
            )
            row = cursor.fetchone()
            return row["checkpoint_id"] if row else None
    
    def get_checkpoint_delta(self, checkpoint_id: str) -> Optional[CheckpointDelta]:
        """Get a single checkpoint delta by ID."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT delta_json FROM checkpoints WHERE checkpoint_id = ?",
                (checkpoint_id,)
            )
            row = cursor.fetchone()
            if row:
                delta_dict = json.loads(row["delta_json"])
                return CheckpointDelta(**delta_dict)
            return None
    
    def reconstruct_state(self, checkpoint_id: str) -> Optional[CheckpointLoadResponse]:
        """
        Reconstruct full graph state at a given checkpoint.
        
        Walks the delta chain from root to target checkpoint,
        applying each delta in order.
        
        Args:
            checkpoint_id: Target checkpoint to reconstruct
            
        Returns:
            Full graph state at that checkpoint
        """
        # Build the chain of deltas from root to target
        delta_chain = []
        current_id = checkpoint_id
        
        with self._get_connection() as conn:
            while current_id:
                cursor = conn.execute(
                    "SELECT delta_json, parent_id FROM checkpoints WHERE checkpoint_id = ?",
                    (current_id,)
                )
                row = cursor.fetchone()
                if not row:
                    break
                    
                delta_dict = json.loads(row["delta_json"])
                delta_chain.append(CheckpointDelta(**delta_dict))
                current_id = row["parent_id"]
        
        if not delta_chain:
            return None
        
        # Reverse to apply from oldest to newest
        delta_chain.reverse()
        
        # Reconstruct state by applying deltas
        node_ids: set = set()
        edges: Dict[str, EdgeDelta] = {}  # "source:target" -> edge
        annotations: Dict[str, Annotation] = {}
        filter_states: Dict[str, FilterDecision] = {}
        viewport = ViewportState()
        collapsed_clusters: List[str] = []
        papers_data: Dict[str, dict] = {}  # paper_id -> paper data
        
        target_delta = None
        for delta in delta_chain:
            target_delta = delta
            
            # Apply node changes
            node_ids.update(delta.nodes_added)
            node_ids -= set(delta.nodes_removed)
            
            # Apply edge changes
            for edge in delta.edges_added:
                key = f"{edge.source_id}:{edge.target_id}"
                edges[key] = edge
            for edge_key in delta.edges_removed:
                edges.pop(edge_key, None)
            
            # Apply annotations
            for ann in delta.annotations_changed:
                annotations[ann.paper_id] = ann
            
            # Apply filter decisions
            for fr in delta.filter_decisions:
                filter_states[fr.paper_id] = fr.decision
            
            # Apply viewport (take latest)
            if delta.viewport:
                viewport = delta.viewport
            
            # Apply collapsed clusters
            if delta.collapsed_clusters:
                collapsed_clusters = delta.collapsed_clusters
            
            # Apply papers_data (accumulate all)
            if hasattr(delta, 'papers_data') and delta.papers_data:
                for paper in delta.papers_data:
                    if isinstance(paper, dict) and 'id' in paper:
                        papers_data[paper['id']] = paper
        
        return CheckpointLoadResponse(
            checkpoint_id=checkpoint_id,
            user_label=target_delta.user_label if target_delta else "Unknown",
            timestamp=target_delta.timestamp if target_delta else datetime.utcnow(),
            node_ids=list(node_ids),
            edges=list(edges.values()),
            annotations=annotations,
            filter_states=filter_states,
            viewport=viewport,
            collapsed_clusters=collapsed_clusters,
            papers_data=list(papers_data.values())
        )
    
    def create_branch(self, from_checkpoint: str, label: str) -> Optional[str]:
        """
        Create a new branch from an existing checkpoint.
        
        Args:
            from_checkpoint: Checkpoint ID to branch from
            label: Label for the new branch
            
        Returns:
            New checkpoint ID for the branch head
        """
        # Verify the source checkpoint exists
        source = self.get_checkpoint_delta(from_checkpoint)
        if not source:
            return None
        
        # Create a new empty delta as branch head
        branch_delta = CheckpointDelta(
            parent_id=from_checkpoint,
            user_label=f"Branch: {label}",
        )
        
        return self.save_checkpoint(branch_delta)
    
    def delete_checkpoint(self, checkpoint_id: str) -> bool:
        """
        Delete a checkpoint.
        
        Note: Cannot delete if other checkpoints depend on it.
        
        Args:
            checkpoint_id: Checkpoint to delete
            
        Returns:
            True if deleted, False if has dependents
        """
        with self._get_connection() as conn:
            # Check for dependents
            cursor = conn.execute(
                "SELECT COUNT(*) FROM checkpoints WHERE parent_id = ?",
                (checkpoint_id,)
            )
            if cursor.fetchone()[0] > 0:
                return False
            
            conn.execute(
                "DELETE FROM checkpoints WHERE checkpoint_id = ?",
                (checkpoint_id,)
            )
            conn.commit()
            return True


# Singleton instance
_checkpoint_store: Optional[CheckpointStore] = None


def get_checkpoint_store() -> CheckpointStore:
    """Get or create the checkpoint store singleton."""
    global _checkpoint_store
    if _checkpoint_store is None:
        _checkpoint_store = CheckpointStore()
    return _checkpoint_store
