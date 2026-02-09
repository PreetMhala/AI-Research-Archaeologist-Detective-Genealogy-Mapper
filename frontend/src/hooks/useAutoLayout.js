/**
 * useAutoLayout Hook
 * 
 * Pure JavaScript implementation of hierarchical layout for React Flow nodes.
 * Organizes papers by citation relationships and publication year.
 * No external dependencies - fully ESM compatible.
 */
import { useCallback } from 'react';

// Node dimensions for layout calculation
const NODE_WIDTH = 280;
const NODE_HEIGHT = 140;

/**
 * Layout configuration options
 */
const DEFAULT_LAYOUT_OPTIONS = {
    direction: 'TB',      // TB = top-to-bottom, LR = left-to-right
    nodeSpacing: 150,     // Horizontal spacing between nodes (increased)
    rankSpacing: 250,     // Vertical spacing between ranks/years (increased)
    marginX: 200,
    marginY: 100,
};

/**
 * Custom hook for auto-laying out graph nodes
 */
export function useAutoLayout() {
    /**
     * Apply domain-based column layout to nodes
     * 
     * Layout strategy:
     * - 4 vertical columns: LLM | CV | VLM | Audio
     * - Within each column, papers are arranged by year (Y axis)
     * - Papers in the same year within a column are offset horizontally
     */
    const getLayoutedNodes = useCallback((nodes, edges, options = {}) => {
        if (!nodes.length) return nodes;

        const config = { ...DEFAULT_LAYOUT_OPTIONS, ...options };

        // Domain column X positions (wider spacing for readability - 350px between columns)
        const DOMAIN_COLUMNS = {
            'LLM': 350,        // Column 1
            'CV': 700,         // Column 2 (350px gap)
            'VLM': 1050,       // Column 3 (350px gap)
            'Audio': 1400,     // Column 4 (350px gap)
            'Multimodal': 875, // Between CV and VLM
        };

        // Paper node dimensions for calculating offsets
        const NODE_WIDTH = 280;
        const NODE_HEIGHT = 100;

        // Timeline Y positioning with generous spacing
        const BASE_YEAR = 2012; // AlexNet year
        const TIMELINE_START_Y = 100;
        const YEAR_SPACING = 220; // More vertical spacing per year

        // Group nodes by domain
        const nodesByDomain = {
            'LLM': [],
            'CV': [],
            'VLM': [],
            'Audio': [],
            'Multimodal': []
        };

        nodes.forEach(node => {
            const domain = node.data?.domain || 'LLM';
            if (!nodesByDomain[domain]) {
                nodesByDomain[domain] = [];
            }
            nodesByDomain[domain].push(node);
        });

        // Within each domain, group by year for Y positioning
        const layoutedNodes = [];

        Object.entries(nodesByDomain).forEach(([domain, domainNodes]) => {
            if (!domainNodes.length) return;

            // Get base X position for this domain column
            const baseX = DOMAIN_COLUMNS[domain] || 500;

            // Group by year within this domain
            const nodesByYear = {};
            domainNodes.forEach(node => {
                const year = node.data?.year || 2020;
                if (!nodesByYear[year]) nodesByYear[year] = [];
                nodesByYear[year].push(node);
            });

            // Position each year group
            Object.entries(nodesByYear).forEach(([yearStr, yearNodes]) => {
                const year = parseInt(yearStr);
                const yPos = TIMELINE_START_Y + (year - BASE_YEAR) * YEAR_SPACING;

                // For papers in same year, stack them vertically with slight horizontal offset
                yearNodes.forEach((node, index) => {
                    // If more than 1 paper in same year, stack vertically
                    const verticalOffset = index * (NODE_HEIGHT + 20);
                    // Slight horizontal offset to show they're grouped
                    const horizontalOffset = index * 30;

                    const xPos = baseX + horizontalOffset;
                    const yPosAdjusted = yPos + verticalOffset;

                    layoutedNodes.push({
                        ...node,
                        position: { x: xPos, y: yPosAdjusted },
                        style: { ...node.style },
                    });
                });
            });
        });

        return layoutedNodes;
    }, []);

    /**
     * Apply timeline-based layout (organize by year)
     */
    const getTimelineLayout = useCallback((nodes, edges) => {
        if (!nodes.length) return nodes;

        // Group nodes by year
        const nodesByYear = {};
        nodes.forEach(node => {
            const year = node.data?.year || 2020;
            if (!nodesByYear[year]) nodesByYear[year] = [];
            nodesByYear[year].push(node);
        });

        // Sort years chronologically
        const sortedYears = Object.keys(nodesByYear).sort((a, b) => parseInt(a) - parseInt(b));

        // Calculate positions
        const YEAR_HEIGHT = 200;
        const NODE_GAP = 80;
        const START_Y = 80;
        const START_X = 150;

        const layoutedNodes = [];

        sortedYears.forEach((year, yearIndex) => {
            const nodesInYear = nodesByYear[year];

            nodesInYear.forEach((node, nodeIndex) => {
                layoutedNodes.push({
                    ...node,
                    position: {
                        x: START_X + nodeIndex * (NODE_WIDTH + NODE_GAP),
                        y: START_Y + yearIndex * YEAR_HEIGHT,
                    },
                    style: {
                        ...node.style,
                    },
                });
            });
        });

        return layoutedNodes;
    }, []);

    /**
     * Apply smart layout that combines hierarchy with timeline
     */
    const getSmartLayout = useCallback((nodes, edges, options = {}) => {
        if (!nodes.length) return nodes;

        // Use the hierarchical layout
        let layoutedNodes = getLayoutedNodes(nodes, edges, options);

        // Resolve any remaining collisions
        return resolveCollisions(layoutedNodes);
    }, [getLayoutedNodes]);

    return {
        getLayoutedNodes,
        getTimelineLayout,
        getSmartLayout,
    };
}

/**
 * Resolve node collisions by adjusting positions
 */
function resolveCollisions(nodes, iterations = 5) {
    let result = nodes.map(n => ({ ...n, position: { ...n.position } }));

    for (let i = 0; i < iterations; i++) {
        for (let j = 0; j < result.length; j++) {
            const node = result[j];

            for (let k = j + 1; k < result.length; k++) {
                const other = result[k];

                const dx = other.position.x - node.position.x;
                const dy = other.position.y - node.position.y;
                const minDistX = NODE_WIDTH + 40;
                const minDistY = NODE_HEIGHT + 40;

                // If nodes overlap horizontally and vertically
                if (Math.abs(dx) < minDistX && Math.abs(dy) < minDistY) {
                    // Push apart primarily horizontally
                    const pushX = (minDistX - Math.abs(dx)) / 2 + 10;

                    if (dx >= 0) {
                        node.position.x -= pushX;
                        other.position.x += pushX;
                    } else {
                        node.position.x += pushX;
                        other.position.x -= pushX;
                    }
                }
            }
        }
    }

    return result;
}

export default useAutoLayout;
