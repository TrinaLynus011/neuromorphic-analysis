import logging
from typing import Dict, Any, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.ontology import ClinicalEntityType
from app.repositories.graph_repository import GraphRepositoryFactory, GraphRepository
from app.services.graph_service import GraphService

logger = logging.getLogger(__name__)

class KGTwinInterface:
    """
    Exposes extension interfaces for continuous Physiological Digital Twin simulations.
    Exposes Patient States, Historical Event Timelines, and Clinical contexts.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo: GraphRepository = GraphRepositoryFactory.get_repository(session=session)
        self.graph_service = GraphService(session=session)

    async def get_patient_physiological_state(self, patient_uuid: UUID) -> Dict[str, Any]:
        """
        Retrieves current physiological vector state for digital twin calculations.
        Extracts recent vitals, metabolic labs, and active diagnoses.
        """
        # Ensure graph has latest data synchronized
        await self.graph_service.sync_patient_graph(patient_uuid)
        
        nodes, edges = await self.repo.query_subgraph(patient_uuid, max_depth=2)
        
        vitals = []
        labs = []
        diagnoses = []
        
        for node in nodes:
            props = node.properties or {}
            if node.node_type == ClinicalEntityType.VITAL:
                vitals.append({
                    "concept": node.name,
                    "value": props.get("value"),
                    "unit": props.get("unit"),
                    "timestamp": props.get("recorded_at")
                })
            elif node.node_type == ClinicalEntityType.LAB_RESULT:
                labs.append({
                    "test": node.name,
                    "value": props.get("value"),
                    "unit": props.get("unit"),
                    "flag": props.get("flag")
                })
            elif node.node_type == ClinicalEntityType.DIAGNOSIS:
                diagnoses.append({
                    "condition": node.name,
                    "icd_code": props.get("code")
                })

        return {
            "patient_id": str(patient_uuid),
            "state_vector": {
                "vitals_readings": vitals,
                "labs_readings": labs,
                "diagnoses": diagnoses
            },
            "status": "ready_for_simulation"
        }

    async def get_historical_event_stream(self, patient_uuid: UUID) -> List[Dict[str, Any]]:
        """
        Retrieves chronological event streams connected by FOLLOWED_BY edges.
        """
        nodes, edges = await self.repo.query_subgraph(patient_uuid, max_depth=2)
        
        events = [n for n in nodes if n.node_type == ClinicalEntityType.CLINICAL_EVENT]
        # Sort by timestamp
        def get_timestamp(node):
            props = node.properties or {}
            return props.get("recorded_at", "")
            
        events.sort(key=get_timestamp)
        
        stream = []
        for ev in events:
            props = ev.properties or {}
            stream.append({
                "event_id": str(ev.id),
                "type": ev.name,
                "description": props.get("description"),
                "severity": props.get("severity"),
                "timestamp": props.get("recorded_at")
            })
            
        return stream

    async def get_twin_prediction_context(self, patient_uuid: UUID) -> Dict[str, Any]:
        """
        Builds the baseline graph topology context necessary to compute predictive outcome
        changes when running physiological forward simulations.
        """
        state = await self.get_patient_physiological_state(patient_uuid)
        timeline = await self.get_historical_event_stream(patient_uuid)
        
        return {
            "physiological_baseline": state["state_vector"],
            "event_history_baseline": timeline,
            "ontology_version": "NCF-CKG-v1.0"
        }
