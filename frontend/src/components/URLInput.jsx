/**
 * URLInput Component
 * 
 * Input field for adding papers via URL (arXiv, DOI, etc.)
 * Provides URL detection and processing.
 */
import React, { useState } from 'react';
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

const URLInput = ({ onPaperAdded }) => {
    const [url, setUrl] = useState('');
    const [isProcessing, setIsProcessing] = useState(false);
    const [status, setStatus] = useState(null);  // { type: 'success' | 'error', message: string }

    const detectUrlType = (inputUrl) => {
        if (inputUrl.includes('arxiv.org')) return 'arxiv';
        if (inputUrl.includes('doi.org') || inputUrl.match(/10\.\d{4,}/)) return 'doi';
        if (inputUrl.includes('semanticscholar.org')) return 'semantic_scholar';
        if (inputUrl.includes('openreview.net')) return 'openreview';
        return 'unknown';
    };

    const getUrlBadge = () => {
        if (!url.trim()) return null;
        const type = detectUrlType(url);
        const badges = {
            arxiv: { label: 'arXiv', color: '#b31b1b' },
            doi: { label: 'DOI', color: '#fcb602' },
            semantic_scholar: { label: 'S2', color: '#1857b6' },
            openreview: { label: 'OpenReview', color: '#8c1515' },
            unknown: { label: 'URL', color: '#64748b' }
        };
        return badges[type];
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!url.trim() || isProcessing) return;

        setIsProcessing(true);
        setStatus(null);

        try {
            // Extract paper ID from URL
            const urlType = detectUrlType(url);
            let paperId = url;

            if (urlType === 'arxiv') {
                // Extract arXiv ID (e.g., 2301.00001)
                const match = url.match(/(\d{4}\.\d{4,5})/);
                if (match) paperId = match[1];
            } else if (urlType === 'doi') {
                // Extract DOI
                const match = url.match(/(10\.\d{4,}\/[^\s]+)/);
                if (match) paperId = match[1];
            }

            // Call backend to process URL
            // Note: This endpoint may need to be added
            const response = await axios.post(`${API_BASE}/papers/url`, {
                url: url.trim(),
                url_type: urlType,
                paper_id: paperId
            });

            setStatus({
                type: 'success',
                message: `Added: ${response.data.paper?.title || 'Paper'}`
            });
            setUrl('');

            if (onPaperAdded) {
                onPaperAdded(response.data);
            }
        } catch (error) {
            setStatus({
                type: 'error',
                message: error.response?.data?.detail || 'Failed to process URL'
            });
        } finally {
            setIsProcessing(false);
        }
    };

    const badge = getUrlBadge();

    return (
        <div className="url-input" style={{
            padding: '12px 16px',
            borderBottom: '1px solid var(--border-color, #1e293b)'
        }}>
            <label style={{
                display: 'block',
                fontSize: '12px',
                fontWeight: 500,
                color: 'var(--text-secondary, #94a3b8)',
                marginBottom: '8px'
            }}>
                📎 Add via URL
            </label>

            <form onSubmit={handleSubmit} style={{
                display: 'flex',
                gap: '8px'
            }}>
                <div style={{
                    flex: 1,
                    position: 'relative'
                }}>
                    <input
                        type="text"
                        value={url}
                        onChange={(e) => setUrl(e.target.value)}
                        placeholder="Paste arXiv, DOI, or paper URL..."
                        disabled={isProcessing}
                        style={{
                            width: '100%',
                            padding: '10px 12px',
                            paddingRight: badge ? '56px' : '12px',
                            fontSize: '12px',
                            backgroundColor: 'var(--input-bg, #1e293b)',
                            border: '1px solid var(--border-color, #334155)',
                            borderRadius: '8px',
                            color: 'var(--text-primary, #f1f5f9)',
                            outline: 'none',
                            boxSizing: 'border-box'
                        }}
                    />

                    {badge && (
                        <span style={{
                            position: 'absolute',
                            right: '8px',
                            top: '50%',
                            transform: 'translateY(-50%)',
                            padding: '2px 6px',
                            fontSize: '10px',
                            fontWeight: 600,
                            backgroundColor: badge.color,
                            color: 'white',
                            borderRadius: '3px'
                        }}>
                            {badge.label}
                        </span>
                    )}
                </div>

                <button
                    type="submit"
                    disabled={isProcessing || !url.trim()}
                    style={{
                        padding: '10px 14px',
                        fontSize: '12px',
                        backgroundColor: 'var(--accent-blue, #3b82f6)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '8px',
                        cursor: isProcessing || !url.trim() ? 'not-allowed' : 'pointer',
                        opacity: isProcessing || !url.trim() ? 0.5 : 1,
                        whiteSpace: 'nowrap'
                    }}
                >
                    {isProcessing ? '...' : 'Add'}
                </button>
            </form>

            {/* Status Message */}
            {status && (
                <div style={{
                    marginTop: '8px',
                    padding: '8px 10px',
                    fontSize: '11px',
                    borderRadius: '6px',
                    backgroundColor: status.type === 'success'
                        ? 'rgba(34, 197, 94, 0.1)'
                        : 'rgba(239, 68, 68, 0.1)',
                    color: status.type === 'success'
                        ? 'var(--accent-green, #22c55e)'
                        : 'var(--accent-red, #ef4444)',
                    border: `1px solid ${status.type === 'success' ? '#22c55e' : '#ef4444'}40`
                }}>
                    {status.type === 'success' ? '✓' : '!'} {status.message}
                </div>
            )}

            {/* Supported Sources */}
            <div style={{
                marginTop: '8px',
                display: 'flex',
                gap: '6px',
                flexWrap: 'wrap'
            }}>
                {['arXiv', 'DOI', 'Semantic Scholar'].map(source => (
                    <span key={source} style={{
                        fontSize: '10px',
                        padding: '2px 6px',
                        backgroundColor: 'var(--tag-bg, #1e293b)',
                        color: 'var(--text-muted, #64748b)',
                        borderRadius: '3px'
                    }}>
                        {source}
                    </span>
                ))}
            </div>
        </div>
    );
};

export default URLInput;
