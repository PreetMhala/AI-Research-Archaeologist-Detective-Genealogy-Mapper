/**
 * Custom Paper Node component for React Flow
 */
import React from 'react';
import { Handle, Position } from '@xyflow/react';
import { Check, X } from 'lucide-react';

const nodeTypeColors = {
    global: {
        border: '#3b82f6',
        bg: 'linear-gradient(180deg, rgba(59, 130, 246, 0.15) 0%, rgba(31, 31, 46, 1) 100%)',
        badge: 'Global'
    },
    user: {
        border: '#10b981',
        bg: 'linear-gradient(180deg, rgba(16, 185, 129, 0.15) 0%, rgba(31, 31, 46, 1) 100%)',
        badge: 'Your Paper'
    },
    ghost: {
        border: '#8b5cf6',
        bg: 'linear-gradient(180deg, rgba(139, 92, 246, 0.15) 0%, rgba(31, 31, 46, 1) 100%)',
        badge: 'Discovered'
    }
};

// Domain-based colors for multi-domain support
const domainColors = {
    LLM: { color: '#f59e0b', bg: 'rgba(245, 158, 11, 0.15)', label: 'LLM' },           // Amber
    CV: { color: '#10b981', bg: 'rgba(16, 185, 129, 0.15)', label: 'Computer Vision' }, // Emerald  
    VLM: { color: '#8b5cf6', bg: 'rgba(139, 92, 246, 0.15)', label: 'Vision-Language' }, // Violet
    Audio: { color: '#ec4899', bg: 'rgba(236, 72, 153, 0.15)', label: 'Audio/Speech' },  // Pink
    Multimodal: { color: '#06b6d4', bg: 'rgba(6, 182, 212, 0.15)', label: 'Multimodal' } // Cyan
};

const clusterColors = {
    Architecture: '#3b82f6',
    Optimization: '#10b981',
    Training: '#f59e0b',
    Alignment: '#ef4444',
    Classification: '#06b6d4',
    Detection: '#84cc16',
    Segmentation: '#f97316',
    Generation: '#a855f7',
    Pretraining: '#0ea5e9',
    Recognition: '#14b8a6',
    Synthesis: '#d946ef',
    'Few-Shot': '#eab308',
    'Instruction-Following': '#22c55e',
    General: '#64748b'
};

export default function PaperNode({ data, selected }) {
    const nodeType = data.node_type || 'global';
    const colors = nodeTypeColors[nodeType] || nodeTypeColors.global;
    const clusterColor = clusterColors[data.problem_cluster] || clusterColors.General;

    // Get domain-based styling
    const domain = data.domain || 'LLM';
    const domainStyle = domainColors[domain] || domainColors.LLM;

    return (
        <div
            style={{
                background: nodeType === 'global'
                    ? `linear-gradient(180deg, ${domainStyle.bg} 0%, rgba(31, 31, 46, 1) 100%)`
                    : colors.bg,
                border: `2px solid ${selected ? '#fff' : (nodeType === 'global' ? domainStyle.color : colors.border)}`,
                borderStyle: nodeType === 'ghost' ? 'dashed' : 'solid',
                borderRadius: '12px',
                padding: '16px',
                minWidth: '200px',
                maxWidth: '280px',
                boxShadow: selected
                    ? `0 0 24px ${domainStyle.color}40`
                    : '0 4px 20px rgba(0, 0, 0, 0.3)',
                transition: 'all 0.3s ease',
                opacity: nodeType === 'ghost' ? 0.85 : 1,
            }}
        >
            {/* Target handle (incoming edges) */}
            <Handle
                type="target"
                position={Position.Top}
                style={{
                    background: nodeType === 'global' ? domainStyle.color : colors.border,
                    width: 10,
                    height: 10,
                    border: '2px solid #0a0a0f',
                }}
            />

            {/* Paper Title */}
            <div style={{
                fontSize: '13px',
                fontWeight: 600,
                marginBottom: '10px',
                lineHeight: 1.4,
                color: '#f8fafc',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                display: '-webkit-box',
                WebkitLineClamp: 2,
                WebkitBoxOrient: 'vertical',
            }}>
                {data.title}
            </div>

            {/* Badges row */}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginBottom: '8px' }}>
                {/* Year Badge */}
                <div style={{
                    display: 'inline-block',
                    fontSize: '11px',
                    fontWeight: 600,
                    padding: '3px 10px',
                    background: 'rgba(6, 182, 212, 0.2)',
                    color: '#06b6d4',
                    borderRadius: '6px',
                }}>
                    {data.year}
                </div>

                {/* Domain Badge - only for global papers */}
                {nodeType === 'global' && (
                    <div style={{
                        display: 'inline-block',
                        fontSize: '10px',
                        fontWeight: 600,
                        padding: '3px 8px',
                        background: `${domainStyle.color}20`,
                        color: domainStyle.color,
                        borderRadius: '6px',
                        textTransform: 'uppercase',
                        letterSpacing: '0.5px',
                    }}>
                        {domain}
                    </div>
                )}

                {/* Node Type Badge - for user/ghost papers */}
                {nodeType !== 'global' && (
                    <div style={{
                        display: 'inline-block',
                        fontSize: '10px',
                        fontWeight: 600,
                        padding: '3px 8px',
                        background: `${colors.border}20`,
                        color: colors.border,
                        borderRadius: '6px',
                        textTransform: 'uppercase',
                        letterSpacing: '0.5px',
                    }}>
                        {colors.badge}
                    </div>
                )}
            </div>

            {/* Problem Cluster */}
            <div style={{
                fontSize: '11px',
                color: clusterColor,
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
            }}>
                <span style={{
                    width: 6,
                    height: 6,
                    borderRadius: '50%',
                    background: clusterColor,
                }}></span>
                {data.problem_cluster || 'General'}
            </div>

            {/* Accept/Dismiss buttons for ghost nodes */}
            {nodeType === 'ghost' && !data.dismissed && (
                <div style={{
                    display: 'flex',
                    gap: '8px',
                    marginTop: '12px',
                    justifyContent: 'center',
                }}>
                    <button
                        onClick={(e) => {
                            e.stopPropagation();
                            // Dispatch custom event for accept
                            window.dispatchEvent(new CustomEvent('paper-accept', {
                                detail: { paper_id: data.id, paper: data }
                            }));
                        }}
                        title="Accept paper"
                        style={{
                            flex: 1,
                            padding: '8px 12px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '4px',
                            backgroundColor: '#22c55e',
                            color: 'white',
                            border: 'none',
                            borderRadius: '8px',
                            cursor: 'pointer',
                            fontSize: '11px',
                            fontWeight: 600,
                            transition: 'transform 0.1s, opacity 0.1s',
                        }}
                    >
                        <Check size={14} />
                        Accept
                    </button>
                    <button
                        onClick={(e) => {
                            e.stopPropagation();
                            // Dispatch custom event for dismiss
                            window.dispatchEvent(new CustomEvent('paper-dismiss', {
                                detail: { paper_id: data.id, paper: data }
                            }));
                        }}
                        title="Dismiss paper"
                        style={{
                            flex: 1,
                            padding: '8px 12px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: '4px',
                            backgroundColor: 'transparent',
                            color: '#ef4444',
                            border: '1px solid #ef4444',
                            borderRadius: '8px',
                            cursor: 'pointer',
                            fontSize: '11px',
                            fontWeight: 600,
                            transition: 'transform 0.1s, opacity 0.1s',
                        }}
                    >
                        <X size={14} />
                        Dismiss
                    </button>
                </div>
            )}

            {/* Source handle (outgoing edges) */}
            <Handle
                type="source"
                position={Position.Bottom}
                style={{
                    background: colors.border,
                    width: 10,
                    height: 10,
                    border: '2px solid #0a0a0f',
                }}
            />
        </div>
    );
}
