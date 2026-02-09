/**
 * The Archaeologist - Main Application
 * A Semantic Genealogy Engine for AI Research
 * 
 * Enhanced with:
 * - Sliding panel layout
 * - Memory checkpointing
 * - Discovery queue with Tick/Cross filter
 * - Integrated RAG chatbot
 * - User authentication via Clerk
 */
import React, { useState, useCallback, useMemo, useEffect } from 'react';
import {
    ReactFlow,
    Controls,
    MiniMap,
    Background,
    useNodesState,
    useEdgesState,
    addEdge,
    MarkerType,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { UserButton, useUser } from '@clerk/clerk-react';

import PaperNode from './components/PaperNode';
import Sidebar from './components/Sidebar';
import DetailPanel from './components/DetailPanel';
import SlidingPanel from './components/SlidingPanel';
import DiscoveryQueue from './components/DiscoveryQueue';
import ChatbotPanel from './components/ChatbotPanel';
import CheckpointControls from './components/CheckpointControls';
import URLInput from './components/URLInput';
import SessionHistory from './components/SessionHistory';
import LayoutControls from './components/LayoutControls';
import DomainColumns from './components/DomainColumns';
import { useAutoLayout } from './hooks/useAutoLayout';

// API base URL
const API_BASE = 'http://localhost:8000';

// Custom node types
const nodeTypes = {
    paper: PaperNode,
};

// Edge type colors
const edgeColors = {
    extends: '#3b82f6',
    refutes: '#ef4444',
    optimizes: '#10b981',
    inspiration: '#8b5cf6',
    concurrent: '#f59e0b',
    unknown: '#64748b',
};

function App() {
    // Get current user from Clerk
    const { user, isLoaded } = useUser();

    // State
    const [nodes, setNodes, onNodesChange] = useNodesState([]);
    const [edges, setEdges, onEdgesChange] = useEdgesState([]);
    const [selectedNode, setSelectedNode] = useState(null);
    const [selectedEdge, setSelectedEdge] = useState(null);
    const [papers, setPapers] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [loadingStatus, setLoadingStatus] = useState('');

    // New state for enhanced features
    const [leftPanelOpen, setLeftPanelOpen] = useState(true);
    const [rightPanelOpen, setRightPanelOpen] = useState(true);
    const [rightPanelTab, setRightPanelTab] = useState('details'); // 'details', 'chatbot', 'history'
    const [discoveryQueue, setDiscoveryQueue] = useState([]);
    const [sessionPapers, setSessionPapers] = useState([]);  // Uncheckpointed papers
    const [currentCheckpointId, setCurrentCheckpointId] = useState(null);
    const [checkpointState, setCheckpointState] = useState({
        allNodeIds: [],      // ALL node IDs currently on graph (for complete checkpoint)
        nodesAdded: [],      // Newly added in this session
        nodesRemoved: [],    // Removed in this session  
        annotations: [],
        filterDecisions: [],
        viewport: null
    });

    // Layout state
    const [layoutDirection, setLayoutDirection] = useState('TB'); // TB or LR
    const [isLayouting, setIsLayouting] = useState(false);
    const { getLayoutedNodes, getSmartLayout } = useAutoLayout();

    // Load initial graph data - auto-restore last checkpoint for current user
    useEffect(() => {
        if (isLoaded && user) {
            initializeApp(user.id);
        } else if (isLoaded && !user) {
            // User not signed in, should not happen as we're wrapped in SignedIn
            loadGraph('');
        }
    }, [isLoaded, user]);

    // Listen for custom events from PaperNode for accept/dismiss
    // Note: Using empty deps since the callbacks use stable references via useCallback
    useEffect(() => {
        const handleAcceptEvent = (e) => {
            // Dispatch to handleAcceptDiscovery (defined below)
            setDiscoveryQueue((queue) =>
                queue.map((item) =>
                    item.paper_id === e.detail.paper_id
                        ? { ...item, status: 'accepted' }
                        : item
                )
            );
            setNodes((nds) =>
                nds.map((node) =>
                    node.id === e.detail.paper_id
                        ? { ...node, data: { ...node.data, node_type: 'user' } }
                        : node
                )
            );
            setCheckpointState(prev => ({
                ...prev,
                filterDecisions: [...prev.filterDecisions, {
                    paper_id: e.detail.paper_id,
                    decision: 'accept',
                    decided_at: new Date().toISOString()
                }]
            }));
        };
        const handleDismissEvent = (e) => {
            const paperId = e.detail.paper_id;

            // Update discovery queue status
            setDiscoveryQueue((queue) =>
                queue.map((item) =>
                    item.paper_id === paperId
                        ? { ...item, status: 'dismissed' }
                        : item
                )
            );

            // Find the paper data and connected edges before removing
            setNodes((currentNodes) => {
                const dismissedNode = currentNodes.find(n => n.id === paperId);
                if (dismissedNode) {
                    // Get connected edges
                    setEdges((currentEdges) => {
                        const connectedEdges = currentEdges.filter(
                            edge => edge.source === paperId || edge.target === paperId
                        );

                        // Add to session history with connection metadata
                        setSessionPapers((prev) => [
                            ...prev,
                            {
                                paper: dismissedNode.data,
                                added_at: new Date().toISOString(),
                                dismissed: true,
                                connections: connectedEdges.map(edge => ({
                                    source_id: edge.source,
                                    target_id: edge.target,
                                    edge_type: edge.data?.edge_type || 'unknown',
                                    label: edge.label
                                }))
                            }
                        ]);

                        // Remove connected edges from graph
                        return currentEdges.filter(
                            edge => edge.source !== paperId && edge.target !== paperId
                        );
                    });
                }

                // Remove the node from the graph
                return currentNodes.filter(node => node.id !== paperId);
            });

            // Also remove from papers array
            setPapers((currentPapers) =>
                currentPapers.filter(p => p.id !== paperId)
            );

            // Track for checkpointing
            setCheckpointState(prev => ({
                ...prev,
                nodesRemoved: [...(prev.nodesRemoved || []), paperId],
                filterDecisions: [...prev.filterDecisions, {
                    paper_id: paperId,
                    decision: 'dismiss',
                    decided_at: new Date().toISOString()
                }]
            }));
        };

        window.addEventListener('paper-accept', handleAcceptEvent);
        window.addEventListener('paper-dismiss', handleDismissEvent);

        return () => {
            window.removeEventListener('paper-accept', handleAcceptEvent);
            window.removeEventListener('paper-dismiss', handleDismissEvent);
        };
    }, [setNodes]);

    const initializeApp = async (userId) => {
        setIsLoading(true);
        setLoadingStatus('Restoring last session...');

        let checkpointLoaded = false;

        // Only load checkpoint if we have a valid user ID
        if (!userId) {
            console.log('No user ID, loading fresh graph');
            await loadGraph('');
            setIsLoading(false);
            return;
        }

        try {
            // Try to load the latest checkpoint for THIS USER
            const checkpointResponse = await fetch(`${API_BASE}/checkpoints/latest?user_id=${encodeURIComponent(userId)}`);

            if (checkpointResponse.ok) {
                const checkpointData = await checkpointResponse.json();
                setCurrentCheckpointId(checkpointData.checkpoint_id);
                setLoadingStatus('Restoring checkpoint...');

                // Check if checkpoint has papers_data (preferred) or node_ids
                const hasPapersData = checkpointData.papers_data && checkpointData.papers_data.length > 0;
                const hasNodeIds = checkpointData.node_ids && checkpointData.node_ids.length > 0;

                if (hasPapersData) {
                    // Use papers_data directly for restoration (no DB query needed for nodes)
                    console.log('Restoring from papers_data:', checkpointData.papers_data.length, 'papers');

                    // Use stored positions directly - DO NOT apply auto-layout
                    const flowNodes = checkpointData.papers_data.map(paper => ({
                        id: paper.id,
                        type: 'paper',
                        position: { x: paper.x || 0, y: paper.y || 0 },
                        data: paper,
                    }));

                    // Fetch edges from database to restore connections
                    const checkpointNodeIds = new Set(checkpointData.papers_data.map(p => p.id));
                    let flowEdges = [];

                    try {
                        const graphResponse = await fetch(`${API_BASE}/graph/`);
                        if (graphResponse.ok) {
                            const graphData = await graphResponse.json();
                            flowEdges = graphData.edges
                                .filter(edge =>
                                    checkpointNodeIds.has(edge.source_id) &&
                                    checkpointNodeIds.has(edge.target_id)
                                )
                                .map((edge, i) => ({
                                    id: `e-${i}`,
                                    source: edge.source_id,
                                    target: edge.target_id,
                                    type: 'smoothstep',
                                    animated: edge.edge_type === 'extends',
                                    style: {
                                        stroke: edgeColors[edge.edge_type] || edgeColors.unknown,
                                        strokeWidth: 2,
                                        strokeDasharray: edge.edge_type === 'inspiration' ? '5,5' : undefined,
                                    },
                                    markerEnd: {
                                        type: MarkerType.ArrowClosed,
                                        color: edgeColors[edge.edge_type] || edgeColors.unknown,
                                    },
                                    label: edge.label,
                                    labelStyle: { fill: '#94a3b8', fontSize: 11 },
                                    labelBgStyle: { fill: '#1f1f2e', fillOpacity: 0.9 },
                                    data: edge,
                                }));
                        }
                    } catch (err) {
                        console.log('Could not fetch edges from DB:', err);
                    }

                    // Use stored positions directly - DO NOT apply auto-layout
                    // This preserves the exact layout the user had when they saved the checkpoint
                    setNodes(flowNodes);
                    setEdges(flowEdges);
                    setPapers(checkpointData.papers_data);
                    setCheckpointState(prev => ({
                        ...prev,
                        allNodeIds: checkpointData.papers_data.map(p => p.id)
                    }));

                    checkpointLoaded = true;
                    console.log(`Restored checkpoint with ${checkpointData.papers_data.length} papers and ${flowEdges.length} edges`);

                } else if (hasNodeIds) {
                    // Fallback: use node_ids and query the database
                    const checkpointNodeIds = new Set(checkpointData.node_ids);

                    const graphResponse = await fetch(`${API_BASE}/graph/`);
                    if (graphResponse.ok) {
                        const fullData = await graphResponse.json();

                        // Filter nodes to only those in checkpoint
                        const filteredNodes = fullData.nodes.filter(paper =>
                            checkpointNodeIds.has(paper.id)
                        );

                        if (filteredNodes.length > 0) {
                            // Convert to React Flow format
                            const flowNodes = filteredNodes.map(paper => ({
                                id: paper.id,
                                type: 'paper',
                                position: { x: paper.x || 0, y: paper.y || 0 },
                                data: paper,
                            }));

                            const flowEdges = fullData.edges
                                .filter(edge =>
                                    checkpointNodeIds.has(edge.source_id) &&
                                    checkpointNodeIds.has(edge.target_id)
                                )
                                .map((edge, i) => ({
                                    id: `e-${i}`,
                                    source: edge.source_id,
                                    target: edge.target_id,
                                    type: 'smoothstep',
                                    animated: edge.edge_type === 'extends',
                                    style: {
                                        stroke: edgeColors[edge.edge_type] || edgeColors.unknown,
                                        strokeWidth: 2,
                                        strokeDasharray: edge.edge_type === 'inspiration' ? '5,5' : undefined,
                                    },
                                    markerEnd: {
                                        type: MarkerType.ArrowClosed,
                                        color: edgeColors[edge.edge_type] || edgeColors.unknown,
                                    },
                                    label: edge.label,
                                    labelStyle: { fill: '#94a3b8', fontSize: 11 },
                                    labelBgStyle: { fill: '#1f1f2e', fillOpacity: 0.9 },
                                    data: edge,
                                }));

                            // Apply auto-layout
                            const layoutedNodes = getLayoutedNodes(flowNodes, flowEdges, {
                                direction: 'TB',
                                nodeSpacing: 100,
                                rankSpacing: 200,
                            });

                            setNodes(layoutedNodes);
                            setEdges(flowEdges);
                            setPapers(filteredNodes);
                            setCheckpointState(prev => ({
                                ...prev,
                                allNodeIds: Array.from(checkpointNodeIds)
                            }));

                            checkpointLoaded = true;
                            console.log(`Restored checkpoint with ${filteredNodes.length} nodes from DB`);
                        }
                    }
                }
            }
        } catch (error) {
            console.log('No previous checkpoint found, loading fresh:', error);
        }

        // If no checkpoint was loaded, load the full graph
        if (!checkpointLoaded) {
            await loadGraph(userId);
        }

        // Also load any session papers (uncheckpointed)
        await loadSessionPapers();

        setIsLoading(false);
    };

    const loadSessionPapers = async () => {
        try {
            const response = await fetch(`${API_BASE}/graph/session-papers`);
            if (response.ok) {
                const data = await response.json();
                setSessionPapers(data);
            }
        } catch (error) {
            console.log('No session papers:', error);
        }
    };

    const loadGraph = async (userId = '') => {
        try {
            const userParam = userId ? `?user_id=${encodeURIComponent(userId)}` : '';
            const response = await fetch(`${API_BASE}/graph/${userParam}`);
            if (response.ok) {
                const data = await response.json();

                // Convert to React Flow nodes (initially with stored positions or 0,0)
                const flowNodes = data.nodes.map((paper) => ({
                    id: paper.id,
                    type: 'paper',
                    position: { x: paper.x || 0, y: paper.y || 0 },
                    data: paper,
                }));

                // Convert to React Flow edges
                const flowEdges = data.edges.map((edge, i) => ({
                    id: `e-${i}`,
                    source: edge.source_id,
                    target: edge.target_id,
                    type: 'smoothstep',
                    animated: edge.edge_type === 'extends',
                    style: {
                        stroke: edgeColors[edge.edge_type] || edgeColors.unknown,
                        strokeWidth: 2,
                        strokeDasharray: edge.edge_type === 'inspiration' ? '5,5' : undefined,
                    },
                    markerEnd: {
                        type: MarkerType.ArrowClosed,
                        color: edgeColors[edge.edge_type] || edgeColors.unknown,
                    },
                    label: edge.label,
                    labelStyle: { fill: '#94a3b8', fontSize: 11 },
                    labelBgStyle: { fill: '#1f1f2e', fillOpacity: 0.9 },
                    data: edge,
                }));

                // Apply auto-layout to prevent overlapping
                const layoutedNodes = getLayoutedNodes(flowNodes, flowEdges, {
                    direction: 'TB',
                    nodeSpacing: 100,
                    rankSpacing: 200,
                });

                setNodes(layoutedNodes);
                setEdges(flowEdges);
                setPapers(data.nodes);

                // Track all node IDs for checkpoint saving
                setCheckpointState(prev => ({
                    ...prev,
                    allNodeIds: data.nodes.map(n => n.id)
                }));
            }
        } catch (error) {
            console.error('Failed to load graph:', error);
        }
    };

    // Handle PDF upload and analysis
    const handleUpload = useCallback(async (file) => {
        setIsLoading(true);
        setLoadingStatus('Uploading PDF...');

        try {
            const formData = new FormData();
            formData.append('file', file);

            setLoadingStatus('Extracting DNA fingerprint...');

            const response = await fetch(`${API_BASE}/papers/analyze`, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                throw new Error('Analysis failed');
            }

            setLoadingStatus('Finding lineage...');

            const result = await response.json();

            // Add the new paper node
            const newNode = {
                id: result.paper.id,
                type: 'paper',
                position: { x: result.paper.x || 400, y: result.paper.y || 800 },
                data: result.paper,
            };

            setNodes((nds) => [...nds, newNode]);
            setPapers((pps) => [...pps, result.paper]);

            // Track for checkpointing
            setCheckpointState(prev => ({
                ...prev,
                nodesAdded: [...prev.nodesAdded, result.paper.id]
            }));

            // Add edges
            if (result.edges && result.edges.length > 0) {
                const newEdges = result.edges.map((edge, i) => ({
                    id: `e-new-${Date.now()}-${i}`,
                    source: edge.source_id,
                    target: edge.target_id,
                    type: 'smoothstep',
                    animated: edge.edge_type === 'extends',
                    style: {
                        stroke: edgeColors[edge.edge_type] || edgeColors.unknown,
                        strokeWidth: 2,
                    },
                    markerEnd: {
                        type: MarkerType.ArrowClosed,
                        color: edgeColors[edge.edge_type] || edgeColors.unknown,
                    },
                    label: edge.label,
                    labelStyle: { fill: '#94a3b8', fontSize: 11 },
                    labelBgStyle: { fill: '#1f1f2e', fillOpacity: 0.9 },
                    data: edge,
                }));

                setEdges((eds) => [...eds, ...newEdges]);

                // Also save edges to backend
                await fetch(`${API_BASE}/graph/edges`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(result.edges),
                });
            }

            // Add discovered (ghost) papers to discovery queue
            if (result.discovered_papers && result.discovered_papers.length > 0) {
                const newDiscoveries = result.discovered_papers.map((paper) => ({
                    ...paper,
                    status: 'pending',
                    discovered_at: new Date().toISOString()
                }));

                setDiscoveryQueue((queue) => [...queue, ...newDiscoveries]);

                // Also add ghost nodes to the graph
                const ghostNodes = result.discovered_papers.map((paper, i) => ({
                    id: paper.id,
                    type: 'paper',
                    position: {
                        x: (paper.x || 300) + i * 200,
                        y: paper.y || 600
                    },
                    data: { ...paper, node_type: 'ghost' },
                }));

                setNodes((nds) => [...nds, ...ghostNodes]);
                setPapers((pps) => [...pps, ...result.discovered_papers]);
            }

            setLoadingStatus('Analysis complete!');
            setTimeout(() => setIsLoading(false), 1000);

        } catch (error) {
            console.error('Upload failed:', error);
            setLoadingStatus('Error: ' + error.message);
            setTimeout(() => setIsLoading(false), 2000);
        }
    }, [setNodes, setEdges]);

    // Handle discovery queue actions
    const handleAcceptDiscovery = useCallback((link) => {
        setDiscoveryQueue((queue) =>
            queue.map((item) =>
                item.paper_id === link.paper_id
                    ? { ...item, status: 'accepted' }
                    : item
            )
        );

        // Update node to be verified
        setNodes((nds) =>
            nds.map((node) =>
                node.id === link.paper_id
                    ? { ...node, data: { ...node.data, node_type: 'user' } }
                    : node
            )
        );

        // Track for checkpointing
        setCheckpointState(prev => ({
            ...prev,
            filterDecisions: [...prev.filterDecisions, {
                paper_id: link.paper_id,
                decision: 'accept',
                decided_at: new Date().toISOString()
            }]
        }));
    }, [setNodes]);

    const handleDismissDiscovery = useCallback((link) => {
        const paperId = link.paper_id;

        // Update discovery queue status
        setDiscoveryQueue((queue) =>
            queue.map((item) =>
                item.paper_id === paperId
                    ? { ...item, status: 'dismissed' }
                    : item
            )
        );

        // Find the paper data and connected edges before removing
        setNodes((currentNodes) => {
            const dismissedNode = currentNodes.find(n => n.id === paperId);
            if (dismissedNode) {
                // Get connected edges
                setEdges((currentEdges) => {
                    const connectedEdges = currentEdges.filter(
                        edge => edge.source === paperId || edge.target === paperId
                    );

                    // Add to session history with connection metadata
                    setSessionPapers((prev) => [
                        ...prev,
                        {
                            paper: dismissedNode.data,
                            added_at: new Date().toISOString(),
                            dismissed: true,
                            connections: connectedEdges.map(edge => ({
                                source_id: edge.source,
                                target_id: edge.target,
                                edge_type: edge.data?.edge_type || 'unknown',
                                label: edge.label
                            }))
                        }
                    ]);

                    // Remove connected edges from graph
                    return currentEdges.filter(
                        edge => edge.source !== paperId && edge.target !== paperId
                    );
                });
            }

            // Remove the node from the graph
            return currentNodes.filter(node => node.id !== paperId);
        });

        // Also remove from papers array
        setPapers((currentPapers) =>
            currentPapers.filter(p => p.id !== paperId)
        );

        // Track for checkpointing
        setCheckpointState(prev => ({
            ...prev,
            nodesRemoved: [...(prev.nodesRemoved || []), paperId],
            filterDecisions: [...prev.filterDecisions, {
                paper_id: paperId,
                decision: 'dismiss',
                decided_at: new Date().toISOString()
            }]
        }));
    }, [setNodes, setEdges]);

    // Handle node selection
    const onNodeClick = useCallback((event, node) => {
        setSelectedNode(node);
        setSelectedEdge(null);
        setRightPanelTab('details');
    }, []);

    // Handle edge selection
    const onEdgeClick = useCallback((event, edge) => {
        setSelectedEdge(edge);
        setSelectedNode(null);
        setRightPanelTab('details');
    }, []);

    // Handle paper selection from sidebar or chatbot citations
    const handleSelectPaper = useCallback((paperOrId) => {
        const paperId = typeof paperOrId === 'string' ? paperOrId : paperOrId.id;
        const node = nodes.find(n => n.id === paperId);
        if (node) {
            setSelectedNode(node);
            setSelectedEdge(null);
            setRightPanelTab('details');
        }
    }, [nodes]);

    // Handle checkpoint load - restore graph to checkpoint state
    const handleLoadCheckpoint = useCallback(async (checkpointData) => {
        console.log('Loading checkpoint:', checkpointData);
        setIsLoading(true);
        setLoadingStatus('Restoring checkpoint...');

        try {
            // Check if checkpoint has papers_data (preferred)
            const hasPapersData = checkpointData.papers_data && checkpointData.papers_data.length > 0;

            if (hasPapersData) {
                // Use papers_data directly for restoration (no DB query needed for nodes)
                console.log('Restoring from papers_data:', checkpointData.papers_data.length, 'papers');

                // Use stored positions directly - DO NOT apply auto-layout
                const flowNodes = checkpointData.papers_data.map(paper => ({
                    id: paper.id,
                    type: 'paper',
                    position: { x: paper.x || 0, y: paper.y || 0 },
                    data: paper,
                }));

                // Fetch edges from database to restore connections
                const checkpointNodeIds = new Set(checkpointData.papers_data.map(p => p.id));
                let flowEdges = [];

                try {
                    const graphResponse = await fetch(`${API_BASE}/graph/`);
                    if (graphResponse.ok) {
                        const graphData = await graphResponse.json();
                        flowEdges = graphData.edges
                            .filter(edge =>
                                checkpointNodeIds.has(edge.source_id) &&
                                checkpointNodeIds.has(edge.target_id)
                            )
                            .map((edge, i) => ({
                                id: `e-${i}`,
                                source: edge.source_id,
                                target: edge.target_id,
                                type: 'smoothstep',
                                animated: edge.edge_type === 'extends',
                                style: {
                                    stroke: edgeColors[edge.edge_type] || edgeColors.unknown,
                                    strokeWidth: 2,
                                    strokeDasharray: edge.edge_type === 'inspiration' ? '5,5' : undefined,
                                },
                                markerEnd: {
                                    type: MarkerType.ArrowClosed,
                                    color: edgeColors[edge.edge_type] || edgeColors.unknown,
                                },
                                label: edge.label,
                                labelStyle: { fill: '#94a3b8', fontSize: 11 },
                                labelBgStyle: { fill: '#1f1f2e', fillOpacity: 0.9 },
                                data: edge,
                            }));
                    }
                } catch (err) {
                    console.log('Could not fetch edges from DB:', err);
                }

                // Apply auto-layout WITH edges for proper year-based hierarchy
                const layoutedNodes = getLayoutedNodes(flowNodes, flowEdges, {
                    direction: 'TB',
                    nodeSpacing: 100,
                    rankSpacing: 200,
                });

                setNodes(layoutedNodes);
                setEdges(flowEdges);
                setPapers(checkpointData.papers_data);
                setCurrentCheckpointId(checkpointData.checkpoint_id);
                setCheckpointState(prev => ({
                    ...prev,
                    allNodeIds: checkpointData.papers_data.map(p => p.id)
                }));

                console.log(`Restored checkpoint with ${checkpointData.papers_data.length} papers and ${flowEdges.length} edges`);
                return;
            }

            // Fallback: use node_ids and query the database
            const checkpointNodeIds = new Set(checkpointData.node_ids || []);

            if (checkpointNodeIds.size === 0) {
                console.log('Checkpoint has no nodes, loading fresh graph');
                await loadGraph(user?.id || '');
                return;
            }

            // Fetch full graph data
            const response = await fetch(`${API_BASE}/graph/`);
            if (!response.ok) throw new Error('Failed to fetch graph');

            const fullData = await response.json();

            // Filter to only include nodes from checkpoint
            const filteredNodes = fullData.nodes.filter(paper =>
                checkpointNodeIds.has(paper.id)
            );

            // Convert to React Flow nodes
            const flowNodes = filteredNodes.map(paper => ({
                id: paper.id,
                type: 'paper',
                position: { x: paper.x || 0, y: paper.y || 0 },
                data: paper,
            }));

            // Filter edges to only include those between checkpoint nodes
            const flowEdges = fullData.edges
                .filter(edge =>
                    checkpointNodeIds.has(edge.source_id) &&
                    checkpointNodeIds.has(edge.target_id)
                )
                .map((edge, i) => ({
                    id: `e-${i}`,
                    source: edge.source_id,
                    target: edge.target_id,
                    type: 'smoothstep',
                    animated: edge.edge_type === 'extends',
                    style: {
                        stroke: edgeColors[edge.edge_type] || edgeColors.unknown,
                        strokeWidth: 2,
                        strokeDasharray: edge.edge_type === 'inspiration' ? '5,5' : undefined,
                    },
                    markerEnd: {
                        type: MarkerType.ArrowClosed,
                        color: edgeColors[edge.edge_type] || edgeColors.unknown,
                    },
                    label: edge.label,
                    labelStyle: { fill: '#94a3b8', fontSize: 11 },
                    labelBgStyle: { fill: '#1f1f2e', fillOpacity: 0.9 },
                    data: edge,
                }));

            // Apply auto-layout
            const layoutedNodes = getLayoutedNodes(flowNodes, flowEdges, {
                direction: 'TB',
                nodeSpacing: 100,
                rankSpacing: 200,
            });

            setNodes(layoutedNodes);
            setEdges(flowEdges);
            setPapers(filteredNodes);
            setCurrentCheckpointId(checkpointData.checkpoint_id);

            // Update checkpoint state with loaded nodes
            setCheckpointState(prev => ({
                ...prev,
                allNodeIds: Array.from(checkpointNodeIds)
            }));

            console.log(`Restored checkpoint with ${checkpointNodeIds.size} nodes from DB`);
        } catch (error) {
            console.error('Failed to load checkpoint:', error);
        } finally {
            setIsLoading(false);
        }
    }, [getLayoutedNodes, setNodes, setEdges]);

    // Pane click clears selection
    const onPaneClick = useCallback(() => {
        setSelectedNode(null);
        setSelectedEdge(null);
    }, []);

    // Handle auto-layout
    const handleAutoLayout = useCallback((direction = layoutDirection) => {
        setIsLayouting(true);

        // Apply layout after a small delay to show loading state
        setTimeout(() => {
            const layoutedNodes = getLayoutedNodes(nodes, edges, {
                direction,
                nodeSpacing: 100,
                rankSpacing: 200,
            });

            setNodes(layoutedNodes);
            setIsLayouting(false);
        }, 100);
    }, [nodes, edges, layoutDirection, getLayoutedNodes, setNodes]);

    // Handle layout direction change
    const handleLayoutDirectionChange = useCallback((direction) => {
        setLayoutDirection(direction);
        handleAutoLayout(direction);
    }, [handleAutoLayout]);

    // MiniMap node color
    const nodeColor = useCallback((node) => {
        if (node.data?.dismissed) return '#334155';
        const type = node.data?.node_type || 'global';
        const colors = {
            global: '#3b82f6',
            user: '#10b981',
            ghost: '#8b5cf6',
        };
        return colors[type] || colors.global;
    }, []);

    // Pending discovery count
    const pendingCount = discoveryQueue.filter(
        d => d.status === 'pending' || !d.status
    ).length;

    return (
        <div className="app-container">
            {/* User Header */}
            <div className="user-header">
                <div className="app-title">
                    <span className="title-icon">🏛️</span>
                    <span className="title-text">The Archaeologist</span>
                </div>
                <div className="user-controls">
                    {user && (
                        <span className="user-greeting">
                            Hi, {user.firstName || user.emailAddresses?.[0]?.emailAddress?.split('@')[0] || 'Researcher'}
                        </span>
                    )}
                    <UserButton
                        appearance={{
                            elements: {
                                avatarBox: "w-9 h-9",
                                userButtonPopoverCard: "bg-slate-800 border-slate-700",
                            }
                        }}
                    />
                </div>
            </div>

            {/* Left Sliding Panel */}
            <SlidingPanel
                side="left"
                defaultOpen={leftPanelOpen}
                width={320}
                title="Research Library"
                onToggle={setLeftPanelOpen}
            >
                {/* Checkpoint Controls at top */}
                <CheckpointControls
                    currentState={checkpointState}
                    currentNodes={nodes}  // Pass current canvas nodes for accurate checkpoint
                    onLoadCheckpoint={handleLoadCheckpoint}
                    onCheckpointSaved={(id) => console.log('Saved:', id)}
                    userId={user?.id || ''}  // Pass Clerk user ID for isolation
                />

                {/* URL Input */}
                <URLInput onPaperAdded={(data) => loadGraph(user?.id || '')} />

                {/* Original Sidebar Content */}
                <Sidebar
                    papers={papers}
                    selectedPaper={selectedNode?.data}
                    onSelectPaper={handleSelectPaper}
                    onUpload={handleUpload}
                    isLoading={isLoading}
                    embedded={true}
                    onAccept={(paper) => handleAcceptDiscovery({ paper_id: paper.id, ...paper })}
                    onDismiss={(paper) => handleDismissDiscovery({ paper_id: paper.id, ...paper })}
                />

                {/* Discovery Queue */}
                {pendingCount > 0 && (
                    <DiscoveryQueue
                        pendingLinks={discoveryQueue}
                        onAccept={handleAcceptDiscovery}
                        onDismiss={handleDismissDiscovery}
                        onViewDetails={(link) => handleSelectPaper(link.id || link.paper_id)}
                    />
                )}
            </SlidingPanel>

            {/* Main Canvas */}
            <div className="main-canvas" style={{
                flex: 1,
                position: 'relative',
                transition: 'all 0.3s ease-in-out'
            }}>
                <ReactFlow
                    nodes={nodes}
                    edges={edges}
                    onNodesChange={onNodesChange}
                    onEdgesChange={onEdgesChange}
                    onNodeClick={onNodeClick}
                    onEdgeClick={onEdgeClick}
                    onPaneClick={onPaneClick}
                    nodeTypes={nodeTypes}
                    fitView
                    minZoom={0.1}
                    maxZoom={2}
                    defaultViewport={{ x: 0, y: 0, zoom: 0.8 }}
                    proOptions={{ hideAttribution: true }}
                >
                    <DomainColumns />
                    <Background color="#1f1f2e" gap={50} />
                    <Controls
                        style={{
                            background: '#1f1f2e',
                            borderRadius: 12,
                            border: '1px solid rgba(255,255,255,0.08)',
                        }}
                    />
                    <MiniMap
                        nodeColor={nodeColor}
                        maskColor="rgba(0, 0, 0, 0.8)"
                        style={{
                            background: '#1f1f2e',
                            borderRadius: 12,
                            border: '1px solid rgba(255,255,255,0.08)',
                        }}
                    />
                </ReactFlow>

                {/* Layout Controls */}
                <LayoutControls
                    onAutoLayout={() => handleAutoLayout()}
                    onDirectionChange={handleLayoutDirectionChange}
                    isLayouting={isLayouting}
                    currentDirection={layoutDirection}
                />

                {/* Time Axis Labels */}
                <div className="time-axis">
                    {[2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026].map(year => (
                        <div key={year} className="time-label">{year}</div>
                    ))}
                </div>

                {/* Status Bar */}
                {isLoading && (
                    <div className="status-bar">
                        <div className="loading-spinner" style={{ width: 16, height: 16 }}></div>
                        <span className="status-text">{loadingStatus}</span>
                    </div>
                )}
            </div>

            {/* Right Sliding Panel */}
            <SlidingPanel
                side="right"
                defaultOpen={rightPanelOpen}
                width={420}
                title=""
                onToggle={setRightPanelOpen}
            >
                {/* Tab Switcher */}
                <div style={{
                    display: 'flex',
                    borderBottom: '1px solid var(--border-color, #1e293b)',
                    padding: '0 8px'
                }}>
                    {[
                        { id: 'details', label: '🔬 Lab Bench', icon: '🔬' },
                        { id: 'chatbot', label: '💬 Chat', icon: '💬' },
                        { id: 'history', label: '📋 History', icon: '📋' },
                    ].map(tab => (
                        <button
                            key={tab.id}
                            onClick={() => setRightPanelTab(tab.id)}
                            style={{
                                flex: 1,
                                padding: '12px 8px',
                                fontSize: '12px',
                                fontWeight: 500,
                                backgroundColor: 'transparent',
                                color: rightPanelTab === tab.id
                                    ? 'var(--text-primary, #f1f5f9)'
                                    : 'var(--text-muted, #64748b)',
                                border: 'none',
                                borderBottom: rightPanelTab === tab.id
                                    ? '2px solid var(--accent-blue, #3b82f6)'
                                    : '2px solid transparent',
                                cursor: 'pointer',
                                transition: 'all 0.2s'
                            }}
                        >
                            {tab.label}
                            {tab.id === 'history' && sessionPapers.length > 0 && (
                                <span style={{
                                    marginLeft: '4px',
                                    backgroundColor: 'var(--accent-purple, #8b5cf6)',
                                    color: 'white',
                                    fontSize: '10px',
                                    padding: '1px 5px',
                                    borderRadius: '8px'
                                }}>
                                    {sessionPapers.length}
                                </span>
                            )}
                        </button>
                    ))}
                </div>

                {/* Tab Content */}
                <div style={{ flex: 1, overflow: 'hidden' }}>
                    {rightPanelTab === 'details' && (
                        <DetailPanel
                            selectedNode={selectedNode}
                            selectedEdge={selectedEdge}
                            edges={edges}
                            embedded={true}
                        />
                    )}
                    {rightPanelTab === 'chatbot' && (
                        <ChatbotPanel
                            onCitationClick={handleSelectPaper}
                            selectedPaper={selectedNode?.data}
                            edges={edges}
                        />
                    )}
                    {rightPanelTab === 'history' && (
                        <SessionHistory
                            sessionPapers={sessionPapers}
                            onAddToGraph={(paper) => {
                                // Add paper to checkpointState for next save
                                setCheckpointState(prev => ({
                                    ...prev,
                                    nodesAdded: [...prev.nodesAdded, paper.id]
                                }));
                                // Remove from session papers
                                setSessionPapers(prev =>
                                    prev.filter(p => p.paper?.id !== paper.id)
                                );
                            }}
                            onRemove={(paperId) => {
                                setSessionPapers(prev =>
                                    prev.filter(p => p.paper?.id !== paperId)
                                );
                            }}
                            onViewDetails={(paper) => handleSelectPaper(paper)}
                        />
                    )}
                </div>
            </SlidingPanel>
        </div>
    );
}

export default App;
