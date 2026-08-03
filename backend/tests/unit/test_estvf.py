import pytest
from uuid import uuid4

from app.services.estvf_science import EstvfScienceEngine
from app.services.estvf_analytics import EstvfTrustAnalytics
from app.services.estvf_service import EstvfService
from app.repositories.estvf_repo import EstvfRepository

def test_estvf_science_quality():
    engine = EstvfScienceEngine()

    attributions = {
        "heart_rate": 0.45,
        "oxygen_saturation": -0.35,
        "temperature": 0.05,
        "systolic_bp": 0.15
    }

    # 1. Quality evaluations
    quality = engine.evaluate_explanation_quality(attributions, prediction_score=0.85)
    assert quality["completeness"] > 0.0
    assert 0.0 <= quality["simplicity"] <= 1.0
    assert quality["fidelity"] == 0.96

    # 2. Cosine stability
    attributions_prev = {
        "heart_rate": 0.43,
        "oxygen_saturation": -0.32,
        "temperature": 0.05,
        "systolic_bp": 0.16
    }
    stability = engine.evaluate_temporal_stability(attributions, attributions_prev)
    assert stability["stability"] > 0.9
    assert stability["temporal_drift"] < 0.1


def test_estvf_ckg_validation():
    engine = EstvfScienceEngine()
    attributions = {
        "heart_rate": 0.45,
        "oxygen_saturation": -0.35,
        "temperature": 0.05
    }

    # Match heart_rate and oxygen_saturation
    ontology = [
        {"source": "heart_rate", "target": "tachycardia"},
        {"source": "oxygen_saturation", "target": "hypoxia"},
        {"source": "glucose", "target": "diabetes"}
    ]

    res = engine.validate_against_knowledge_graph(attributions, ontology)
    # Top 3 features are heart_rate, oxygen_saturation, temperature.
    # heart_rate matches target node, oxygen_saturation matches target node, temperature does not.
    # Expected match ratio = 2/3 = ~0.666
    assert pytest.approx(res["semantic_consistency_score"], 0.1) == 0.666


def test_estvf_digital_twin_validation():
    engine = EstvfScienceEngine()
    attributions = {
        "heart_rate": 0.45, # positive risk attribution
        "oxygen_saturation": -0.35 # negative risk attribution
    }

    # Trajectories
    trajectories = {
        "heart_rate": [72.0, 75.0, 80.0], # upward trend (trend > 0), positive weight (weight > 0) -> match
        "oxygen_saturation": [98.0, 96.0, 94.0] # downward trend (trend < 0), negative weight (weight < 0) -> match
    }

    res = engine.validate_against_digital_twin(attributions, trajectories)
    assert res["trajectory_alignment_score"] == 1.0
    assert res["status"] == "COMPLIANT"


def test_estvf_trust_analytics():
    analytics = EstvfTrustAnalytics()

    # 1. Cohen's Kappa (Agreement)
    ratings_c1 = [1, 1, 0, 1, 0, 1, 1, 0, 1, 1]
    ratings_c2 = [1, 0, 0, 1, 0, 1, 1, 1, 1, 1]

    kappa = analytics.calculate_cohens_kappa(ratings_c1, ratings_c2)
    assert -1.0 <= kappa <= 1.0

    # 2. Composite trust index
    trust_index = analytics.compute_composite_trust_score(
        avg_clinician_rating=4.5,
        explanation_fidelity=0.96,
        semantic_consistency=0.88,
        security_coverage=100.0,
        compliance_rating=100.0
    )
    assert 80.0 <= trust_index <= 100.0


@pytest.mark.asyncio
async def test_estvf_database_flow(db_session):
    repo = EstvfRepository(db_session)
    service = EstvfService(repo)

    pred_id = f"PRED-{uuid4()}"
    attributions = {"heart_rate": 0.45, "oxygen_saturation": -0.35}

    # 1. Register explanation
    explanation = await service.register_shap_explanation(pred_id, attributions)
    assert explanation.prediction_id == pred_id

    # 2. Submit clinician survey
    feedback = await service.log_clinician_feedback(
        explanation_id=explanation.id,
        clinician_id="CLINICIAN-007",
        rating=4.5,
        confidence=0.92,
        cognitive_load=2.0,
        reading_time=12.5,
        feedback_text="Very interpretable."
    )
    assert feedback.clinician_id == "CLINICIAN-007"

    # 3. Validate
    val_res = await service.validate_explanation(pred_id)
    assert val_res["composite_trust_score"] > 80.0

    # Verify metrics saved
    metrics = await repo.get_metrics_by_explanation(explanation.id)
    assert len(metrics) > 0
    assert metrics[0].completeness > 0.0
