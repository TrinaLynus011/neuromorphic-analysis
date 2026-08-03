from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from uuid import UUID

class NodeBase(BaseModel):
    node_type: str = Field(..., description="E.g. PATIENT, DISEASE, VITAL, MEDICATION")
    name: str = Field(..., description="Label or name representing the clinical entity")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Custom descriptive attributes")

class NodeCreate(NodeBase):
    pass

class NodeResponse(NodeBase):
    id: UUID
    
    class Config:
        from_attributes = True


class EdgeBase(BaseModel):
    edge_type: str = Field(..., description="E.g. HAS_DIAGNOSIS, CONTRAINDICATES, CAUSES")
    weight: float = Field(default=1.0, description="Strength of connection between nodes")

class EdgeCreate(EdgeBase):
    source_node_id: UUID = Field(..., description="UUID of the source node")
    target_node_id: UUID = Field(..., description="UUID of the target node")

class EdgeResponse(EdgeBase):
    id: UUID
    source_node_id: UUID
    target_node_id: UUID

    class Config:
        from_attributes = True


class PathResponse(BaseModel):
    nodes: List[NodeResponse] = Field(default_factory=list, description="Ordered sequence of nodes along the path")
    edges: List[EdgeResponse] = Field(default_factory=list, description="Ordered sequence of edges connecting the nodes")


class SubgraphResponse(BaseModel):
    nodes: List[NodeResponse] = Field(default_factory=list)
    edges: List[EdgeResponse] = Field(default_factory=list)


class GraphQueryRequest(BaseModel):
    query_string: Optional[str] = Field(None, description="Direct query expression (e.g. Cypher pattern or keyword)")
    pattern: Optional[Dict[str, Any]] = Field(None, description="Structured query dictionary for node/edge matching")


class ReasoningChainResponse(BaseModel):
    patient_id: str = Field(..., description="Clinical patient ID")
    risk_score: float = Field(..., description="Calculated readmission risk score")
    classification: str = Field(..., description="Low, Medium, High, or Critical risk tier")
    explanation: str = Field(..., description="Natural language justification of risk factors")
    evidence_paths: List[PathResponse] = Field(default_factory=list, description="Traversed paths supporting the risk inference")


class DigitalTwinStateInterface(BaseModel):
    patient_id: UUID
    state_variables: Dict[str, Any]
    simulation_context: Dict[str, Any] = Field(default_factory=dict)
