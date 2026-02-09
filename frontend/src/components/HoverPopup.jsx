/**
 * HoverPopup Component
 * 
 * Contextual popup that appears on hover over paper nodes and edges.
 * Provides quick info and actions without navigating away.
 */
import React, { useState, useEffect, useRef } from 'react';

const HoverPopup = ({
    children,
    content,
    position = 'right',  // 'top', 'right', 'bottom', 'left'
    delay = 300,         // ms before showing
    maxWidth = 320,
    disabled = false,
}) => {
    const [isVisible, setIsVisible] = useState(false);
    const [coords, setCoords] = useState({ x: 0, y: 0 });
    const triggerRef = useRef(null);
    const popupRef = useRef(null);
    const timeoutRef = useRef(null);

    const showPopup = (e) => {
        if (disabled) return;

        timeoutRef.current = setTimeout(() => {
            if (triggerRef.current) {
                const rect = triggerRef.current.getBoundingClientRect();
                setCoords(calculatePosition(rect, position));
                setIsVisible(true);
            }
        }, delay);
    };

    const hidePopup = () => {
        if (timeoutRef.current) {
            clearTimeout(timeoutRef.current);
        }
        setIsVisible(false);
    };

    const calculatePosition = (rect, pos) => {
        const offset = 12;
        switch (pos) {
            case 'top':
                return { x: rect.left + rect.width / 2, y: rect.top - offset };
            case 'bottom':
                return { x: rect.left + rect.width / 2, y: rect.bottom + offset };
            case 'left':
                return { x: rect.left - offset, y: rect.top + rect.height / 2 };
            case 'right':
            default:
                return { x: rect.right + offset, y: rect.top + rect.height / 2 };
        }
    };

    useEffect(() => {
        return () => {
            if (timeoutRef.current) {
                clearTimeout(timeoutRef.current);
            }
        };
    }, []);

    const getPopupStyle = () => {
        const baseStyle = {
            position: 'fixed',
            zIndex: 1000,
            maxWidth: `${maxWidth}px`,
            backgroundColor: 'var(--popup-bg, #1e293b)',
            border: '1px solid var(--border-color, #334155)',
            borderRadius: '8px',
            padding: '12px 16px',
            boxShadow: '0 10px 40px rgba(0, 0, 0, 0.4)',
            opacity: isVisible ? 1 : 0,
            visibility: isVisible ? 'visible' : 'hidden',
            transition: 'opacity 0.15s ease-out, visibility 0.15s ease-out',
            pointerEvents: isVisible ? 'auto' : 'none',
        };

        switch (position) {
            case 'top':
                return {
                    ...baseStyle,
                    left: coords.x,
                    top: coords.y,
                    transform: 'translate(-50%, -100%)',
                };
            case 'bottom':
                return {
                    ...baseStyle,
                    left: coords.x,
                    top: coords.y,
                    transform: 'translate(-50%, 0)',
                };
            case 'left':
                return {
                    ...baseStyle,
                    left: coords.x,
                    top: coords.y,
                    transform: 'translate(-100%, -50%)',
                };
            case 'right':
            default:
                return {
                    ...baseStyle,
                    left: coords.x,
                    top: coords.y,
                    transform: 'translate(0, -50%)',
                };
        }
    };

    return (
        <>
            <div
                ref={triggerRef}
                onMouseEnter={showPopup}
                onMouseLeave={hidePopup}
                style={{ display: 'inline-block' }}
            >
                {children}
            </div>

            <div
                ref={popupRef}
                style={getPopupStyle()}
                onMouseEnter={() => setIsVisible(true)}
                onMouseLeave={hidePopup}
                className="hover-popup"
            >
                {content}
            </div>
        </>
    );
};

/**
 * PaperPopupContent - Content for paper node hover
 */
export const PaperPopupContent = ({ paper, onViewDetails, onAddToQueue }) => {
    return (
        <div className="paper-popup-content">
            <h4 style={{
                margin: '0 0 8px 0',
                fontSize: '14px',
                fontWeight: 600,
                color: 'var(--text-primary, #f1f5f9)',
                lineHeight: 1.4
            }}>
                {paper.title}
            </h4>

            <div style={{
                fontSize: '12px',
                color: 'var(--text-secondary, #94a3b8)',
                marginBottom: '8px'
            }}>
                {paper.year} • {paper.authors?.slice(0, 2).join(', ')}
                {paper.authors?.length > 2 && ' et al.'}
            </div>

            {paper.abstract && (
                <p style={{
                    fontSize: '12px',
                    color: 'var(--text-secondary, #94a3b8)',
                    margin: '0 0 12px 0',
                    lineHeight: 1.5,
                    display: '-webkit-box',
                    WebkitLineClamp: 3,
                    WebkitBoxOrient: 'vertical',
                    overflow: 'hidden'
                }}>
                    {paper.abstract}
                </p>
            )}

            {paper.dna && (
                <div style={{
                    fontSize: '11px',
                    backgroundColor: 'var(--tag-bg, #0f172a)',
                    padding: '8px',
                    borderRadius: '4px',
                    marginBottom: '12px'
                }}>
                    <div style={{ marginBottom: '4px' }}>
                        <strong style={{ color: 'var(--accent-red, #ef4444)' }}>Problem:</strong>{' '}
                        <span style={{ color: 'var(--text-secondary, #94a3b8)' }}>{paper.dna.villain}</span>
                    </div>
                    <div>
                        <strong style={{ color: 'var(--accent-green, #22c55e)' }}>Solution:</strong>{' '}
                        <span style={{ color: 'var(--text-secondary, #94a3b8)' }}>{paper.dna.hero}</span>
                    </div>
                </div>
            )}

            <div style={{ display: 'flex', gap: '8px' }}>
                <button
                    onClick={onViewDetails}
                    style={{
                        flex: 1,
                        padding: '6px 12px',
                        fontSize: '12px',
                        backgroundColor: 'var(--accent-blue, #3b82f6)',
                        color: 'white',
                        border: 'none',
                        borderRadius: '4px',
                        cursor: 'pointer'
                    }}
                >
                    View Details
                </button>
                {paper.node_type === 'ghost' && (
                    <button
                        onClick={onAddToQueue}
                        style={{
                            padding: '6px 12px',
                            fontSize: '12px',
                            backgroundColor: 'transparent',
                            color: 'var(--accent-green, #22c55e)',
                            border: '1px solid var(--accent-green, #22c55e)',
                            borderRadius: '4px',
                            cursor: 'pointer'
                        }}
                    >
                        Verify
                    </button>
                )}
            </div>
        </div>
    );
};

/**
 * ConnectionPopupContent - Content for edge hover
 */
export const ConnectionPopupContent = ({ edge, sourcePaper, targetPaper }) => {
    const edgeColors = {
        extends: '#3b82f6',
        refutes: '#ef4444',
        optimizes: '#10b981',
        inspiration: '#8b5cf6',
        concurrent: '#f59e0b',
        unknown: '#64748b',
    };

    return (
        <div className="connection-popup-content">
            <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                marginBottom: '12px'
            }}>
                <span style={{
                    padding: '2px 8px',
                    fontSize: '11px',
                    fontWeight: 600,
                    textTransform: 'uppercase',
                    backgroundColor: edgeColors[edge.edge_type] || edgeColors.unknown,
                    color: 'white',
                    borderRadius: '4px'
                }}>
                    {edge.edge_type}
                </span>
            </div>

            <div style={{
                fontSize: '12px',
                color: 'var(--text-secondary, #94a3b8)',
                marginBottom: '8px'
            }}>
                <div style={{ marginBottom: '4px' }}>
                    <strong style={{ color: 'var(--text-primary, #f1f5f9)' }}>From:</strong>{' '}
                    {sourcePaper?.title || edge.source_id}
                </div>
                <div>
                    <strong style={{ color: 'var(--text-primary, #f1f5f9)' }}>To:</strong>{' '}
                    {targetPaper?.title || edge.target_id}
                </div>
            </div>

            <p style={{
                fontSize: '13px',
                color: 'var(--text-primary, #f1f5f9)',
                margin: '12px 0 0 0',
                lineHeight: 1.5,
                fontStyle: 'italic',
                borderLeft: `3px solid ${edgeColors[edge.edge_type] || edgeColors.unknown}`,
                paddingLeft: '12px'
            }}>
                "{edge.label}"
            </p>

            {edge.evidence && (
                <div style={{
                    marginTop: '8px',
                    fontSize: '11px',
                    color: 'var(--text-muted, #64748b)'
                }}>
                    Evidence: {edge.evidence}
                </div>
            )}
        </div>
    );
};

export default HoverPopup;
