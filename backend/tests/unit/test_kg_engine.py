import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.core.ontology import OntologyRegistry, ClinicalEntityType, ClinicalRelationshipType
from app.repositories.graph_repository import GraphRepositoryFactory, SQLAlchemyGraphRepository
from app.database.models.future_modules import KnowledgeGraphNode, KnowledgeGraphEdge
from app.database.models.clinical import Patient
from app.database.models.history import Diagnosis
from app.database.models.medication import MedicationOrder
from app.database.models.vitals import HeartRate
from app.database.models.events import EventType, EventSeverity, EventSource, PatientEvent
from app.services.graph_service import GraphService
from app.services.clinical_reasoning import ClinicalReasoningEngine
from app.services.graph_analytics import GraphAnalyticsEngine

def test_ontology_validation():
    # 1. Test Node type validation
    assert OntologyRegistry.validate_node("PATIENT") is True
    assert OntologyRegistry.validate_node("DISEASE") is True
    assert OntologyRegistry.validate_node("INVALID_TYPE") is False

    # 2. Test Relationship type validation
    assert OntologyRegistry.validate_relationship("HAS_DIAGNOSIS") is True
    assert OntologyRegistry.validate_relationship("CONTRAINDICATES") is True
    assert OntologyRegistry.validate_relationship("INVALID_REL") is False

    # 3. Test Triple constraint validation
    assert OntologyRegistry.validate_triple("PATIENT", "HAS_DIAGNOSIS", "DIAGNOSIS") is True
    assert OntologyRegistry.validate_triple("DISEASE", "CAUSES", "SYMPTOM") is True
    assert OntologyRegistry.validate_triple("DISEASE", "HAS_VITAL", "VITAL") is False


@pytest.mark.asyncio
async def test_graph_repository_crud(db_session):
    repo = SQLAlchemyGraphRepository(session=db_session)
    
    # 1. Add nodes
    n1 = await repo.add_node("PATIENT", "Test Patient", {"age": 55})
    n2 = await repo.add_node("DIAGNOSIS", "Type 2 Diabetes", {"icd_code": "E11"})
    
    assert n1.id is not None
    assert n1.node_type == "PATIENT"
    assert n1.name == "Test Patient"
    assert n1.properties == {"age": 55}
    
    assert n2.id is not None
    assert n2.node_type == "DIAGNOSIS"
    assert n2.name == "Type 2 Diabetes"

    # 2. Add edge
    edge = await repo.add_edge(n1.id, n2.id, "HAS_DIAGNOSIS", 1.0)
    assert edge.id is not None
    assert edge.source_node_id == n1.id
    assert edge.target_node_id == n2.id
    assert edge.edge_type == "HAS_DIAGNOSIS"
    assert edge.weight == 1.0

    # 3. Retrieve relationships
    rels = await repo.get_relationships(n1.id)
    assert len(rels) == 1
    src, e, tgt = rels[0]
    assert src.id == n1.id
    assert tgt.id == n2.id
    assert e.id == edge.id

    # 4. Search nodes
    found = await repo.search_nodes("Diabetes")
    assert len(found) == 1
    assert found[0].name == "Type 2 Diabetes"


@pytest.mark.asyncio
async def test_graph_shortest_path(db_session):
    repo = SQLAlchemyGraphRepository(session=db_session)
    
    # Create chain: Patient -> Vital -> Disease -> Medication
    n_pat = await repo.add_node("PATIENT", "Bob Alice", {})
    n_vital = await repo.add_node("VITAL", "BP Reading", {"value": 150})
    n_disease = await repo.add_node("DISEASE", "Hypertension", {})
    n_med = await repo.add_node("MEDICATION", "Lisinopril", {})
    
    await repo.add_edge(n_pat.id, n_vital.id, "HAS_VITAL")
    await repo.add_edge(n_vital.id, n_disease.id, "INDICATES")
    await repo.add_edge(n_med.id, n_disease.id, "IMPROVES")
    
    # Shortest path: Patient to Disease
    path_nodes, path_edges = await repo.find_shortest_path(n_pat.id, n_disease.id)
    assert len(path_nodes) == 3  # Patient, BP Reading, Hypertension
    assert len(path_edges) == 2
    assert path_nodes[0].id == n_pat.id
    assert path_nodes[1].id == n_vital.id
    assert path_nodes[2].id == n_disease.id


@pytest.mark.asyncio
async def test_graph_service_sync(db_session):
    # Setup mock patient record
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-TEST-KG",
        name="Clinical Test Patient",
        age=67,
        gender="Female",
        date_of_birth=datetime(1959, 1, 1).date(),
        is_deleted=False
    )
    db_session.add(patient)
    
    # Add clinical telemetry
    hr = HeartRate(
        id=uuid4(),
        patient_id=pat_id,
        value=115.0,  # Abnormal HR (tachycardia)
        recorded_at=datetime.now(timezone.utc)
    )
    db_session.add(hr)
    
    # Add diagnoses
    diag = Diagnosis(
        id=uuid4(),
        patient_id=pat_id,
        description="Congestive Heart Failure",
        icd_code="I50.9",
        diagnosed_date=datetime.now(timezone.utc).date()
    )
    db_session.add(diag)

    # Seed event metadata
    ev_type_disc = EventType(id=uuid4(), name="DISCHARGE", description="Encounter discharge")
    ev_type_alarm = EventType(id=uuid4(), name="VITAL_ALARM", description="Wearable alert")
    ev_sev_low = EventSeverity(id=uuid4(), name="LOW", level=1)
    ev_sev_high = EventSeverity(id=uuid4(), name="HIGH", level=4)
    ev_src = EventSource(id=uuid4(), name="EHR_SYSTEM", description="System log")
    db_session.add_all([ev_type_disc, ev_type_alarm, ev_sev_low, ev_sev_high, ev_src])
    await db_session.flush()
    
    # Add timeline events
    ev1 = PatientEvent(
        id=uuid4(),
        patient_id=pat_id,
        event_type_id=ev_type_disc.id,
        severity_id=ev_sev_low.id,
        source_id=ev_src.id,
        payload={"description": "Patient discharged home."},
        created_at=datetime(2026, 7, 10, 10, 0, tzinfo=timezone.utc)
    )
    db_session.add(ev1)
    
    ev2 = PatientEvent(
        id=uuid4(),
        patient_id=pat_id,
        event_type_id=ev_type_alarm.id,
        severity_id=ev_sev_high.id,
        source_id=ev_src.id,
        payload={"description": "Severe vital tachycardia event."},
        created_at=datetime(2026, 7, 11, 12, 0, tzinfo=timezone.utc)
    )
    db_session.add(ev2)
    
    await db_session.flush()

    # Sync patient
    service = GraphService(session=db_session)
    nodes, edges = await service.sync_patient_graph(pat_id)
    
    # Verify nodes and relationships registered in CKG
    node_types = [n.node_type for n in nodes]
    assert "PATIENT" in node_types
    assert "DIAGNOSIS" in node_types
    assert "VITAL" in node_types
    assert "CLINICAL_EVENT" in node_types
    
    # Verify FOLLOWED_BY chronological connection
    followed_by_edges = [e for e in edges if e.edge_type == "FOLLOWED_BY"]
    assert len(followed_by_edges) == 1


@pytest.mark.asyncio
async def test_reasoning_and_analytics(db_session):
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-REASON-KG",
        name="Sophia Lore",
        age=45,
        gender="Female",
        date_of_birth=datetime(1981, 11, 10).date()
    )
    db_session.add(patient)
    
    # Tachycardia vital
    hr = HeartRate(
        id=uuid4(),
        patient_id=pat_id,
        value=112.0,
        recorded_at=datetime.now(timezone.utc)
    )
    db_session.add(hr)
    await db_session.flush()

    # Sync
    service = GraphService(session=db_session)
    await service.sync_patient_graph(pat_id)
    
    # 1. Run Clinical Reasoning Engine
    engine = ClinicalReasoningEngine(db_session)
    
    patient_node = await engine.repo.get_node_by_name("Sophia Lore", "PATIENT")
    assert patient_node is not None
    
    risks = await engine.discover_risk_factors(patient_node.id)
    assert len(risks) == 1
    assert risks[0]["type"] == "VITAL_ANOMALY"
    assert "112" in risks[0]["description"]

    # 2. Run Graph Analytics
    analytics = GraphAnalyticsEngine(db_session)
    
    centrality = await analytics.compute_degree_centrality()
    assert len(centrality) > 0
    # Top hub should be the patient node which we connected to everything
    assert centrality[0]["node_type"] == "PATIENT"

    pagerank = await analytics.compute_pagerank(iterations=5)
    assert len(pagerank) > 0
    assert str(patient_node.id) in pagerank
