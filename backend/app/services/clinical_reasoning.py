import logging
from typing import List, Dict, Any, Tuple, Optional
from uuid import UUID

from app.core.ontology import ClinicalEntityType, ClinicalRelationshipType
from app.repositories.graph_repository import GraphRepositoryFactory, GraphRepository
from app.database.models.future_modules import KnowledgeGraphNode, KnowledgeGraphEdge
from app.schemas.graph import PathResponse, NodeResponse, EdgeResponse, ReasoningChainResponse
from app.services.graph_service import GraphService

logger = logging.getLogger(__name__)

class ClinicalReasoningEngine:
    """
    Implements semantic reasoning services on the Clinical Knowledge Graph (CKG).
    Performs relationship inference, risk factor discovery, temporal trend analysis,
    and constructs explainable evidence paths.
    """
    def __init__(self, session):
        self.session = session
        self.repo: GraphRepository = GraphRepositoryFactory.get_repository(session=session)
        self.graph_service = GraphService(session=session)

    async def discover_risk_factors(self, patient_node_id: UUID) -> List[Dict[str, Any]]:
        """
        Discovers anomalous patient vitals, lab results, or events in the patient's subgraph.
        """
        nodes, edges = await self.repo.query_subgraph(patient_node_id, max_depth=1)
        
        anomalies = []
        for node in nodes:
            props = node.properties or {}
            
            # 1. Vital anomalies (e.g. Heart Rate tachy/bradycardia, SpO2 hypoxia)
            if node.node_type == ClinicalEntityType.VITAL:
                val = props.get("value")
                unit = props.get("unit")
                if val is not None:
                    if unit == "BPM" and (val > 100 or val < 60):
                        anomalies.append({
                            "node_id": str(node.id),
                            "name": node.name,
                            "type": "VITAL_ANOMALY",
                            "severity": "CRITICAL" if val > 120 or val < 50 else "HIGH",
                            "description": f"Physiological vital threshold violated: {val} BPM (Normal range: 60-100 BPM)."
                        })
                    elif unit == "%" and val < 95:
                        anomalies.append({
                            "node_id": str(node.id),
                            "name": node.name,
                            "type": "HYPOXIA_ALERT",
                            "severity": "CRITICAL" if val < 90 else "HIGH",
                            "description": f"Hypoxia warning detected: Oxygen saturation level at {val}%."
                        })

            # 2. Lab Result anomalies
            elif node.node_type == ClinicalEntityType.LAB_RESULT:
                flag = props.get("flag")
                val = props.get("value")
                if flag and flag.upper() in ["H", "L", "HIGH", "LOW", "CRITICAL"]:
                    anomalies.append({
                        "node_id": str(node.id),
                        "name": node.name,
                        "type": "LAB_ANOMALY",
                        "severity": "CRITICAL" if flag.upper() == "CRITICAL" else "HIGH",
                        "description": f"Abnormal laboratory test result reported: {node.name} (marked {flag})."
                    })
                    
        return anomalies

    async def infer_relationships(self, patient_node_id: UUID) -> List[Tuple[str, str, str]]:
        """
        Uses reasoning rules to deduce implicit medical connections.
        e.g., patient is ordered a medication they are allergic to -> contraindication.
        """
        nodes, edges = await self.repo.query_subgraph(patient_node_id, max_depth=2)
        
        inferred_triples = []
        diagnoses = [n for n in nodes if n.node_type == ClinicalEntityType.DIAGNOSIS]
        medications = [n for n in nodes if n.node_type == ClinicalEntityType.MEDICATION]
        vitals = [n for n in nodes if n.node_type == ClinicalEntityType.VITAL]
        
        # Rule 1: Allergy-Medication Contraindication Check
        allergies = [n for n in nodes if n.node_type == ClinicalEntityType.ALLERGY]
        for allergy in allergies:
            allergen = allergy.name.lower()
            for med in medications:
                if allergen in med.name.lower():
                    inferred_triples.append((
                        med.name,
                        ClinicalRelationshipType.CONTRAINDICATES.value,
                        f"Patient (due to allergy: {allergy.name})"
                    ))

        # Rule 2: Vital indicates uncontrolled Diagnosis
        for vital in vitals:
            props = vital.properties or {}
            val = props.get("value")
            unit = props.get("unit")
            if val is not None:
                # If high heart rate and patient has Heart Failure diagnosis
                if unit == "BPM" and val > 100:
                    for diag in diagnoses:
                        if "heart failure" in diag.name.lower() or "cardio" in diag.name.lower():
                            inferred_triples.append((
                                vital.name,
                                ClinicalRelationshipType.WORSENS.value,
                                diag.name
                            ))

        return inferred_triples

    async def perform_temporal_reasoning(self, patient_node_id: UUID) -> List[Dict[str, Any]]:
        """
        Analyzes sequential event node timelines to detect deterioration trends.
        e.g. DISCHARGE followed by vital anomalies or high-severity events.
        """
        nodes, edges = await self.repo.query_subgraph(patient_node_id, max_depth=2)
        
        # Get all events
        events = [n for n in nodes if n.node_type == ClinicalEntityType.CLINICAL_EVENT]
        # Sort by timestamp
        def get_timestamp(node):
            props = node.properties or {}
            return props.get("recorded_at", "")
            
        events.sort(key=get_timestamp)
        
        trends = []
        # Look for deterioration sequence: Discharge -> Vital Anomaly/Critical Event
        discharge_seen = False
        for ev in events:
            if "discharge" in ev.name.lower() or "discharged" in ev.name.lower():
                discharge_seen = True
                continue
            
            if discharge_seen:
                severity = (ev.properties or {}).get("severity", "LOW")
                if severity.upper() in ["HIGH", "CRITICAL"]:
                    trends.append({
                        "trend_type": "POST_DISCHARGE_RELAPSE",
                        "severity": severity.upper(),
                        "description": f"Sequential deterioration trend: Discharged followed by critical event: '{ev.name}' ({ev.properties.get('description')})."
                    })
        return trends

    async def generate_explanation_chain(self, patient_uuid: UUID) -> ReasoningChainResponse:
        """
        Traces pathways from patient vitals/diagnoses to active recommendations,
        returning a serialized logical evidence chain.
        """
        # Sync first to ensure CKG represents latest database state
        await self.graph_service.sync_patient_graph(patient_uuid)
        
        # Get patient node
        patient_node = await self.repo.get_node_by_name(str(patient_uuid), ClinicalEntityType.PATIENT)
        if not patient_node:
            # Try by actual name if UUID name not found
            nodes, _ = await self.repo.query_subgraph(patient_uuid, max_depth=1)
            patient_node = next((n for n in nodes if n.node_type == ClinicalEntityType.PATIENT), None)

        if not patient_node:
            raise ValueError(f"Patient node not found for UUID: {patient_uuid}")

        # Discovered risk factors and inferred rules
        risks = await self.discover_risk_factors(patient_node.id)
        inferred = await self.infer_relationships(patient_node.id)
        trends = await self.perform_temporal_reasoning(patient_node.id)

        # Build natural-language explanation string
        explanation_parts = []
        if risks:
            explanation_parts.append(f"Patient manifests {len(risks)} clinical risk anomaly(ies):")
            for r in risks:
                explanation_parts.append(f"- {r['description']}")
        
        if inferred:
            explanation_parts.append("\nLogical inference rules triggered:")
            for s, r, o in inferred:
                explanation_parts.append(f"- [{s}] is deduced to [{r}] [{o}].")

        if trends:
            explanation_parts.append("\nTemporal trend concerns:")
            for t in trends:
                explanation_parts.append(f"- {t['description']}")

        if not explanation_parts:
            explanation = "Patient physiological telemetry parameters reside within normal baseline limits."
        else:
            explanation = "\n".join(explanation_parts)

        # Retrieve paths (shortest paths from Patient to Recommendation nodes)
        nodes, edges = await self.repo.query_subgraph(patient_node.id, max_depth=2)
        rec_nodes = [n for n in nodes if n.node_type == ClinicalEntityType.RECOMMENDATION]
        
        evidence_paths = []
        for rec in rec_nodes:
            path_nodes, path_edges = await self.repo.find_shortest_path(patient_node.id, rec.id, max_depth=4)
            if path_nodes:
                # Convert nodes and edges to response schemas
                node_responses = [NodeResponse(id=n.id, node_type=n.node_type, name=n.name, properties=n.properties or {}) for n in path_nodes]
                edge_responses = [EdgeResponse(id=e.id, source_node_id=e.source_node_id, target_node_id=e.target_node_id, edge_type=e.edge_type, weight=e.weight) for e in path_edges]
                evidence_paths.append(PathResponse(nodes=node_responses, edges=edge_responses))

        # Mock risk score extraction (in real scenario, we read from risk_predictions table)
        return ReasoningChainResponse(
            patient_id=str(patient_uuid),
            risk_score=0.78 if risks else 0.05,
            classification="HIGH" if risks else "LOW",
            explanation=explanation,
            evidence_paths=evidence_paths
        )
