/**
 * SlidingPanel Component
 * 
 * A collapsible side panel with smooth animation.
 * Used for both left (sidebar) and right (detail) panels.
 */
import React, { useState } from 'react';

const SlidingPanel = ({
    children,
    side = 'left',  // 'left' or 'right'
    defaultOpen = true,
    width = 320,
    minWidth = 48,  // Collapsed width
    title = '',
    onToggle = null
}) => {
    const [isOpen, setIsOpen] = useState(defaultOpen);

    const handleToggle = () => {
        const newState = !isOpen;
        setIsOpen(newState);
        if (onToggle) onToggle(newState);
    };

    const panelStyle = {
        width: isOpen ? (typeof width === 'string' ? width : `${width}px`) : `${minWidth}px`,
        minWidth: isOpen ? (typeof width === 'string' ? '320px' : `${Math.min(width, 320)}px`) : `${minWidth}px`,
        maxWidth: isOpen ? '50vw' : `${minWidth}px`, // Never exceed 50% of viewport
        transition: 'width 0.3s ease-in-out',
        display: 'flex',
        flexDirection: 'column',
        backgroundColor: 'var(--panel-bg, #0f172a)',
        borderRight: side === 'left' ? '1px solid var(--border-color, #1e293b)' : 'none',
        borderLeft: side === 'right' ? '1px solid var(--border-color, #1e293b)' : 'none',
        height: '100%',
        overflow: 'hidden',
        position: 'relative',
        flexShrink: 0, // Prevent shrinking below minWidth
    };

    const toggleButtonStyle = {
        position: 'absolute',
        top: '12px',
        [side === 'left' ? 'right' : 'left']: '8px',
        width: '28px',
        height: '28px',
        borderRadius: '6px',
        backgroundColor: 'var(--button-bg, #1e293b)',
        border: '1px solid var(--border-color, #334155)',
        color: 'var(--text-secondary, #94a3b8)',
        cursor: 'pointer',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: '14px',
        transition: 'all 0.2s',
        zIndex: 10,
    };

    const headerStyle = {
        padding: '12px 16px',
        paddingRight: side === 'left' ? '44px' : '16px',
        paddingLeft: side === 'right' ? '44px' : '16px',
        borderBottom: '1px solid var(--border-color, #1e293b)',
        display: isOpen ? 'block' : 'none',
    };

    const contentStyle = {
        flex: 1,
        overflow: 'auto',
        opacity: isOpen ? 1 : 0,
        transition: 'opacity 0.2s ease-in-out',
        padding: isOpen ? '0' : '0',
    };

    const collapsedContentStyle = {
        display: isOpen ? 'none' : 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        paddingTop: '60px',
        gap: '12px',
    };

    const getToggleIcon = () => {
        if (side === 'left') {
            return isOpen ? '◀' : '▶';
        }
        return isOpen ? '▶' : '◀';
    };

    return (
        <div style={panelStyle} className={`sliding-panel sliding-panel-${side}`}>
            <button
                style={toggleButtonStyle}
                onClick={handleToggle}
                className="panel-toggle-btn"
                aria-label={isOpen ? 'Collapse panel' : 'Expand panel'}
            >
                {getToggleIcon()}
            </button>

            {title && (
                <div style={headerStyle} className="panel-header">
                    <h3 style={{ margin: 0, fontSize: '14px', fontWeight: 600, color: 'var(--text-primary, #f1f5f9)' }}>
                        {title}
                    </h3>
                </div>
            )}

            <div style={contentStyle} className="panel-content">
                {children}
            </div>

            <div style={collapsedContentStyle} className="panel-collapsed-content">
                {/* Vertical text when collapsed */}
                <span style={{
                    writingMode: 'vertical-rl',
                    textOrientation: 'mixed',
                    color: 'var(--text-secondary, #64748b)',
                    fontSize: '12px',
                    letterSpacing: '1px'
                }}>
                    {title}
                </span>
            </div>
        </div>
    );
};

export default SlidingPanel;
