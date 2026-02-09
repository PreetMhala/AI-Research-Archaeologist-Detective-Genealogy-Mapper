/**
 * SessionHistory Component
 * 
 * Shows papers added in the current session that haven't been checkpointed.
 * Allows users to add papers directly to the main graph or remove them.
 */
import React from 'react';

const SessionHistory = ({
    sessionPapers = [],
    onAddToGraph,
    onRemove,
    onViewDetails
}) => {
    if (sessionPapers.length === 0) {
        return (
            <div style={{
                padding: '40px 20px',
                textAlign: 'center',
                color: 'var(--text-muted, #64748b)'
            }}>
                <div style={{ fontSize: '32px', marginBottom: '12px' }}>📋</div>
                <p style={{ margin: '0 0 8px 0', fontSize: '14px' }}>
                    No uncheckpointed papers
                </p>
                <p style={{ margin: 0, fontSize: '12px' }}>
                    Papers added without saving a checkpoint will appear here.
                </p>
            </div>
        );
    }

    return (
        <div className="session-history">
            <div style={{
                padding: '12px 16px',
                borderBottom: '1px solid var(--border-color, #1e293b)',
            }}>
                <h4 style={{
                    margin: 0,
                    fontSize: '13px',
                    fontWeight: 600,
                    color: 'var(--text-primary, #f1f5f9)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px'
                }}>
                    📋 Session History
                    <span style={{
                        backgroundColor: 'var(--accent-purple, #8b5cf6)',
                        color: 'white',
                        fontSize: '11px',
                        padding: '2px 6px',
                        borderRadius: '10px',
                        fontWeight: 500
                    }}>
                        {sessionPapers.length} unsaved
                    </span>
                </h4>
                <p style={{
                    margin: '8px 0 0 0',
                    fontSize: '11px',
                    color: 'var(--text-muted, #64748b)'
                }}>
                    These papers will be lost on refresh unless checkpointed.
                </p>
            </div>

            <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
                {sessionPapers.map((item, idx) => (
                    <SessionPaperCard
                        key={item.paper?.id || idx}
                        paper={item.paper}
                        addedAt={item.added_at}
                        connections={item.connections}
                        dismissed={item.dismissed}
                        onAddToGraph={() => onAddToGraph(item.paper)}
                        onRemove={() => onRemove(item.paper?.id)}
                        onViewDetails={() => onViewDetails(item.paper)}
                    />
                ))}
            </div>

            {sessionPapers.length > 0 && (
                <div style={{
                    padding: '12px 16px',
                    borderTop: '1px solid var(--border-color, #1e293b)',
                    display: 'flex',
                    gap: '8px'
                }}>
                    <button
                        onClick={() => sessionPapers.forEach(p => onAddToGraph(p.paper))}
                        style={{
                            flex: 1,
                            padding: '10px',
                            fontSize: '12px',
                            fontWeight: 500,
                            backgroundColor: 'var(--accent-green, #22c55e)',
                            color: 'white',
                            border: 'none',
                            borderRadius: '6px',
                            cursor: 'pointer'
                        }}
                    >
                        ✓ Add All to Graph
                    </button>
                </div>
            )}
        </div>
    );
};

const SessionPaperCard = ({ paper, addedAt, connections, dismissed, onAddToGraph, onRemove, onViewDetails }) => {
    const formatTime = (isoString) => {
        const date = new Date(isoString);
        return date.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    return (
        <div style={{
            padding: '12px 16px',
            borderBottom: '1px solid var(--border-color, #1e293b)',
            backgroundColor: 'transparent',
            transition: 'background-color 0.15s'
        }}>
            <div style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: '12px'
            }}>
                {/* Status Indicator */}
                <div style={{
                    width: '8px',
                    height: '8px',
                    borderRadius: '50%',
                    backgroundColor: dismissed
                        ? 'var(--accent-red, #ef4444)'
                        : 'var(--accent-purple, #8b5cf6)',
                    marginTop: '6px',
                    flexShrink: 0
                }} />

                {/* Content */}
                <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <h5
                            style={{
                                margin: 0,
                                fontSize: '13px',
                                fontWeight: 500,
                                color: 'var(--text-primary, #f1f5f9)',
                                lineHeight: 1.4,
                                cursor: 'pointer',
                                flex: 1
                            }}
                            onClick={onViewDetails}
                        >
                            {paper?.title || 'Untitled Paper'}
                        </h5>
                        {dismissed && (
                            <span style={{
                                fontSize: '10px',
                                padding: '2px 6px',
                                borderRadius: '4px',
                                backgroundColor: 'rgba(239, 68, 68, 0.2)',
                                color: 'var(--accent-red, #ef4444)',
                                fontWeight: 500
                            }}>
                                Dismissed
                            </span>
                        )}
                    </div>

                    <div style={{
                        fontSize: '11px',
                        color: 'var(--text-muted, #64748b)',
                        marginTop: '4px'
                    }}>
                        {paper?.year || 'Unknown'} • Added at {formatTime(addedAt)}
                        {connections && connections.length > 0 && (
                            <span style={{ marginLeft: '8px' }}>
                                • 🔗 {connections.length} connection{connections.length > 1 ? 's' : ''}
                            </span>
                        )}
                    </div>

                    {/* Actions */}
                    <div style={{
                        marginTop: '8px',
                        display: 'flex',
                        gap: '6px'
                    }}>
                        <button
                            onClick={onAddToGraph}
                            style={{
                                padding: '4px 10px',
                                fontSize: '11px',
                                backgroundColor: 'var(--accent-green, #22c55e)',
                                color: 'white',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: 'pointer'
                            }}
                        >
                            + Add to Graph
                        </button>
                        <button
                            onClick={onRemove}
                            style={{
                                padding: '4px 10px',
                                fontSize: '11px',
                                backgroundColor: 'transparent',
                                color: 'var(--text-muted, #64748b)',
                                border: '1px solid var(--border-color, #334155)',
                                borderRadius: '4px',
                                cursor: 'pointer'
                            }}
                        >
                            Remove
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default SessionHistory;
