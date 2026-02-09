"""Pydantic models for data validation."""
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from enum import Enum


class EdgeType(str, Enum):
    """Types of relationships between papers."""
    EXTENDS = "extends"          # Direct ancestor, builds upon
    REFUTES = "refutes"          # Contradicts or disproves
    OPTIMIZES = "optimizes"      # Improves efficiency/performance
    INSPIRATION = "inspiration"  # Borrows concept, different domain
    CONCURRENT = "concurrent"    # Published same time, similar work
    
    # Cross-domain edge types
    CROSS_DOMAIN_EXTENDS = "cross_domain_extends"  # Concept ported to different domain
    ENABLES = "enables"          # Foundational work enabling multiple domains
    
    UNKNOWN = "unknown"


class NodeType(str, Enum):
    """Types of nodes in the graph."""
    GLOBAL = "global"    # Pre-seeded famous papers
    USER = "user"        # User uploaded
    GHOST = "ghost"      # Discovered by Shadow Search


class PaperDNA(BaseModel):
    """The 'DNA Fingerprint' extracted from a paper."""
    villain: str = Field(..., description="The specific problem being attacked")
    hero: str = Field(..., description="The proposed method/solution")
    outcome: str = Field(..., description="Key results and improvements")
    key_concepts: List[str] = Field(default_factory=list, description="Core technical concepts")


class Paper(BaseModel):
    """A research paper node in the genealogy map."""
    id: str = Field(..., description="Unique identifier (hash of title)")
    title: str
    year: int
    authors: List[str] = Field(default_factory=list)
    abstract: Optional[str] = None
    problem_cluster: str = Field(default="General", description="Topic cluster")
    
    # Multi-domain support
    domain: str = Field(default="LLM", description="Research domain: LLM, CV, VLM, Audio, Multimodal")
    sub_domain: Optional[str] = Field(default=None, description="More specific categorization")
    topic_weights: dict = Field(default_factory=dict, description="Topic relevance weights (0-1)")
    
    dna: Optional[PaperDNA] = None
    node_type: NodeType = NodeType.GLOBAL
    arxiv_id: Optional[str] = None
    semantic_scholar_id: Optional[str] = None
    url: Optional[str] = None  # Link to paper (arxiv, S2, etc.)
    
    # Discovery metadata (for ghost papers)
    discovery_source: Optional[str] = None  # "semantic_scholar", "serper", "pdf_citation"
    discovered_via: Optional[str] = None  # Paper ID that led to discovery
    contribution_summary: Optional[str] = None  # How this paper contributed
    
    # Position on the map (calculated by Cartographer)
    x: float = 0.0
    y: float = 0.0
    
    # Filter state
    dismissed: bool = False  # User dismissed this paper


class Edge(BaseModel):
    """A relationship between two papers."""
    source_id: str
    target_id: str
    edge_type: EdgeType
    label: str = Field(..., description="Human-readable description of relationship")
    evidence: Optional[str] = Field(None, description="Source of proof (e.g., 'Table 2')")
    weight: float = Field(default=1.0, ge=0.0, le=1.0)


class GenealogyGraph(BaseModel):
    """The complete genealogy map."""
    nodes: List[Paper] = Field(default_factory=list)
    edges: List[Edge] = Field(default_factory=list)


class AnalysisRequest(BaseModel):
    """Request to analyze a new paper."""
    pdf_content: Optional[bytes] = None
    pdf_url: Optional[str] = None
    title: Optional[str] = None


class AnalysisResponse(BaseModel):
    """Response from paper analysis."""
    paper: Paper
    edges: List[Edge]
    discovered_papers: List[Paper] = Field(default_factory=list, description="Ghost nodes found")
    reasoning: str = Field(..., description="Gemini's reasoning about placement")
