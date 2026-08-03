import logging
from typing import Dict, Any, List, Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.ontology import OntologyRegistry, ClinicalEntityType, ClinicalRelationshipType
from app.repositories.graph_repository import GraphRepositoryFactory, GraphRepository
from app.database.models.future_modules import KnowledgeGraphNode, KnowledgeGraphEdge
from app.database.models.clinical import Patient
from app.database.models.history import Diagnosis
from app.database.models.medication import MedicationOrder
from app.database.models.laboratory import LabResult
from app.database.models.vitals import HeartRate, OxygenSaturation
from app.database.models.events import PatientEvent
from app.database.models.recommendation import Recommendation
from app.exceptions.clinical_exceptions import PatientNotFoundError

logger = logging.getLogger(__name__)

class GraphService:
    """
    Coordinates entity creation, schema validation, and patient EHR graph synchronization.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo: GraphRepository = GraphRepositoryFactory.get_repository(session=session)

    async def register_node(self, node_type: str, name: str, properties: Dict[str, Any]) -> KnowledgeGraphNode:
        """Validates and persists a concept node into the Clinical Knowledge Graph."""
        if not OntologyRegistry.validate_node(node_type):
            raise ValueError(f"Invalid clinical entity type: '{node_type}'. Must conform to CKG Ontology.")
        
        node = await self.repo.add_node(node_type.upper(), name, properties)
        logger.info(f"Registered node: ({node.node_type}:{node.name})")
        return node

    async def register_edge(self, source_id: UUID, target_id: UUID, edge_type: str, weight: float = 1.0) -> KnowledgeGraphEdge:
        """Validates and connects two nodes with a semantic relationship link."""
        source_node = await self.repo.get_node_by_id(source_id)
        target_node = await self.repo.get_node_by_id(target_id)
        
        if not source_node or not target_node:
            raise ValueError("Both source and target nodes must exist to create an edge link.")

        if not OntologyRegistry.validate_relationship(edge_type):
            raise ValueError(f"Invalid clinical relationship type: '{edge_type}'.")

        if not OntologyRegistry.validate_triple(source_node.node_type, edge_type, target_node.node_type):
            raise ValueError(
                f"Semantic constraint violation: Connection ({source_node.node_type}) -[{edge_type}]-> "
                f"({target_node.node_type}) is invalid under CKG guidelines."
            )

        edge = await self.repo.add_edge(source_id, target_id, edge_type.upper(), weight)
        logger.info(f"Connected: ({source_node.name}) -[{edge.edge_type}]-> ({target_node.name})")
        return edge

    async def sync_patient_graph(self, patient_uuid: UUID) -> Tuple[List[KnowledgeGraphNode], List[KnowledgeGraphEdge]]:
        """
        Synchronizes relational SQL models (vitals, meds, predictions, recommendations)
        into a unified semantic subgraph mapping the patient's continuous care profile.
        """
        # 1. Fetch Patient record
        stmt = select(Patient).filter(Patient.id == patient_uuid)
        result = await self.session.execute(stmt)
        patient = result.scalars().first()
        if not patient:
            raise PatientNotFoundError(str(patient_uuid))

        # 2. Register Patient Node
        patient_props = {
            "patient_id": patient.patient_id,
            "age": patient.age,
            "gender": patient.gender,
            "status": "monitored" if not patient.is_deleted else "discharged"
        }
        pat_node = await self.register_node(ClinicalEntityType.PATIENT, patient.name, patient_props)

        synced_nodes = [pat_node]
        synced_edges = []

        # Helper method to link a node to the patient
        async def link_to_patient(tgt_node, rel_type: ClinicalRelationshipType, weight: float = 1.0):
            edge = await self.register_edge(pat_node.id, tgt_node.id, rel_type, weight)
            synced_nodes.append(tgt_node)
            synced_edges.append(edge)

        # 3. Synchronize Diagnoses (SQLAlchemy Diagnosis -> icd_code, description, diagnosed_date)
        stmt_diag = select(Diagnosis).filter(Diagnosis.patient_id == patient_uuid)
        res_diag = await self.session.execute(stmt_diag)
        diagnoses = res_diag.scalars().all()
        for diag in diagnoses:
            diag_node = await self.register_node(
                ClinicalEntityType.DIAGNOSIS,
                diag.description,
                {
                    "icd_code": diag.icd_code, 
                    "diagnosed_date": diag.diagnosed_date.isoformat() if diag.diagnosed_date else ""
                }
            )
            await link_to_patient(diag_node, ClinicalRelationshipType.HAS_DIAGNOSIS)

        # 4. Synchronize Medications (SQLAlchemy MedicationOrder -> med.medication.name)
        stmt_med = select(MedicationOrder).filter(MedicationOrder.patient_id == patient_uuid)
        res_med = await self.session.execute(stmt_med)
        meds = res_med.scalars().all()
        for med in meds:
            med_name = med.medication.name if (hasattr(med, "medication") and med.medication) else "Prescribed Medication"
            med_node = await self.register_node(
                ClinicalEntityType.MEDICATION,
                med_name,
                {"dosage": med.dosage, "frequency": med.frequency, "status": med.status}
            )
            await link_to_patient(med_node, ClinicalRelationshipType.HAS_MEDICATION)

        # 5. Synchronize Wearables Telemetry (HeartRate and OxygenSaturation -> value, recorded_at)
        stmt_hr = select(HeartRate).filter(HeartRate.patient_id == patient_uuid).limit(10)
        res_hr = await self.session.execute(stmt_hr)
        vitals_hr = res_hr.scalars().all()
        for hr in vitals_hr:
            vital_node = await self.register_node(
                ClinicalEntityType.VITAL,
                f"Heart Rate: {hr.value} BPM",
                {"value": hr.value, "unit": "BPM", "recorded_at": hr.recorded_at.isoformat()}
            )
            await link_to_patient(vital_node, ClinicalRelationshipType.HAS_VITAL)

        stmt_ox = select(OxygenSaturation).filter(OxygenSaturation.patient_id == patient_uuid).limit(10)
        res_ox = await self.session.execute(stmt_ox)
        vitals_ox = res_ox.scalars().all()
        for ox in vitals_ox:
            vital_node = await self.register_node(
                ClinicalEntityType.VITAL,
                f"SpO2: {ox.value}%",
                {"value": ox.value, "unit": "%", "recorded_at": ox.recorded_at.isoformat()}
            )
            await link_to_patient(vital_node, ClinicalRelationshipType.HAS_VITAL)

        # 6. Synchronize Laboratory Results (LabResult -> value, unit, status, recorded_at)
        stmt_lab = select(LabResult).filter(LabResult.patient_id == patient_uuid).limit(10)
        res_lab = await self.session.execute(stmt_lab)
        labs = res_lab.scalars().all()
        for lab in labs:
            test_name = lab.test.name if (hasattr(lab, "test") and lab.test) else "Laboratory Test"
            lab_node = await self.register_node(
                ClinicalEntityType.LAB_RESULT,
                f"Lab: {test_name} ({lab.value})",
                {
                    "value": lab.value, 
                    "unit": lab.unit, 
                    "flag": lab.status, 
                    "performed_at": lab.recorded_at.isoformat() if lab.recorded_at else ""
                }
            )
            await link_to_patient(lab_node, ClinicalRelationshipType.HAS_LAB_RESULT)

        # 7. Synchronize Clinical Recommendations (Recommendation)
        stmt_rec = select(Recommendation).filter(Recommendation.patient_id == patient_uuid)
        res_rec = await self.session.execute(stmt_rec)
        recs = res_rec.scalars().all()
        for rec in recs:
            rec_node = await self.register_node(
                ClinicalEntityType.RECOMMENDATION,
                f"Rec: {rec.priority} Priority",
                {"priority": rec.priority, "rationale": rec.clinical_rationale}
            )
            await link_to_patient(rec_node, ClinicalRelationshipType.HAS_RECOMMENDATION)

        # 8. Synchronize Timeline Events (PatientEvent) & chronological FOLLOWED_BY links
        stmt_ev = select(PatientEvent).filter(PatientEvent.patient_id == patient_uuid).order_by(PatientEvent.created_at.asc())
        res_ev = await self.session.execute(stmt_ev)
        events = res_ev.scalars().all()
        
        event_nodes = []
        for ev in events:
            ev_type_name = ev.event_type.name if (hasattr(ev, "event_type") and ev.event_type) else "CLINICAL_EVENT"
            severity_name = ev.severity.name if (hasattr(ev, "severity") and ev.severity) else "INFO"
            desc = ev.payload.get("description") if (ev.payload and isinstance(ev.payload, dict)) else "Clinical event logged"
            
            ev_node = await self.register_node(
                ClinicalEntityType.CLINICAL_EVENT,
                ev_type_name,
                {
                    "description": desc, 
                    "severity": severity_name, 
                    "recorded_at": ev.created_at.isoformat() if ev.created_at else ""
                }
            )
            await link_to_patient(ev_node, ClinicalRelationshipType.HAS_EVENT)
            event_nodes.append(ev_node)

        # Connect chronological event milestones
        for idx in range(len(event_nodes) - 1):
            edge = await self.register_edge(
                event_nodes[idx].id,
                event_nodes[idx + 1].id,
                ClinicalRelationshipType.FOLLOWED_BY,
                weight=1.0
            )
            synced_edges.append(edge)

        return synced_nodes, synced_edges
