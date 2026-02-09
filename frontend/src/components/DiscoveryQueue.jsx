/**
 * DiscoveryQueue Component
 * 
 * Displays discovered paper links pending user review.
 * Implements the Tick/Cross filter system for quick decisions.
 */
import React, { useState } from 'react';

const DiscoveryQueue = ({
    pendingLinks = [],
    onAccept,
    onDismiss,
    onViewDetails
}) => {
    const [filter, setFilter] = useState('pending'); // 'pending', 'accepted', 'dismissed'
    const [expandedId, setExpandedId] = useState(null);

    const filteredLinks = pendingLinks.filter(link => {
        if (filter === 'pending') return link.status === 'pending' || !link.status;
        return link.status === filter;
    });

    const getSourceBadge = (source) => {
        const badges = {
            semantic_scholar: { label: 'S2', color: '#3b82f6' },
            crossref: { label: 'CR', color: '#10b981' },
            serper: { label: 'Web', color: '#f59e0b' },
            llm_parse: { label: 'AI', color: '#8b5cf6' },
        };
        return badges[source] || { label: '?', color: '#64748b' };
    };

    return (
        <div className="discovery-queue">
            <div className="queue-header" style={{
                padding: '12px 16px',
                borderBottom: '1px solid var(--border-color, #1e293b)',
            }}>
                <h4 style={{
                    margin: '0 0 12px 0',
                    fontSize: '13px',
                    fontWeight: 600,
                    color: 'var(--text-primary, #f1f5f9)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px'
                }}>
                    🔍 Discovery Queue
                    {pendingLinks.filter(l => l.status === 'pending' || !l.status).length > 0 && (
                        <span style={{
                            backgroundColor: 'var(--accent-blue, #3b82f6)',
                            color: 'white',
                            fontSize: '11px',
                            padding: '2px 6px',
                            borderRadius: '10px',
                            fontWeight: 500
                        }}>
                            {pendingLinks.filter(l => l.status === 'pending' || !l.status).length}
                        </span>
                    )}
                </h4>

                <div style={{ display: 'flex', gap: '4px' }}>
                    {['pending', 'accepted', 'dismissed'].map(f => (
                        <button
                            key={f}
                            onClick={() => setFilter(f)}
                            style={{
                                padding: '4px 10px',
                                fontSize: '11px',
                                backgroundColor: filter === f
                                    ? 'var(--accent-blue, #3b82f6)'
                                    : 'var(--button-bg, #1e293b)',
                                color: filter === f ? 'white' : 'var(--text-secondary, #94a3b8)',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                textTransform: 'capitalize'
                            }}
                        >
                            {f}
                        </button>
                    ))}
                </div>
            </div>

            <div className="queue-list" style={{
                maxHeight: '400px',
                overflowY: 'auto',
            }}>
                {filteredLinks.length === 0 ? (
                    <div style={{
                        padding: '24px 16px',
                        textAlign: 'center',
                        color: 'var(--text-muted, #64748b)',
                        fontSize: '13px'
                    }}>
                        {filter === 'pending'
                            ? 'No pending discoveries. Upload a paper to find new links!'
                            : `No ${filter} links yet.`
                        }
                    </div>
                ) : (
                    filteredLinks.map(link => (
                        <DiscoveryCard
                            key={link.paper_id}
                            link={link}
                            isExpanded={expandedId === link.paper_id}
                            onToggleExpand={() => setExpandedId(
                                expandedId === link.paper_id ? null : link.paper_id
                            )}
                            onAccept={() => onAccept(link)}
                            onDismiss={() => onDismiss(link)}
                            onViewDetails={() => onViewDetails(link)}
                            getSourceBadge={getSourceBadge}
                        />
                    ))
                )}
            </div>
        </div>
    );
};

const DiscoveryCard = ({
    link,
    isExpanded,
    onToggleExpand,
    onAccept,
    onDismiss,
    onViewDetails,
    getSourceBadge
}) => {
    const badge = getSourceBadge(link.source);
    const isPending = link.status === 'pending' || !link.status;

    return (
        <div
            className="discovery-card"
            style={{
                padding: '12px 16px',
                borderBottom: '1px solid var(--border-color, #1e293b)',
                backgroundColor: isExpanded ? 'var(--hover-bg, #1e293b)' : 'transparent',
                transition: 'background-color 0.15s',
                opacity: isPending ? 1 : 0.6
            }}
        >
            <div
                style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '12px',
                    cursor: 'pointer'
                }}
                onClick={onToggleExpand}
            >
                {/* Source Badge */}
                <span style={{
                    padding: '2px 6px',
                    fontSize: '10px',
                    fontWeight: 600,
                    backgroundColor: badge.color,
                    color: 'white',
                    borderRadius: '3px',
                    flexShrink: 0
                }}>
                    {badge.label}
                </span>

                {/* Title & Info */}
                <div style={{ flex: 1, minWidth: 0 }}>
                    <h5 style={{
                        margin: 0,
                        fontSize: '13px',
                        fontWeight: 500,
                        color: 'var(--text-primary, #f1f5f9)',
                        lineHeight: 1.4,
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: isExpanded ? 'normal' : 'nowrap'
                    }}>
                        {link.title}
                    </h5>

                    <div style={{
                        fontSize: '11px',
                        color: 'var(--text-muted, #64748b)',
                        marginTop: '4px'
                    }}>
                        {link.year} • Confidence: {Math.round((link.confidence || 0.5) * 100)}%
                    </div>
                </div>

                {/* Status Icon */}
                {!isPending && (
                    <span style={{ fontSize: '16px' }}>
                        {link.status === 'accepted' ? '✓' : '✗'}
                    </span>
                )}
            </div>

            {/* Expanded Content */}
            {isExpanded && (
                <div style={{ marginTop: '12px', marginLeft: '36px' }}>
                    {link.abstract && (
                        <p style={{
                            fontSize: '12px',
                            color: 'var(--text-secondary, #94a3b8)',
                            margin: '0 0 12px 0',
                            lineHeight: 1.5
                        }}>
                            {link.abstract.slice(0, 200)}
                            {link.abstract.length > 200 && '...'}
                        </p>
                    )}

                    {link.discovered_via && (
                        <div style={{
                            fontSize: '11px',
                            color: 'var(--text-muted, #64748b)',
                            marginBottom: '12px'
                        }}>
                            Found via: {link.discovered_via}
                        </div>
                    )}

                    {/* Action Buttons */}
                    {isPending && (
                        <div style={{ display: 'flex', gap: '8px' }}>
                            <button
                                onClick={(e) => { e.stopPropagation(); onAccept(); }}
                                style={{
                                    flex: 1,
                                    padding: '8px 12px',
                                    fontSize: '12px',
                                    fontWeight: 500,
                                    backgroundColor: 'var(--accent-green, #22c55e)',
                                    color: 'white',
                                    border: 'none',
                                    borderRadius: '4px',
                                    cursor: 'pointer',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    gap: '4px'
                                }}
                            >
                                ✓ Accept
                            </button>
                            <button
                                onClick={(e) => { e.stopPropagation(); onDismiss(); }}
                                style={{
                                    flex: 1,
                                    padding: '8px 12px',
                                    fontSize: '12px',
                                    fontWeight: 500,
                                    backgroundColor: 'transparent',
                                    color: 'var(--accent-red, #ef4444)',
                                    border: '1px solid var(--accent-red, #ef4444)',
                                    borderRadius: '4px',
                                    cursor: 'pointer',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    gap: '4px'
                                }}
                            >
                                ✗ Dismiss
                            </button>
                        </div>
                    )}

                    <button
                        onClick={(e) => { e.stopPropagation(); onViewDetails(); }}
                        style={{
                            width: '100%',
                            marginTop: '8px',
                            padding: '6px 12px',
                            fontSize: '11px',
                            backgroundColor: 'transparent',
                            color: 'var(--text-secondary, #94a3b8)',
                            border: '1px solid var(--border-color, #334155)',
                            borderRadius: '4px',
                            cursor: 'pointer'
                        }}
                    >
                        View Full Details
                    </button>
                </div>
            )}
        </div>
    );
};

export default DiscoveryQueue;
