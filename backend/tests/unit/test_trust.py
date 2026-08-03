import pytest
from uuid import uuid4
from datetime import datetime, timezone, timedelta

from app.database.models.clinical import Patient
from app.database.models.prediction import PredictionModel
from app.repositories.trust_repo import TrustRepository
from app.services.trust_policy_engine import TrustPolicyEngine
from app.services.trust_privacy_engine import TrustPrivacyEngine
from app.services.trust_governance_manager import TrustGovernanceManager
from app.services.trust_safety_manager import TrustSafetyManager
from app.services.trust_compliance_manager import TrustComplianceManager
from app.services.trust_score_engine import TrustScoreEngine
from app.services.trust_interop import TrustInteropService
from app.services.trust_service import TrustService

def test_trust_policy_engine_validation():
    repo = None
    engine = TrustPolicyEngine(repo)

    # 1. Device Trust
    assert engine.validate_device_trust("SN-SAFE-123", 75.0) is True
    assert engine.validate_device_trust("SN-RISK-999", 50.0) is False
    assert engine.validate_device_trust("MAL-DEV-001", 90.0) is False # Blacklisted prefix

    # 2. Microservice Authorization
    assert engine.authorize_microservice("edge_runtime", "clinical_intelligence", "sync") is True
    assert engine.authorize_microservice("digital_twin", "edge_runtime", "pull") is False


def test_trust_privacy_anonymization_and_minimization():
    repo = None
    privacy = TrustPrivacyEngine(repo)

    # 1. Pseudonymization
    hashed = privacy.pseudonymize_identifier("123-45-6789")
    assert len(hashed) == 64 # SHA-256 output

    # 2. Data Minimization
    minim = privacy.apply_data_minimization({"id": "p1", "name": "Alice", "age": 30}, ["id", "age"])
    assert "name" not in minim
    assert minim["age"] == 30

    # 3. Anonymization
    anon = privacy.anonymize_patient_record({"name": "Robert", "age": 45, "ssn": "999-99-9999"})
    assert anon["name"] == "[REDACTED]"
    assert anon["age"] == "40-49"
    assert "ssn" not in anon


def test_trust_ai_safety_checks():
    safety = TrustSafetyManager()

    # 1. Out of Distribution Detection
    is_ood, msg = safety.detect_ood({"heart_rate": 240.0})
    assert is_ood is True
    assert "Exceeds clinical thresholds" in msg

    is_ood_normal, _ = safety.detect_ood({"heart_rate": 72.0, "oxygen_saturation": 98.0, "temperature": 36.5})
    assert is_ood_normal is False

    # 2. Adversarial Noise Checking
    is_adv, _ = safety.detect_adversarial_noise({"heart_rate": 78.1928491829})
    assert is_adv is True

    is_adv_normal, _ = safety.detect_adversarial_noise({"heart_rate": 78.2})
    assert is_adv_normal is False

    # 3. Recommendation Contraindication checking
    warnings = safety.verify_recommendation_safety(
        contraindications=["Beta-Blocker", "NSAID"],
        actions=["Administer Beta-Blocker daily", "Schedule follow-up visit"]
    )
    assert len(warnings) == 1
    assert "contraindicated" in warnings[0]


def test_trust_interoperability_mapping():
    interop = TrustInteropService()
    pat_id = uuid4()

    # 1. FHIR Patient mapping
    fhir_pat = interop.export_to_fhir_patient({
        "id": pat_id,
        "name": "Jane Doe",
        "gender": "Female",
        "date_of_birth": datetime(1995, 8, 8).date(),
        "patient_id": "MRN-1122"
    })
    assert fhir_pat["resourceType"] == "Patient"
    assert fhir_pat["id"] == str(pat_id)
    assert fhir_pat["gender"] == "female"

    # 2. FHIR Observation mapping
    fhir_obs = interop.export_to_fhir_observation(pat_id, "heart_rate", 92.0, "bpm")
    assert fhir_obs["resourceType"] == "Observation"
    assert fhir_obs["subject"]["reference"] == fhir_obs["subject"]["reference"]
    assert fhir_obs["valueQuantity"]["value"] == 92.0

    # 3. HL7 ORU Generation
    hl7_msg = interop.export_to_hl7_oru("MRN-1122", "Jane Doe", "heart_rate", 92.0)
    assert "PID|1||MRN-1122||JANE DOE" in hl7_msg
    assert "OBX|1|NM|8867-4^HEART_RATE^LN||92.0" in hl7_msg


@pytest.mark.asyncio
async def test_trust_db_governance_and_scoring(db_session):
    # Seed model
    model = PredictionModel(
        id=uuid4(),
        name="trust_test_model",
        version="2.0.0",
        architecture_type="classical",
        is_active=True
    )
    db_session.add(model)
    await db_session.flush()

    # Setup repo and managers
    repo = TrustRepository(db_session)
    gov_mgr = TrustGovernanceManager(repo)
    compliance_mgr = TrustComplianceManager(repo)
    score_engine = TrustScoreEngine(repo, compliance_mgr)

    # 1. Compliance Seeding
    await compliance_mgr.initialize_default_mappings()
    readiness = await compliance_mgr.assess_regulatory_readiness()
    assert readiness["overall_compliance_score"] == 100.0
    assert len(readiness["control_mappings"]) > 0

    # 2. Model Governance Log approvals
    sub_log = await gov_mgr.submit_model_for_review(model.id, "Dr. Banner", "V2_DATASET")
    assert sub_log.action == "VALIDATION"
    assert sub_log.status == "PENDING"

    app_log = await gov_mgr.approve_model_deployment(model.id, "Dr. Banner")
    assert app_log.action == "APPROVAL"
    assert app_log.status == "SUCCESS"

    # Fetch History
    hist = await gov_mgr.get_model_governance_history(model.id)
    assert len(hist) == 2

    # 3. Trust Score Engine
    metrics = await score_engine.compute_and_persist_trust_metrics(
        recent_drift_score=0.02,
        recent_prediction_confidence=0.95,
        missing_data_pct=0.04,
        adversarial_events_count=0
    )
    assert metrics.overall_trust_score > 90.0
    assert metrics.security_score == 100.0
    assert metrics.stability_score == 98.0
