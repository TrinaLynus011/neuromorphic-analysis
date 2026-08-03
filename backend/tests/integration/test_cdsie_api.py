import pytest
from uuid import uuid4, UUID
from datetime import datetime, timezone
from sqlalchemy.future import select

from app.main import app
from app.dependencies.auth_deps import get_current_user
from app.database.models import Patient, User, Role, Permission
from app.database.models.prediction import PredictionModel, RiskPrediction
from app.database.models.recommendation import ClinicalRule, Recommendation

@pytest.fixture
async def setup_test_auth_and_patient_cdsie(db_session):
    # 1. Create permission
    perm_read = Permission(name="read_patient")
    perm_write = Permission(name="write_patient")
    db_session.add_all([perm_read, perm_write])
    await db_session.flush()

    # 2. Create role
    role = Role(name="Clinician", permissions=[perm_read, perm_write])
    db_session.add(role)
    await db_session.flush()

    # 3. Create user
    user = User(
        email="doctor_cdsie@neucare.org",
        hashed_password="dummy_hashed_password",
        name="Dr. Jane CDSIE",
        is_active=True,
        roles=[role]
    )
    db_session.add(user)
    await db_session.flush()

    # 4. Create patient
    patient = Patient(
        id=uuid4(),
        patient_id="PAT-CDSIE-1",
        name="Charlie Henderson",
        age=50,
        gender="Male",
        date_of_birth=datetime(1976, 5, 20).date()
    )
    db_session.add(patient)
    await db_session.flush()

    # 5. Create an active prediction model
    model = PredictionModel(
        name="test_cdsie_model",
        version="1.2.0",
        architecture_type="logistic_regression",
        is_active=True
    )
    db_session.add(model)
    await db_session.flush()

    # 6. Create prediction
    prediction = RiskPrediction(
        patient_id=patient.id,
        model_id=model.id,
        risk_score=0.72,
        classification="HIGH",
        generated_at=datetime.now(timezone.utc)
    )
    db_session.add(prediction)
    await db_session.flush()
    await db_session.commit()

    return user, patient, prediction

@pytest.mark.asyncio
async def test_recommendations_api_flow(client, setup_test_auth_and_patient_cdsie, db_session):
    test_user, test_patient, test_prediction = setup_test_auth_and_patient_cdsie

    # Override authentication
    async def mock_get_current_user():
        return test_user

    app.dependency_overrides[get_current_user] = mock_get_current_user

    # 1. Test POST /recommendations/generate
    response = await client.post(f"/api/v1/recommendations/generate?patient_id={test_patient.id}")
    assert response.status_code == 201
    rec_data = response.json()
    assert rec_data["patient_id"] == str(test_patient.id)
    assert "priority_score" in rec_data
    assert len(rec_data["actions"]) >= 1
    recommendation_id = rec_data["id"]

    # 2. Test GET /recommendations/patient/{patient_id}
    response = await client.get(f"/api/v1/recommendations/patient/{test_patient.id}")
    assert response.status_code == 200
    active_recs = response.json()
    assert len(active_recs) >= 1
    assert active_recs[0]["id"] == recommendation_id

    # 3. Test GET /recommendations/history/{patient_id}
    response = await client.get(f"/api/v1/recommendations/history/{test_patient.id}")
    assert response.status_code == 200
    history_recs = response.json()
    assert len(history_recs) >= 1

    # 4. Test POST /recommendations/review (Approve)
    review_payload = {
        "recommendation_id": recommendation_id,
        "status": "approved",
        "clinical_notes": "Highly recommended for dispatcher nurse."
    }
    response = await client.post("/api/v1/recommendations/review", json=review_payload)
    assert response.status_code == 200
    assert response.json()["status"] == "approved"

    # 5. Test POST /recommendations/simulate
    sim_payload = {
        "patient_id": str(test_patient.id),
        "simulated_improvements": {"vitals_stabilized": True}
    }
    response = await client.post("/api/v1/recommendations/simulate", json=sim_payload)
    assert response.status_code == 200
    sim_data = response.json()
    assert sim_data["patient_id"] == str(test_patient.id)
    assert "risk_reduction" in sim_data

    # 6. Test GET /recommendations/version/active
    response = await client.get("/api/v1/recommendations/version/active")
    assert response.status_code == 200
    versions = response.json()
    assert versions["recommendation_version"] == "1.0.0"
    assert versions["prediction_version"] == "1.2.0"

    # 7. Test GET /recommendations/version/{id} for recommendation_id
    response = await client.get(f"/api/v1/recommendations/version/{recommendation_id}")
    assert response.status_code == 200
    rec_versions = response.json()
    assert rec_versions["recommendation_version"] == "1.0.0"

    # 8. Test POST /recommendations/review (Complete) to log outcome
    complete_payload = {
        "recommendation_id": recommendation_id,
        "status": "completed",
        "clinical_notes": "Completed successfully."
    }
    response = await client.post("/api/v1/recommendations/review", json=complete_payload)
    assert response.status_code == 200

    # 9. Test GET /recommendations/outcomes/{patient_id}
    response = await client.get(f"/api/v1/recommendations/outcomes/{test_patient.id}")
    assert response.status_code == 200
    outcomes = response.json()
    assert len(outcomes) >= 1
    assert outcomes[0]["status"] == "completed"
    assert outcomes[0]["outcome_status"] == "improved"

    # Clear dependency overrides
    app.dependency_overrides.clear()
