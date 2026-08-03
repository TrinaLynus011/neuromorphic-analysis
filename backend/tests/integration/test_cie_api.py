import pytest
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy.future import select

from app.main import app
from app.dependencies.auth_deps import get_current_user
from app.database.models import Patient, User, Role, Permission
from app.database.models.prediction import PredictionModel

@pytest.fixture
async def setup_test_auth_and_patient(db_session):
    """Prepopulates test database with a user, role, permissions, and a patient."""
    # 1. Create permission
    perm_read = Permission(name="read_patient")
    perm_write = Permission(name="write_vitals")
    db_session.add_all([perm_read, perm_write])
    await db_session.flush()

    # 2. Create role
    role = Role(name="Clinician", permissions=[perm_read, perm_write])
    db_session.add(role)
    await db_session.flush()

    # 3. Create user
    user = User(
        email="doctor@neucare.org",
        hashed_password="dummy_hashed_password",
        name="Dr. John Doe",
        is_active=True,
        roles=[role]
    )
    db_session.add(user)
    await db_session.flush()

    # 4. Create patient
    patient = Patient(
        id=uuid4(),
        patient_id="PAT-E2E-1",
        name="Alice Henderson",
        age=45,
        gender="Female",
        date_of_birth=datetime(1981, 6, 15).date()
    )
    db_session.add(patient)
    await db_session.flush()
    await db_session.commit()

    return user, patient

@pytest.mark.asyncio
async def test_clinical_intelligence_api_flow(client, setup_test_auth_and_patient, db_session):
    test_user, test_patient = setup_test_auth_and_patient

    # Override authentication dependency to return our database user
    async def mock_get_current_user():
        return test_user

    app.dependency_overrides[get_current_user] = mock_get_current_user

    # 1. Test POST /train
    train_payload = {
        "experiment_name": "readmission_validation",
        "architecture_type": "logistic_regression",
        "hyperparameters": {"C": 0.5},
        "version": "1.0.0"
    }
    response = await client.post("/api/v1/clinical-intelligence/train", json=train_payload)
    assert response.status_code == 201
    train_data = response.json()
    assert "model_id" in train_data
    assert "metrics" in train_data
    model_id = train_data["model_id"]

    # 2. Test GET /models
    response = await client.get("/api/v1/clinical-intelligence/models")
    assert response.status_code == 200
    models = response.json()
    assert len(models) >= 1
    assert any(m["id"] == model_id for m in models)

    # Activate the model so inference is run with this model
    # Wait, the training pipeline auto registers the model as inactive by default.
    # In version manager / inference engine, it gets the active model or auto-activates if none is active.
    
    # 3. Test GET /models/{id}
    response = await client.get(f"/api/v1/clinical-intelligence/models/{model_id}")
    assert response.status_code == 200
    assert response.json()["id"] == model_id

    # 4. Test POST /predict
    predict_payload = {
        "patient_id": str(test_patient.id),
        "model_id": model_id
    }
    response = await client.post("/api/v1/clinical-intelligence/predict", json=predict_payload)
    assert response.status_code == 200
    pred_data = response.json()
    assert pred_data["patient_id"] == str(test_patient.id)
    assert "risk_score" in pred_data
    assert "classification" in pred_data

    # 5. Test POST /predict/batch
    batch_payload = {
        "patient_ids": [str(test_patient.id)],
        "model_id": model_id
    }
    response = await client.post("/api/v1/clinical-intelligence/predict/batch", json=batch_payload)
    assert response.status_code == 200
    batch_data = response.json()
    assert len(batch_data) == 1
    assert batch_data[0]["patient_id"] == str(test_patient.id)

    # 6. Test GET /history/{patient_id}
    response = await client.get(f"/api/v1/clinical-intelligence/history/{test_patient.id}")
    assert response.status_code == 200
    history_data = response.json()
    assert len(history_data) >= 1
    assert "risk_score" in history_data[0]

    # 7. Test GET /risk/{patient_id}
    response = await client.get(f"/api/v1/clinical-intelligence/risk/{test_patient.id}")
    assert response.status_code == 200
    risk_data = response.json()
    assert risk_data["patient_id"] == str(test_patient.id)
    assert "trend" in risk_data

    # 8. Test GET /risk/timeline/{patient_id}
    response = await client.get(f"/api/v1/clinical-intelligence/risk/timeline/{test_patient.id}")
    assert response.status_code == 200
    timeline_data = response.json()
    assert timeline_data["patient_id"] == str(test_patient.id)
    assert "timeline" in timeline_data

    # Clear dependency overrides
    app.dependency_overrides.clear()
