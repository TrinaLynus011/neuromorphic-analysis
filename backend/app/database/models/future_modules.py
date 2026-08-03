from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

# =========================================================================
# FUTURE MODULE PLACEHOLDERS FOR SCIENTIFIC JOURNAL EXTENSIONS
# =========================================================================

class NeuromorphicState(Base, UUIDMixin, TimestampMixin):
    """
    FUTURE WORK PLACEHOLDER: Spiking Neural Network (SNN) hardware state tracker.
    Saves neuronal membrane potentials and firing timelines for Intel Loihi coprocessors.
    """
    __tablename__ = "future_neuromorphic_states"
    __table_args__ = {"comment": "PLACEHOLDER: Spiking Neural Network neuronal state snapshots"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    membrane_potentials = Column(JSON, nullable=False, comment="Array of neuron membrane potential values at simulated time-step")
    synaptic_weights_reference = Column(String(255), nullable=True, comment="Reference path to the synaptic weight matrix artifact")
    step_index = Column(Integer, nullable=False, comment="Simulated time-step counter")
    simulated_at = Column(DateTime(timezone=True), nullable=False, comment="Timestamp of state simulation snapshot")

    patient = relationship("Patient", back_populates="neuromorphic_state")

class KnowledgeGraphNode(Base, UUIDMixin, TimestampMixin):
    """
    FUTURE WORK PLACEHOLDER: Neuro-symbolic clinical knowledge graph entities.
    """
    __tablename__ = "future_kg_nodes"
    __table_args__ = {"comment": "PLACEHOLDER: Clinical Knowledge Graph nodes (diseases, guidelines, drugs)"}

    node_type = Column(String(50), nullable=False, index=True, comment="E.g. DISEASE, SYMPTOM, DRUG, GUIDELINE")
    name = Column(String(150), unique=True, index=True, nullable=False, comment="Label representing the clinical concept")
    properties = Column(JSON, default=dict, nullable=True, comment="Additional descriptive attributes")

class KnowledgeGraphEdge(Base, UUIDMixin, TimestampMixin):
    """
    FUTURE WORK PLACEHOLDER: Clinical knowledge graph connections.
    """
    __tablename__ = "future_kg_edges"
    __table_args__ = {"comment": "PLACEHOLDER: Knowledge Graph relationship links"}

    source_node_id = Column(ForeignKey("future_kg_nodes.id", ondelete="CASCADE"), nullable=False, index=True, comment="Source concept node")
    target_node_id = Column(ForeignKey("future_kg_nodes.id", ondelete="CASCADE"), nullable=False, index=True, comment="Target concept node")
    edge_type = Column(String(50), nullable=False, index=True, comment="E.g. DIAGNOSED_WITH, CONTRAINDICATED_FOR")
    weight = Column(Double, default=1.0, nullable=False, comment="Relationship strength weight")


