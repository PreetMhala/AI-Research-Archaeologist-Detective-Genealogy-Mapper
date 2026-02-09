/**
 * DomainColumns Component
 * 
 * Renders visual column headers for the 4 research domains.
 * These appear at the top of the canvas to indicate domain sections.
 * Uses React Flow's Panel for viewport-aware positioning.
 */
import React from 'react';
import { Panel } from '@xyflow/react';

// Domain column configuration (MUST match useAutoLayout.js positions exactly!)
const DOMAIN_COLUMNS = [
    { key: 'LLM', x: 300, color: '#f59e0b', label: 'LLM', icon: '🧠' },
    { key: 'CV', x: 480, color: '#10b981', label: 'CV', icon: '👁️' },
    { key: 'VLM', x: 660, color: '#8b5cf6', label: 'VLM', icon: '🔗' },
    { key: 'Audio', x: 840, color: '#ec4899', label: 'Audio', icon: '🎵' },
];

export default function DomainColumns() {
    return (
        <Panel position="top-center" style={{ margin: 0, padding: 0 }}>
            <div
                style={{
                    display: 'flex',
                    gap: '60px',
                    padding: '8px 20px',
                    background: 'rgba(15, 23, 42, 0.85)',
                    backdropFilter: 'blur(8px)',
                    borderRadius: '0 0 12px 12px',
                    border: '1px solid rgba(255,255,255,0.1)',
                    borderTop: 'none',
                }}
            >
                {DOMAIN_COLUMNS.map((config) => (
                    <div
                        key={config.key}
                        style={{
                            textAlign: 'center',
                            color: config.color,
                            fontSize: '13px',
                            fontWeight: 600,
                            letterSpacing: '0.5px',
                            minWidth: '80px',
                        }}
                    >
                        <span style={{ marginRight: 4, fontSize: '14px' }}>{config.icon}</span>
                        {config.label}
                        <div
                            style={{
                                marginTop: 4,
                                height: 2,
                                borderRadius: 1,
                                background: config.color,
                                opacity: 0.7,
                            }}
                        />
                    </div>
                ))}
            </div>
        </Panel>
    );
}
