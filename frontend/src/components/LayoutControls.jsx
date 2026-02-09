/**
 * LayoutControls Component
 * 
 * Floating control panel for graph layout operations.
 * Provides buttons for auto-layout, direction toggle, and layout presets.
 */
import React, { useState } from 'react';
import { LayoutGrid, ArrowDownUp, ArrowLeftRight, Sparkles, RotateCcw } from 'lucide-react';

export default function LayoutControls({
    onAutoLayout,
    onDirectionChange,
    onReset,
    isLayouting = false,
    currentDirection = 'TB'
}) {
    const [isExpanded, setIsExpanded] = useState(false);

    return (
        <div className="layout-controls" style={{
            position: 'absolute',
            bottom: '100px',
            left: '20px',
            zIndex: 100,
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
        }}>
            {/* Main auto-layout button */}
            <button
                onClick={onAutoLayout}
                disabled={isLayouting}
                title="Auto-arrange nodes"
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '8px',
                    padding: '12px 16px',
                    backgroundColor: 'var(--accent-purple, #8b5cf6)',
                    color: 'white',
                    border: 'none',
                    borderRadius: '12px',
                    cursor: isLayouting ? 'wait' : 'pointer',
                    fontSize: '13px',
                    fontWeight: 600,
                    boxShadow: '0 4px 20px rgba(139, 92, 246, 0.4)',
                    transition: 'all 0.2s ease',
                    opacity: isLayouting ? 0.7 : 1,
                }}
                onMouseEnter={(e) => {
                    if (!isLayouting) {
                        e.currentTarget.style.transform = 'scale(1.05)';
                        e.currentTarget.style.boxShadow = '0 6px 24px rgba(139, 92, 246, 0.5)';
                    }
                }}
                onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'scale(1)';
                    e.currentTarget.style.boxShadow = '0 4px 20px rgba(139, 92, 246, 0.4)';
                }}
            >
                {isLayouting ? (
                    <>
                        <div className="loading-spinner" style={{ width: 16, height: 16 }} />
                        Organizing...
                    </>
                ) : (
                    <>
                        <Sparkles size={18} />
                        Auto Layout
                    </>
                )}
            </button>

            {/* Expand/collapse additional controls */}
            <button
                onClick={() => setIsExpanded(!isExpanded)}
                title={isExpanded ? 'Hide options' : 'Show options'}
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    width: '40px',
                    height: '40px',
                    backgroundColor: 'var(--bg-secondary, #1f1f2e)',
                    color: 'var(--text-muted, #94a3b8)',
                    border: '1px solid var(--border-color, #334155)',
                    borderRadius: '10px',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                }}
            >
                <LayoutGrid size={18} />
            </button>

            {/* Expanded options */}
            {isExpanded && (
                <div style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '6px',
                    padding: '8px',
                    backgroundColor: 'var(--bg-secondary, #1f1f2e)',
                    border: '1px solid var(--border-color, #334155)',
                    borderRadius: '12px',
                }}>
                    {/* Direction toggle */}
                    <button
                        onClick={() => onDirectionChange(currentDirection === 'TB' ? 'LR' : 'TB')}
                        title={currentDirection === 'TB' ? 'Switch to left-right' : 'Switch to top-bottom'}
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '6px',
                            padding: '8px 12px',
                            backgroundColor: 'transparent',
                            color: 'var(--text-secondary, #cbd5e1)',
                            border: '1px solid var(--border-color, #334155)',
                            borderRadius: '8px',
                            cursor: 'pointer',
                            fontSize: '12px',
                        }}
                    >
                        {currentDirection === 'TB' ? (
                            <>
                                <ArrowDownUp size={14} />
                                Top → Bottom
                            </>
                        ) : (
                            <>
                                <ArrowLeftRight size={14} />
                                Left → Right
                            </>
                        )}
                    </button>

                    {/* Reset positions */}
                    {onReset && (
                        <button
                            onClick={onReset}
                            title="Reset to saved positions"
                            style={{
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                gap: '6px',
                                padding: '8px 12px',
                                backgroundColor: 'transparent',
                                color: 'var(--text-muted, #64748b)',
                                border: '1px solid var(--border-color, #334155)',
                                borderRadius: '8px',
                                cursor: 'pointer',
                                fontSize: '12px',
                            }}
                        >
                            <RotateCcw size={14} />
                            Reset
                        </button>
                    )}
                </div>
            )}
        </div>
    );
}
