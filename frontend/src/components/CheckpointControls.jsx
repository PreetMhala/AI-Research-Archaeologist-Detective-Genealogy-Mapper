/**
 * CheckpointControls Component
 * 
 * Controls for saving, loading, and managing research map checkpoints.
 * Implements "Git for Research" functionality with per-user isolation.
 */
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

const CheckpointControls = ({
    currentState,      // Current graph state for saving
    currentNodes,      // Current nodes on canvas (from React Flow)
    onLoadCheckpoint,  // Callback when checkpoint is loaded
    onCheckpointSaved, // Callback after save
    userId             // Clerk user ID for user isolation
}) => {
    const [checkpoints, setCheckpoints] = useState([]);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [isSaving, setIsSaving] = useState(false);
    const [saveLabel, setSaveLabel] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    useEffect(() => {
        if (userId) {
            loadCheckpoints();
        }
    }, [userId]);

    const loadCheckpoints = async () => {
        if (!userId) return;
        try {
            const response = await axios.get(`${API_BASE}/checkpoints?user_id=${encodeURIComponent(userId)}&limit=20`);
            setCheckpoints(response.data);
        } catch (error) {
            console.error('Failed to load checkpoints:', error);
        }
    };

    const handleSave = async () => {
        if (!saveLabel.trim()) return;

        setIsSaving(true);
        try {
            // Get node IDs from the actual canvas nodes (React Flow state)
            // This includes user-uploaded papers and discovered papers, not just DB papers
            const canvasNodeIds = currentNodes ? currentNodes.map(n => n.id) : [];

            // Extract full paper data from nodes for restoration
            // CRITICAL: Include ALL fields needed for proper layout and display
            const papersData = currentNodes ? currentNodes.map(n => ({
                id: n.id,
                title: n.data?.title || 'Unknown',
                year: n.data?.year,
                authors: n.data?.authors || [],
                abstract: n.data?.abstract || '',
                // CRITICAL: Domain fields for proper column layout
                domain: n.data?.domain || 'LLM',
                sub_domain: n.data?.sub_domain || 'General',
                problem_cluster: n.data?.problem_cluster || 'General',
                // DNA fingerprint
                dna: n.data?.dna || null,
                // Node type and status
                node_type: n.data?.node_type || 'global',
                status: n.data?.status || 'core',
                // Discovery metadata
                discovery_source: n.data?.discovery_source || null,
                discovered_via: n.data?.discovered_via || null,
                contribution_summary: n.data?.contribution_summary || null,
                // URL/links
                url: n.data?.url || '',
                arxiv_id: n.data?.arxiv_id || '',
                semantic_scholar_id: n.data?.semantic_scholar_id || '',
                // Position for layout restoration
                x: n.position?.x || 0,
                y: n.position?.y || 0,
            })) : [];

            const payload = {
                label: saveLabel,
                // CRITICAL: Use canvas node IDs, not database node IDs
                nodes_added: canvasNodeIds.length > 0
                    ? canvasNodeIds
                    : (currentState?.allNodeIds || currentState?.nodesAdded || []),
                nodes_removed: currentState?.nodesRemoved || [],
                annotations: currentState?.annotations || [],
                filter_decisions: currentState?.filterDecisions || [],
                viewport: currentState?.viewport || null,
                // NEW: Include full paper data for restoration
                papers_data: papersData,
            };

            console.log('Saving checkpoint with nodes:', payload.nodes_added);
            console.log('Papers data count:', payload.papers_data.length);

            const response = await axios.post(`${API_BASE}/checkpoints?user_id=${encodeURIComponent(userId || '')}`, payload);
            setSaveLabel('');
            loadCheckpoints();
            if (onCheckpointSaved) {
                onCheckpointSaved(response.data.checkpoint_id);
            }
        } catch (error) {
            console.error('Failed to save checkpoint:', error);
        } finally {
            setIsSaving(false);
        }
    };

    const handleLoad = async (checkpointId) => {
        setIsLoading(true);
        try {
            const response = await axios.get(`${API_BASE}/checkpoints/${checkpointId}`);
            if (onLoadCheckpoint) {
                onLoadCheckpoint(response.data);
            }
            setIsModalOpen(false);
        } catch (error) {
            console.error('Failed to load checkpoint:', error);
        } finally {
            setIsLoading(false);
        }
    };

    const handleDelete = async (checkpointId, e) => {
        e.stopPropagation();
        if (!confirm('Delete this checkpoint?')) return;

        try {
            await axios.delete(`${API_BASE}/checkpoints/${checkpointId}`);
            loadCheckpoints();
        } catch (error) {
            console.error('Failed to delete checkpoint:', error);
            alert('Cannot delete: checkpoint has dependents');
        }
    };

    const formatDate = (timestamp) => {
        const date = new Date(timestamp);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    return (
        <div className="checkpoint-controls">
            {/* Quick Save Bar */}
            <div style={{
                display: 'flex',
                gap: '8px',
                padding: '12px 16px',
                borderBottom: '1px solid var(--border-color, #1e293b)',
                alignItems: 'center'
            }}>
                <input
                    type="text"
                    value={saveLabel}
                    onChange={(e) => setSaveLabel(e.target.value)}
                    placeholder="Checkpoint name..."
                    style={{
                        flex: 1,
                        padding: '8px 12px',
                        fontSize: '12px',
                        backgroundColor: 'var(--input-bg, #1e293b)',
                        border: '1px solid var(--border-color, #334155)',
                        borderRadius: '6px',
                        color: 'var(--text-primary, #f1f5f9)',
                        outline: 'none'
                    }}
                />
                <button
                    onClick={handleSave}
                    disabled={isSaving || !saveLabel.trim()}
                    style={{
                        padding: '8px 14px',
                        fontSize: '12px',
                        backgroundColor: 'var(--accent-green, #22c55e)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '6px',
                        cursor: isSaving || !saveLabel.trim() ? 'not-allowed' : 'pointer',
                        opacity: isSaving || !saveLabel.trim() ? 0.5 : 1,
                        whiteSpace: 'nowrap'
                    }}
                >
                    {isSaving ? '...' : '💾 Save'}
                </button>
                <button
                    onClick={() => setIsModalOpen(true)}
                    style={{
                        padding: '8px 14px',
                        fontSize: '12px',
                        backgroundColor: 'var(--button-bg, #1e293b)',
                        color: 'var(--text-secondary, #94a3b8)',
                        border: '1px solid var(--border-color, #334155)',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        whiteSpace: 'nowrap'
                    }}
                >
                    📜 History
                </button>
            </div>

            {/* Recent Checkpoints Preview */}
            {checkpoints.length > 0 && (
                <div style={{
                    padding: '8px 16px',
                    fontSize: '11px',
                    color: 'var(--text-muted, #64748b)',
                    borderBottom: '1px solid var(--border-color, #1e293b)'
                }}>
                    Recent: {checkpoints.slice(0, 3).map(cp => cp.user_label).join(' → ')}
                </div>
            )}

            {/* History Modal */}
            {isModalOpen && (
                <div style={{
                    position: 'fixed',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    backgroundColor: 'rgba(0, 0, 0, 0.7)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    zIndex: 1000
                }} onClick={() => setIsModalOpen(false)}>
                    <div
                        style={{
                            width: '480px',
                            maxHeight: '70vh',
                            backgroundColor: 'var(--panel-bg, #0f172a)',
                            borderRadius: '12px',
                            border: '1px solid var(--border-color, #334155)',
                            overflow: 'hidden'
                        }}
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div style={{
                            padding: '16px 20px',
                            borderBottom: '1px solid var(--border-color, #1e293b)',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center'
                        }}>
                            <h3 style={{
                                margin: 0,
                                fontSize: '16px',
                                color: 'var(--text-primary, #f1f5f9)'
                            }}>
                                📜 Checkpoint History
                            </h3>
                            <button
                                onClick={() => setIsModalOpen(false)}
                                style={{
                                    background: 'none',
                                    border: 'none',
                                    color: 'var(--text-secondary, #94a3b8)',
                                    fontSize: '20px',
                                    cursor: 'pointer'
                                }}
                            >
                                ×
                            </button>
                        </div>

                        <div style={{
                            maxHeight: '50vh',
                            overflowY: 'auto',
                            padding: '8px 0'
                        }}>
                            {checkpoints.length === 0 ? (
                                <div style={{
                                    padding: '40px 20px',
                                    textAlign: 'center',
                                    color: 'var(--text-muted, #64748b)'
                                }}>
                                    No checkpoints saved yet.
                                </div>
                            ) : (
                                checkpoints.map((cp, idx) => (
                                    <div
                                        key={cp.checkpoint_id}
                                        onClick={() => handleLoad(cp.checkpoint_id)}
                                        style={{
                                            padding: '12px 20px',
                                            cursor: 'pointer',
                                            borderBottom: '1px solid var(--border-color, #1e293b)',
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '12px',
                                            transition: 'background-color 0.15s'
                                        }}
                                        onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'var(--hover-bg, #1e293b)'}
                                        onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                                    >
                                        <div style={{
                                            width: '24px',
                                            height: '24px',
                                            borderRadius: '50%',
                                            backgroundColor: idx === 0
                                                ? 'var(--accent-green, #22c55e)'
                                                : 'var(--button-bg, #334155)',
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            fontSize: '10px',
                                            color: 'white',
                                            flexShrink: 0
                                        }}>
                                            {idx === 0 ? '●' : idx + 1}
                                        </div>

                                        <div style={{ flex: 1 }}>
                                            <div style={{
                                                fontSize: '13px',
                                                fontWeight: 500,
                                                color: 'var(--text-primary, #f1f5f9)',
                                                marginBottom: '2px'
                                            }}>
                                                {cp.user_label}
                                            </div>
                                            <div style={{
                                                fontSize: '11px',
                                                color: 'var(--text-muted, #64748b)'
                                            }}>
                                                {formatDate(cp.timestamp)} • {cp.nodes_count} nodes
                                                {cp.has_annotations && ' • 📝'}
                                            </div>
                                        </div>

                                        <button
                                            onClick={(e) => handleDelete(cp.checkpoint_id, e)}
                                            style={{
                                                background: 'none',
                                                border: 'none',
                                                color: 'var(--text-muted, #64748b)',
                                                fontSize: '14px',
                                                cursor: 'pointer',
                                                padding: '4px 8px'
                                            }}
                                        >
                                            🗑
                                        </button>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default CheckpointControls;
