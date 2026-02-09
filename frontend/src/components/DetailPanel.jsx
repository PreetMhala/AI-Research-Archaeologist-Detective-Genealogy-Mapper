/**
 * Detail Panel - Shows information about selected paper or edge
 */
import React from 'react';
import { FileText, Link, Sparkles, GitBranch } from 'lucide-react';

export default function DetailPanel({ selectedNode, selectedEdge, edges }) {
    if (!selectedNode && !selectedEdge) {
        return (
            <div className="detail-panel">
                <div className="panel-header">
                    <div className="panel-title">Lab Bench</div>
                    <div className="panel-subtitle">Select a paper or connection to analyze</div>
                </div>
                <div className="panel-content" style={{
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: 'var(--text-muted)',
                    textAlign: 'center',
                    padding: '40px'
                }}>
                    <FileText size={48} style={{ marginBottom: 16, opacity: 0.5 }} />
                    <p>Click on a paper node to see its DNA fingerprint</p>
                    <p style={{ marginTop: 8, fontSize: 12 }}>Or click on a connection line to see the relationship</p>
                </div>
            </div>
        );
    }

    // Show edge details
    if (selectedEdge) {
        return (
            <div className="detail-panel">
                <div className="panel-header">
                    <div className="panel-title">Connection Analysis</div>
                    <div className="panel-subtitle">Relationship between papers</div>
                </div>
                <div className="panel-content">
                    <div className="panel-section">
                        <div className="panel-section-title">Relationship Type</div>
                        <div style={{
                            display: 'inline-block',
                            padding: '6px 12px',
                            background: getEdgeColor(selectedEdge.data?.edge_type) + '20',
                            color: getEdgeColor(selectedEdge.data?.edge_type),
                            borderRadius: '6px',
                            fontWeight: 600,
                            textTransform: 'uppercase',
                            fontSize: '12px',
                        }}>
                            {selectedEdge.data?.edge_type || 'Unknown'}
                        </div>
                    </div>

                    <div className="panel-section">
                        <div className="panel-section-title">Description</div>
                        <div className="dna-value">
                            {selectedEdge.data?.label || 'No description available'}
                        </div>
                    </div>

                    {selectedEdge.data?.evidence && (
                        <div className="panel-section">
                            <div className="panel-section-title">Evidence</div>
                            <div className="dna-value">
                                {selectedEdge.data.evidence}
                            </div>
                        </div>
                    )}

                    <div className="panel-section">
                        <div className="panel-section-title">Confidence</div>
                        <div style={{
                            height: 8,
                            background: 'rgba(255,255,255,0.1)',
                            borderRadius: 4,
                            overflow: 'hidden',
                        }}>
                            <div style={{
                                height: '100%',
                                width: `${(selectedEdge.data?.weight || 0.5) * 100}%`,
                                background: 'var(--gradient-primary)',
                                borderRadius: 4,
                            }}></div>
                        </div>
                        <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 4 }}>
                            {((selectedEdge.data?.weight || 0.5) * 100).toFixed(0)}% confident
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    // Show node details
    const paper = selectedNode.data;
    const relatedEdges = edges.filter(
        e => e.source === selectedNode.id || e.target === selectedNode.id
    );

    // Check if this is a discovered (ghost) paper
    const isDiscovered = paper.node_type === 'ghost';

    // Domain color mapping
    const getDomainColor = (domain) => {
        const colors = {
            'LLM': '#3b82f6',      // Blue
            'CV': '#10b981',       // Green
            'VLM': '#f59e0b',      // Amber
            'Audio': '#8b5cf6',    // Purple
            'Multimodal': '#ec4899', // Pink
        };
        return colors[domain] || '#64748b';
    };

    return (
        <div className="detail-panel">
            {/* Enhanced Header with Domain Badge */}
            <div className="panel-header">
                <div style={{ display: 'flex', alignItems: 'flex-start', gap: '10px', marginBottom: '8px' }}>
                    <div className="panel-title" style={{ flex: 1 }}>{paper.title}</div>
                </div>

                {/* Meta info row: year, domain, status */}
                <div style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    alignItems: 'center',
                    gap: '8px',
                    marginTop: '6px'
                }}>
                    {/* Year */}
                    <span style={{
                        fontSize: 12,
                        color: 'var(--text-muted, #94a3b8)'
                    }}>
                        📅 {paper.year}
                    </span>

                    {/* Domain badge - check paper.domain first, then paper.dna.domain */}
                    {(paper.domain || paper.dna?.domain) && (
                        <span style={{
                            fontSize: 11,
                            padding: '3px 10px',
                            backgroundColor: getDomainColor(paper.domain || paper.dna?.domain) + '30',
                            color: getDomainColor(paper.domain || paper.dna?.domain),
                            borderRadius: 12,
                            fontWeight: 600,
                        }}>
                            {paper.domain || paper.dna?.domain}
                        </span>
                    )}

                    {/* Sub-domain - check paper.sub_domain first, then paper.dna.sub_domain */}
                    {(paper.sub_domain || paper.dna?.sub_domain) && (
                        <span style={{
                            fontSize: 11,
                            padding: '3px 10px',
                            backgroundColor: 'rgba(255,255,255,0.08)',
                            color: 'var(--text-secondary, #cbd5e1)',
                            borderRadius: 12,
                        }}>
                            {paper.sub_domain || paper.dna?.sub_domain}
                        </span>
                    )}

                    {/* Problem cluster */}
                    {paper.problem_cluster && (
                        <span style={{
                            fontSize: 11,
                            color: 'var(--text-muted, #94a3b8)',
                        }}>
                            🎯 {paper.problem_cluster}
                        </span>
                    )}

                    {/* Discovered badge */}
                    {isDiscovered && (
                        <span style={{
                            fontSize: 10,
                            padding: '2px 8px',
                            background: 'rgba(139, 92, 246, 0.3)',
                            color: '#c4b5fd',
                            borderRadius: 10,
                        }}>
                            🔮 Discovered
                        </span>
                    )}
                </div>

                {/* Authors */}
                {paper.authors && paper.authors.length > 0 && (
                    <div style={{
                        marginTop: '10px',
                        fontSize: 12,
                        color: 'var(--text-muted, #94a3b8)',
                        lineHeight: 1.5
                    }}>
                        👥 {Array.isArray(paper.authors)
                            ? paper.authors.slice(0, 5).join(', ') + (paper.authors.length > 5 ? ` +${paper.authors.length - 5} more` : '')
                            : paper.authors}
                    </div>
                )}
            </div>

            <div className="panel-content">
                {/* Discovery Info for Ghost Papers */}
                {isDiscovered && (
                    <div className="panel-section" style={{
                        background: 'rgba(139, 92, 246, 0.1)',
                        borderRadius: 8,
                        padding: 12,
                        border: '1px solid rgba(139, 92, 246, 0.3)'
                    }}>
                        <div className="panel-section-title" style={{ color: '#a78bfa' }}>
                            <Sparkles size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                            Discovery Information
                        </div>

                        {paper.discovery_source && (
                            <div className="dna-item">
                                <div className="dna-label">📡 Discovery Source</div>
                                <div className="dna-value" style={{ textTransform: 'capitalize' }}>
                                    {paper.discovery_source === 'semantic_scholar' && '🎓 Semantic Scholar Database'}
                                    {paper.discovery_source === 'web_search' && '🌐 Web Search (Serper)'}
                                    {paper.discovery_source === 'pdf_citation' && '📄 PDF Citation Extraction'}
                                    {!['semantic_scholar', 'web_search', 'pdf_citation'].includes(paper.discovery_source) && paper.discovery_source}
                                </div>
                            </div>
                        )}

                        {paper.contribution_summary && (
                            <div className="dna-item">
                                <div className="dna-label">💡 Contribution to Your Paper</div>
                                <div className="dna-value" style={{
                                    fontStyle: 'italic',
                                    color: '#e2e8f0',
                                    background: 'rgba(255,255,255,0.05)',
                                    padding: '8px 12px',
                                    borderRadius: 6,
                                    borderLeft: '3px solid #8b5cf6'
                                }}>
                                    {paper.contribution_summary}
                                </div>
                            </div>
                        )}

                        {paper.url && (
                            <div className="dna-item">
                                <div className="dna-label">🔗 Paper Link</div>
                                <a
                                    href={paper.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: 6,
                                        color: '#60a5fa',
                                        textDecoration: 'none',
                                        fontSize: 13,
                                        padding: '6px 12px',
                                        background: 'rgba(96, 165, 250, 0.1)',
                                        borderRadius: 6,
                                        transition: 'all 0.2s ease',
                                    }}
                                    onMouseOver={(e) => e.target.style.background = 'rgba(96, 165, 250, 0.2)'}
                                    onMouseOut={(e) => e.target.style.background = 'rgba(96, 165, 250, 0.1)'}
                                >
                                    <Link size={14} />
                                    View Full Paper
                                </a>
                            </div>
                        )}
                    </div>
                )}

                {/* Paper Summary - Always shown */}
                <div className="panel-section" style={{
                    background: 'rgba(59, 130, 246, 0.06)',
                    borderRadius: 8,
                    padding: 12,
                    border: '1px solid rgba(59, 130, 246, 0.15)'
                }}>
                    <div className="panel-section-title" style={{ color: '#60a5fa' }}>
                        <FileText size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                        About This Paper
                    </div>

                    {/* Abstract */}
                    {paper.abstract && (
                        <div className="dna-item">
                            <div className="dna-label">📝 Abstract</div>
                            <div className="dna-value" style={{
                                fontSize: 13,
                                lineHeight: 1.6,
                                color: 'var(--text-secondary, #cbd5e1)'
                            }}>
                                {paper.abstract}
                            </div>
                        </div>
                    )}

                    {/* If no DNA, show a placeholder encouraging analysis */}
                    {!paper.dna && !paper.abstract && (
                        <div style={{
                            textAlign: 'center',
                            padding: '20px',
                            color: 'var(--text-muted, #64748b)'
                        }}>
                            <FileText size={24} style={{ marginBottom: 8, opacity: 0.5 }} />
                            <div style={{ fontSize: 13 }}>
                                No detailed information available yet.
                            </div>
                            <div style={{ fontSize: 11, marginTop: 4 }}>
                                Upload the full paper PDF to extract DNA fingerprint.
                            </div>
                        </div>
                    )}
                </div>

                {/* Paper Links - Show for ALL papers */}
                {(paper.url || paper.arxiv_id || paper.semantic_scholar_id) && (
                    <div className="panel-section" style={{
                        background: 'rgba(34, 197, 94, 0.06)',
                        borderRadius: 8,
                        padding: 12,
                        border: '1px solid rgba(34, 197, 94, 0.15)'
                    }}>
                        <div className="panel-section-title" style={{ color: '#22c55e' }}>
                            <Link size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                            Paper Links
                        </div>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                            {paper.url && (
                                <a
                                    href={paper.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: 8,
                                        padding: '8px 12px',
                                        background: 'rgba(34, 197, 94, 0.1)',
                                        borderRadius: 6,
                                        color: '#4ade80',
                                        textDecoration: 'none',
                                        fontSize: 13,
                                        transition: 'background 0.15s'
                                    }}
                                    onMouseOver={(e) => e.target.style.background = 'rgba(34, 197, 94, 0.2)'}
                                    onMouseOut={(e) => e.target.style.background = 'rgba(34, 197, 94, 0.1)'}
                                >
                                    🔗 {paper.url.includes('arxiv') ? 'arXiv Paper' : paper.url.includes('openreview') ? 'OpenReview' : 'View Paper'}
                                    <span style={{ fontSize: 11, opacity: 0.7 }}>↗</span>
                                </a>
                            )}

                            {paper.arxiv_id && !paper.url?.includes('arxiv') && (
                                <a
                                    href={`https://arxiv.org/abs/${paper.arxiv_id}`}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: 8,
                                        padding: '8px 12px',
                                        background: 'rgba(239, 68, 68, 0.1)',
                                        borderRadius: 6,
                                        color: '#f87171',
                                        textDecoration: 'none',
                                        fontSize: 13,
                                        transition: 'background 0.15s'
                                    }}
                                    onMouseOver={(e) => e.target.style.background = 'rgba(239, 68, 68, 0.2)'}
                                    onMouseOut={(e) => e.target.style.background = 'rgba(239, 68, 68, 0.1)'}
                                >
                                    📄 arXiv: {paper.arxiv_id}
                                    <span style={{ fontSize: 11, opacity: 0.7 }}>↗</span>
                                </a>
                            )}

                            {paper.semantic_scholar_id && (
                                <a
                                    href={`https://www.semanticscholar.org/paper/${paper.semantic_scholar_id}`}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: 8,
                                        padding: '8px 12px',
                                        background: 'rgba(59, 130, 246, 0.1)',
                                        borderRadius: 6,
                                        color: '#60a5fa',
                                        textDecoration: 'none',
                                        fontSize: 13,
                                        transition: 'background 0.15s'
                                    }}
                                    onMouseOver={(e) => e.target.style.background = 'rgba(59, 130, 246, 0.2)'}
                                    onMouseOut={(e) => e.target.style.background = 'rgba(59, 130, 246, 0.1)'}
                                >
                                    🎓 Semantic Scholar
                                    <span style={{ fontSize: 11, opacity: 0.7 }}>↗</span>
                                </a>
                            )}
                        </div>
                    </div>
                )}

                {/* DNA Fingerprint */}
                {paper.dna && (
                    <div className="panel-section">
                        <div className="panel-section-title">
                            <Sparkles size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                            DNA Fingerprint
                        </div>

                        <div className="dna-item">
                            <div className="dna-label">🎯 The Villain (Problem)</div>
                            <div className="dna-value">{paper.dna.villain}</div>
                        </div>

                        <div className="dna-item">
                            <div className="dna-label">⚔️ The Hero (Solution)</div>
                            <div className="dna-value">{paper.dna.hero}</div>
                        </div>

                        <div className="dna-item">
                            <div className="dna-label">🏆 The Outcome</div>
                            <div className="dna-value">{paper.dna.outcome}</div>
                        </div>

                        {paper.dna.key_concepts && paper.dna.key_concepts.length > 0 && (
                            <div className="dna-item">
                                <div className="dna-label">🔑 Key Concepts</div>
                                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: 4 }}>
                                    {paper.dna.key_concepts.map((concept, i) => (
                                        <span key={i} style={{
                                            fontSize: 11,
                                            padding: '4px 10px',
                                            background: 'rgba(139, 92, 246, 0.2)',
                                            color: '#a78bfa',
                                            borderRadius: 20,
                                        }}>
                                            {concept}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>
                )}

                {/* Research Lineage - Enhanced Connections */}
                {relatedEdges.length > 0 && (
                    <div className="panel-section">
                        <div className="panel-section-title">
                            <GitBranch size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                            Research Lineage ({relatedEdges.length} connections)
                        </div>

                        {/* Group edges by direction */}
                        {(() => {
                            const buildsOn = relatedEdges.filter(e => e.target === selectedNode.id);
                            const influences = relatedEdges.filter(e => e.source === selectedNode.id);

                            return (
                                <>
                                    {/* Papers this builds on (incoming edges) */}
                                    {buildsOn.length > 0 && (
                                        <div style={{ marginBottom: 16 }}>
                                            <div style={{
                                                fontSize: 11,
                                                color: 'var(--text-muted)',
                                                marginBottom: 8,
                                                textTransform: 'uppercase',
                                                letterSpacing: '0.5px'
                                            }}>
                                                📚 Builds Upon ({buildsOn.length})
                                            </div>
                                            {buildsOn.map((edge, i) => (
                                                <div
                                                    key={`in-${i}`}
                                                    style={{
                                                        padding: '10px 12px',
                                                        backgroundColor: 'rgba(59, 130, 246, 0.08)',
                                                        borderRadius: 8,
                                                        marginBottom: 8,
                                                        borderLeft: `3px solid ${getEdgeColor(edge.data?.edge_type)}`
                                                    }}
                                                >
                                                    <div style={{
                                                        display: 'flex',
                                                        alignItems: 'center',
                                                        gap: 8,
                                                        marginBottom: 4
                                                    }}>
                                                        <span style={{
                                                            fontSize: 10,
                                                            padding: '2px 8px',
                                                            backgroundColor: getEdgeColor(edge.data?.edge_type) + '30',
                                                            color: getEdgeColor(edge.data?.edge_type),
                                                            borderRadius: 10,
                                                            fontWeight: 600,
                                                            textTransform: 'uppercase'
                                                        }}>
                                                            {edge.data?.edge_type || 'connected'}
                                                        </span>
                                                        <span style={{
                                                            fontSize: 11,
                                                            color: 'var(--text-muted)'
                                                        }}>
                                                            {((edge.data?.weight || 0.5) * 100).toFixed(0)}% confidence
                                                        </span>
                                                    </div>
                                                    {edge.data?.label && (
                                                        <div style={{
                                                            fontSize: 13,
                                                            color: 'var(--text-primary)',
                                                            marginTop: 6,
                                                            lineHeight: 1.4
                                                        }}>
                                                            💡 {edge.data.label}
                                                        </div>
                                                    )}
                                                    {edge.data?.evidence && (
                                                        <div style={{
                                                            fontSize: 11,
                                                            color: 'var(--text-muted)',
                                                            marginTop: 6,
                                                            fontStyle: 'italic',
                                                            padding: '6px 10px',
                                                            backgroundColor: 'rgba(255,255,255,0.03)',
                                                            borderRadius: 6
                                                        }}>
                                                            📍 {edge.data.evidence}
                                                        </div>
                                                    )}
                                                </div>
                                            ))}
                                        </div>
                                    )}

                                    {/* Papers this influenced (outgoing edges) */}
                                    {influences.length > 0 && (
                                        <div>
                                            <div style={{
                                                fontSize: 11,
                                                color: 'var(--text-muted)',
                                                marginBottom: 8,
                                                textTransform: 'uppercase',
                                                letterSpacing: '0.5px'
                                            }}>
                                                ✨ Influenced ({influences.length})
                                            </div>
                                            {influences.map((edge, i) => (
                                                <div
                                                    key={`out-${i}`}
                                                    style={{
                                                        padding: '10px 12px',
                                                        backgroundColor: 'rgba(16, 185, 129, 0.08)',
                                                        borderRadius: 8,
                                                        marginBottom: 8,
                                                        borderLeft: `3px solid ${getEdgeColor(edge.data?.edge_type)}`
                                                    }}
                                                >
                                                    <div style={{
                                                        display: 'flex',
                                                        alignItems: 'center',
                                                        gap: 8,
                                                        marginBottom: 4
                                                    }}>
                                                        <span style={{
                                                            fontSize: 10,
                                                            padding: '2px 8px',
                                                            backgroundColor: getEdgeColor(edge.data?.edge_type) + '30',
                                                            color: getEdgeColor(edge.data?.edge_type),
                                                            borderRadius: 10,
                                                            fontWeight: 600,
                                                            textTransform: 'uppercase'
                                                        }}>
                                                            {edge.data?.edge_type || 'connected'}
                                                        </span>
                                                        <span style={{
                                                            fontSize: 11,
                                                            color: 'var(--text-muted)'
                                                        }}>
                                                            {((edge.data?.weight || 0.5) * 100).toFixed(0)}% confidence
                                                        </span>
                                                    </div>
                                                    {edge.data?.label && (
                                                        <div style={{
                                                            fontSize: 13,
                                                            color: 'var(--text-primary)',
                                                            marginTop: 6,
                                                            lineHeight: 1.4
                                                        }}>
                                                            💡 {edge.data.label}
                                                        </div>
                                                    )}
                                                    {edge.data?.evidence && (
                                                        <div style={{
                                                            fontSize: 11,
                                                            color: 'var(--text-muted)',
                                                            marginTop: 6,
                                                            fontStyle: 'italic',
                                                            padding: '6px 10px',
                                                            backgroundColor: 'rgba(255,255,255,0.03)',
                                                            borderRadius: 6
                                                        }}>
                                                            📍 {edge.data.evidence}
                                                        </div>
                                                    )}
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </>
                            );
                        })()}
                    </div>
                )}

                {/* Paper link for non-ghost papers */}
                {!isDiscovered && (paper.url || paper.arxiv_id || paper.semantic_scholar_id) && (
                    <div className="panel-section">
                        <div className="panel-section-title">
                            <Link size={12} style={{ marginRight: 6, verticalAlign: 'middle' }} />
                            External Links
                        </div>
                        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                            {paper.url && (
                                <a href={paper.url} target="_blank" rel="noopener noreferrer"
                                    style={{ fontSize: 12, color: '#60a5fa' }}>
                                    📄 Paper
                                </a>
                            )}
                            {paper.semantic_scholar_id && (
                                <a href={`https://www.semanticscholar.org/paper/${paper.semantic_scholar_id}`}
                                    target="_blank" rel="noopener noreferrer"
                                    style={{ fontSize: 12, color: '#60a5fa' }}>
                                    🎓 Semantic Scholar
                                </a>
                            )}
                            {paper.arxiv_id && (
                                <a href={`https://arxiv.org/abs/${paper.arxiv_id}`}
                                    target="_blank" rel="noopener noreferrer"
                                    style={{ fontSize: 12, color: '#60a5fa' }}>
                                    📚 arXiv
                                </a>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

function getEdgeColor(type) {
    const colors = {
        extends: '#3b82f6',
        refutes: '#ef4444',
        optimizes: '#10b981',
        inspiration: '#8b5cf6',
        concurrent: '#f59e0b',
    };
    return colors[type] || '#64748b';
}
