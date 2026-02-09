/**
 * Sidebar component with upload zone and paper list
 */
import React, { useState, useCallback } from 'react';
import { Upload, Search, FileText, Clock, Tag, Check, X } from 'lucide-react';

export default function Sidebar({ papers, selectedPaper, onSelectPaper, onUpload, isLoading, onAccept, onDismiss, embedded }) {
    const [isDragging, setIsDragging] = useState(false);
    const [searchQuery, setSearchQuery] = useState('');

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        setIsDragging(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        setIsDragging(false);
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        setIsDragging(false);

        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].name.endsWith('.pdf')) {
            onUpload(files[0]);
        }
    }, [onUpload]);

    const handleFileSelect = useCallback((e) => {
        const files = e.target.files;
        if (files.length > 0) {
            onUpload(files[0]);
        }
    }, [onUpload]);

    // Group papers by type
    const globalPapers = papers.filter(p => p.node_type === 'global');
    const userPapers = papers.filter(p => p.node_type === 'user');
    const ghostPapers = papers.filter(p => p.node_type === 'ghost');

    // Filter by search
    const filterPapers = (list) => {
        if (!searchQuery) return list;
        const q = searchQuery.toLowerCase();
        return list.filter(p =>
            p.title?.toLowerCase().includes(q) ||
            p.problem_cluster?.toLowerCase().includes(q)
        );
    };

    return (
        <div className="sidebar">
            {/* Header */}
            <div className="sidebar-header">
                <div className="logo">
                    <div className="logo-icon">🏛️</div>
                    <div className="logo-text">Archaeologist</div>
                </div>
                <div className="tagline">Research Genealogy Map</div>
            </div>

            {/* Upload Zone */}
            <div
                className={`upload-zone ${isDragging ? 'dragging' : ''}`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => document.getElementById('file-input').click()}
            >
                <input
                    id="file-input"
                    type="file"
                    accept=".pdf"
                    style={{ display: 'none' }}
                    onChange={handleFileSelect}
                />
                <div className="upload-icon">
                    {isLoading ? '⏳' : '📄'}
                </div>
                <div className="upload-title">
                    {isLoading ? 'Analyzing...' : 'Drop PDF Here'}
                </div>
                <div className="upload-subtitle">
                    {isLoading
                        ? 'Extracting DNA & finding lineage'
                        : 'or click to browse'}
                </div>
            </div>

            {/* Search */}
            <div style={{ padding: '0 24px', marginBottom: 12 }}>
                <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                    padding: '10px 14px',
                    background: 'rgba(255,255,255,0.04)',
                    borderRadius: 10,
                    border: '1px solid var(--border-color)',
                }}>
                    <Search size={16} style={{ color: 'var(--text-muted)' }} />
                    <input
                        type="text"
                        placeholder="Search papers..."
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        style={{
                            background: 'transparent',
                            border: 'none',
                            outline: 'none',
                            color: 'var(--text-primary)',
                            fontSize: 14,
                            width: '100%',
                        }}
                    />
                </div>
            </div>

            {/* Papers List */}
            <div className="papers-list">
                {/* User Papers - with dismiss buttons */}
                {filterPapers(userPapers).length > 0 && (
                    <>
                        <div className="papers-section-title">Your Papers</div>
                        {filterPapers(userPapers).map((paper) => (
                            <PaperListItem
                                key={paper.id}
                                paper={paper}
                                selected={selectedPaper?.id === paper.id}
                                onClick={() => onSelectPaper(paper)}
                                isUserPaper={true}
                                onDismiss={onDismiss ? () => onDismiss(paper) : null}
                            />
                        ))}
                    </>
                )}

                {/* Discovered Papers - with tick/cross buttons */}
                {filterPapers(ghostPapers).length > 0 && (
                    <>
                        <div className="papers-section-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                            🔍 Discovered
                            <span style={{
                                backgroundColor: 'var(--accent-purple, #8b5cf6)',
                                color: 'white',
                                fontSize: '10px',
                                padding: '2px 6px',
                                borderRadius: '8px'
                            }}>
                                {filterPapers(ghostPapers).length}
                            </span>
                        </div>
                        {filterPapers(ghostPapers).map((paper) => (
                            <PaperListItem
                                key={paper.id}
                                paper={paper}
                                selected={selectedPaper?.id === paper.id}
                                onClick={() => onSelectPaper(paper)}
                                isGhost={true}
                                onAccept={onAccept ? () => onAccept(paper) : null}
                                onDismiss={onDismiss ? () => onDismiss(paper) : null}
                            />
                        ))}
                    </>
                )}

                {/* Global Papers */}
                {filterPapers(globalPapers).length > 0 && (
                    <>
                        <div className="papers-section-title">Foundational Papers</div>
                        {filterPapers(globalPapers).map((paper) => (
                            <PaperListItem
                                key={paper.id}
                                paper={paper}
                                selected={selectedPaper?.id === paper.id}
                                onClick={() => onSelectPaper(paper)}
                            />
                        ))}
                    </>
                )}

                {papers.length === 0 && (
                    <div style={{
                        textAlign: 'center',
                        padding: 40,
                        color: 'var(--text-muted)',
                    }}>
                        <FileText size={32} style={{ marginBottom: 12, opacity: 0.5 }} />
                        <div>No papers yet</div>
                        <div style={{ fontSize: 12, marginTop: 8 }}>
                            Upload a PDF to get started
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

function PaperListItem({ paper, selected, onClick, isGhost, isUserPaper, onAccept, onDismiss }) {
    const showButtons = isGhost || isUserPaper;

    return (
        <div
            className={`paper-item ${selected ? 'selected' : ''} ${isGhost ? 'ghost' : ''}`}
            style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: showButtons ? '10px 12px' : undefined,
                borderLeft: isGhost ? '3px solid var(--accent-purple, #8b5cf6)' :
                    isUserPaper ? '3px solid var(--accent-green, #10b981)' : undefined,
                backgroundColor: isGhost ? 'rgba(139, 92, 246, 0.1)' :
                    isUserPaper ? 'rgba(16, 185, 129, 0.05)' : undefined
            }}
        >
            {/* Accept button only for ghost papers */}
            {isGhost && onAccept && (
                <button
                    onClick={(e) => { e.stopPropagation(); onAccept(); }}
                    title="Accept paper"
                    style={{
                        width: '28px',
                        height: '28px',
                        padding: 0,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        backgroundColor: 'var(--accent-green, #22c55e)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        transition: 'transform 0.1s, opacity 0.1s',
                        flexShrink: 0
                    }}
                >
                    <Check size={16} />
                </button>
            )}

            {/* Paper content */}
            <div style={{ flex: 1, minWidth: 0 }} onClick={onClick}>
                <div className="paper-item-title">{paper.title}</div>
                <div className="paper-item-meta">
                    <span className="paper-item-year">
                        <Clock size={11} style={{ marginRight: 4, verticalAlign: 'middle' }} />
                        {paper.year}
                    </span>
                    <span className="paper-item-cluster">
                        <Tag size={11} style={{ marginRight: 4, verticalAlign: 'middle' }} />
                        {paper.problem_cluster || 'General'}
                    </span>
                    {isGhost && (
                        <span style={{
                            marginLeft: '6px',
                            fontSize: '10px',
                            padding: '2px 6px',
                            backgroundColor: 'var(--accent-purple, #8b5cf6)',
                            color: 'white',
                            borderRadius: '4px'
                        }}>
                            DISCOVERED
                        </span>
                    )}
                </div>
            </div>

            {/* Dismiss button for ghost and user papers */}
            {onDismiss && (
                <button
                    onClick={(e) => { e.stopPropagation(); onDismiss(); }}
                    title="Remove from graph"
                    style={{
                        width: '28px',
                        height: '28px',
                        padding: 0,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        backgroundColor: 'transparent',
                        color: 'var(--accent-red, #ef4444)',
                        border: '1px solid var(--accent-red, #ef4444)',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        transition: 'transform 0.1s, opacity 0.1s',
                        flexShrink: 0
                    }}
                >
                    <X size={16} />
                </button>
            )}
        </div>
    );
}

