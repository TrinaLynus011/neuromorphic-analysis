import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.database.models import Patient
from app.database.models.prediction import PredictionModel, RiskPrediction
from app.database.models.recommendation import ClinicalRule, Recommendation, RecommendationAction, RecommendationHistory
from app.repositories.recommendation_repo import RecommendationRepository
from app.services.clinical_decision_service import ClinicalDecisionService
from app.services.intervention_simulator import InterventionSimulator
from app.services.recommendation_version_manager import RecommendationVersionManager

@pytest.fixture
async def setup_test_patient_and_model(db_session):
    # 1. Create a patient
    patient = Patient(
        id=uuid4(),
        patient_id="PAT-UNIT-1",
        name="Bob Smith",
        age=60,
        gender="Male",
        date_of_birth=datetime(1966, 3, 10).date()
    )
    db_session.add(patient)
    await db_session.flush()

    # 2. Create an active prediction model
    model = PredictionModel(
        name="test_readmission_model",
        version="1.1.0",
        architecture_type="logistic_regression",
        is_active=True
    )
    db_session.add(model)
    await db_session.flush()

    # 3. Create a risk prediction for patient
    prediction = RiskPrediction(
        patient_id=patient.id,
        model_id=model.id,
        risk_score=0.75,
        classification="HIGH",
        generated_at=datetime.now(timezone.utc)
    )
    db_session.add(prediction)
    await db_session.flush()
    await db_session.commit()

    return patient, model, prediction

@pytest.mark.asyncio
async def test_recommendation_repo_operations(db_session, setup_test_patient_and_model):
    patient, model, prediction = setup_test_patient_and_model
    repo = RecommendationRepository(db_session)

    # 1. Save and retrieve a clinical rule
    rule = ClinicalRule(
        name="Severe Hypotension",
        description="Triggered when BP is critically low",
        rule_type="VITALS",
        condition_json={"vital_name": "blood_pressure_systolic", "operator": "lt", "value": 90.0},
        proposed_actions=[{"action_type": "EMERGENCY_ESCALATION", "description": "Escalate to emergency care."}]
    )
    saved_rule = await repo.save_rule(rule)
    assert saved_rule.id is not None

    active_rules = await repo.get_active_rules()
    assert len(active_rules) >= 1
    assert active_rules[0].name == "Severe Hypotension"

    # 2. Save a recommendation and actions
    rec = Recommendation(
        patient_id=patient.id,
        prediction_id=prediction.id,
        risk_level_trigger="HIGH",
        status="pending"
    )
    await repo.save(rec)
    
    act = RecommendationAction(
        recommendation_id=rec.id,
        action_type="HOME_VISIT",
        description="Send home visit nurse.",
        confidence_score=0.85
    )
    await repo.save_action(act)

    active_recs = await repo.get_active_recommendations(patient.id)
    assert len(active_recs) == 1
    assert active_recs[0].status == "pending"
    assert len(active_recs[0].actions) == 1
    assert active_recs[0].actions[0].action_type == "HOME_VISIT"

@pytest.mark.asyncio
async def test_clinical_decision_service_logic(db_session, setup_test_patient_and_model):
    patient, model, prediction = setup_test_patient_and_model
    service = ClinicalDecisionService(db_session)

    # Generate recommendations for patient (triggered by high risk score)
    recs = await service.generate_recommendations(patient.id)
    assert recs is not None
    assert recs.priority_score > 50.0
    assert recs.urgency == "HIGH"
    
    history = await service.get_patient_history(patient.id)
    assert len(history) >= 1

    # Clinician review: Approve recommendation
    reviewed_rec = await service.process_recommendation_review(
        recommendation_id=recs.id,
        status="approved",
        clinical_notes="Approved for home visit dispatcher."
    )
    assert reviewed_rec.status == "approved"
    assert reviewed_rec.clinical_notes == "Approved for home visit dispatcher."

    # Clinician review: Complete recommendation
    completed_rec = await service.process_recommendation_review(
        recommendation_id=recs.id,
        status="completed",
        clinical_notes="Intervention successful."
    )
    assert completed_rec.status == "completed"
    
    outcomes = await service.get_patient_outcomes(patient.id)
    assert len(outcomes) >= 1
    assert outcomes[0].outcome_status == "improved"

@pytest.mark.asyncio
async def test_intervention_simulator(db_session, setup_test_patient_and_model):
    patient, model, prediction = setup_test_patient_and_model
    simulator = InterventionSimulator(db_session)

    # Run simulation overlaying vital stabilization
    sim_res = await simulator.simulate_intervention(
        patient_id=patient.id,
        simulated_improvements={"vitals_stabilized": True}
    )
    assert sim_res["patient_id"] == str(patient.id)
    assert sim_res["original_risk_score"] > 0.0
    assert sim_res["simulated_risk_score"] > 0.0
    assert "risk_reduction" in sim_res

@pytest.mark.asyncio
async def test_recommendation_version_manager(db_session, setup_test_patient_and_model):
    patient, model, prediction = setup_test_patient_and_model
    version_manager = RecommendationVersionManager(db_session)

    versions = await version_manager.get_active_system_versions()
    assert versions["recommendation_version"] == "1.0.0"
    assert versions["prediction_version"] == "1.1.0"
    assert versions["explanation_version"] == "1.0.0"
