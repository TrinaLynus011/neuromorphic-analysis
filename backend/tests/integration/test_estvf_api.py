import pytest
from uuid import uuid4
from app.repositories.estvf_repo import EstvfRepository

@pytest.mark.asyncio
async def test_estvf_api_flow(client, db_session):
    pred_id = f"PRED-INTEG-{uuid4()}"
    attributions = {"heart_rate": 0.45, "oxygen_saturation": -0.35, "temperature": 0.05}

    # Setup: Pre-register an explanation via repository directly so the GET APIs have data
    repo = EstvfRepository(db_session)
    explanation = await repo.save_explanation_registry(
        prediction_id=pred_id,
        explanation_method="SHAP",
        explanation_data=attributions,
        version="1.0.0"
    )
    # Commit setup
    await db_session.commit()

    # 1. POST /api/v1/explainability/validate
    response = await client.post("/api/v1/explainability/validate", json={"prediction_id": pred_id})
    assert response.status_code == 201
    val_data = response.json()
    assert val_data["composite_trust_score"] > 80.0
    assert "quality_metrics" in val_data

    # 2. GET /api/v1/explainability/quality
    response = await client.get(f"/api/v1/explainability/quality?prediction_id={pred_id}")
    assert response.status_code == 200
    quality_data = response.json()
    assert "completeness_score" in quality_data
    assert "simplicity_score" in quality_data

    # 3. POST /api/v1/explainability/feedback (Submit clinician survey)
    feedback_payload = {
        "explanation_id": str(explanation.id),
        "clinician_id": "CLINICIAN-INTEG-11",
        "rating": 4.8,
        "decision_confidence": 0.95,
        "cognitive_load": 1.5,
        "reading_time": 9.2,
        "feedback_text": "Excellent explanation precision."
    }
    response = await client.post("/api/v1/explainability/feedback", json=feedback_payload)
    assert response.status_code == 201
    fb_data = response.json()
    assert fb_data["status"] == "success"
    assert fb_data["rating"] == 4.8

    # 4. GET /api/v1/explainability/trust
    response = await client.get("/api/v1/explainability/trust")
    assert response.status_code == 200
    trust_data = response.json()
    assert "aggregate_ai_trust_index" in trust_data
    assert trust_data["status"] == "COMPLIANT"

    # 5. GET /api/v1/explainability/report
    response = await client.get(f"/api/v1/explainability/report?prediction_id={pred_id}")
    assert response.status_code == 200
    report_data = response.json()
    assert "EXPLAINABILITY SCIENCE & TRUST VALIDATION REPORT" in report_data["report_summary"]
    assert "validation_details" in report_data

    # 6. GET /api/v1/explainability/science
    response = await client.get(f"/api/v1/explainability/science?prediction_id={pred_id}")
    assert response.status_code == 200
    science_data = response.json()
    assert science_data["method"] == "SHAP"
    assert "heart_rate" in science_data["feature_attributions"]
