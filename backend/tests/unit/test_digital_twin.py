import pytest
from uuid import uuid4
from datetime import datetime, timezone

from app.database.models.clinical import Patient
from app.database.models.vitals import HeartRate, OxygenSaturation
from app.database.models.medication import Medication, MedicationOrder, MedicationAdherence
from app.database.models.digital_twin import DigitalTwin, TwinState, TwinSnapshot, TwinHistory, TwinForecast, TwinSimulation
from app.services.digital_twin_service import DigitalTwinService
from app.services.twin_synchronization import TwinSynchronizationEngine
from app.services.twin_simulation import TwinSimulationEngine
from app.services.twin_forecasting import TwinForecastingEngine

@pytest.mark.asyncio
async def test_twin_lifecycle_and_snapshots(db_session):
    # 1. Setup Patient
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-TWIN-TEST",
        name="Clara Oswald",
        age=28,
        gender="Female",
        date_of_birth=datetime(1998, 1, 1).date()
    )
    db_session.add(patient)
    await db_session.flush()

    service = DigitalTwinService(session=db_session)

    # 2. Test create_twin
    twin = await service.create_twin(pat_id)
    assert twin.id is not None
    assert twin.patient_id == pat_id
    assert twin.status == "ACTIVE"
    assert twin.version == 1

    # 3. Save initial mock state variables
    state = TwinState(
        id=uuid4(),
        twin_id=twin.id,
        state_variables={"systolic_bp": 120, "heart_rate": 72},
        physiological_stability=1.0,
        medication_adherence=1.0,
        clinical_confidence=1.0
    )
    await service.repo.save_state(state)

    # 4. Create snapshot
    snapshot = await service.create_snapshot(pat_id, "baseline_backup")
    assert snapshot.id is not None
    assert snapshot.snapshot_name == "baseline_backup"
    assert snapshot.state_variables == {"systolic_bp": 120, "heart_rate": 72}

    # 5. Modify active state
    modified_state = TwinState(
        id=uuid4(),
        twin_id=twin.id,
        state_variables={"systolic_bp": 160, "heart_rate": 110},  # hypertensive crisis simulation
        physiological_stability=0.2,
        medication_adherence=0.4,
        clinical_confidence=0.9
    )
    await service.repo.save_state(modified_state)

    # Confirm latest state is modified
    latest = await service.repo.get_latest_state(twin.id)
    assert latest.state_variables["systolic_bp"] == 160

    # 6. Rollback to snapshot
    rolled_back = await service.rollback_to_snapshot(pat_id, "baseline_backup")
    assert rolled_back.state_variables["systolic_bp"] == 120
    assert twin.version == 2


@pytest.mark.asyncio
async def test_twin_synchronization_engine(db_session):
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-SYNC-TEST",
        name="Martha Jones",
        age=32,
        gender="Female",
        date_of_birth=datetime(1994, 2, 2).date()
    )
    db_session.add(patient)

    # Add Wearable readings (tachycardia)
    hr = HeartRate(
        id=uuid4(),
        patient_id=pat_id,
        value=118.0,
        recorded_at=datetime.now(timezone.utc)
    )
    db_session.add(hr)

    # Add Medication Order & Adherence logs
    med = Medication(id=uuid4(), ndc_code="NDC-901", name="Metformin 500mg")
    db_session.add(med)
    await db_session.flush()

    med_order = MedicationOrder(
        id=uuid4(),
        patient_id=pat_id,
        medication_id=med.id,
        start_date=datetime.now(timezone.utc),
        dosage="500mg",
        frequency="Daily"
    )
    db_session.add(med_order)
    await db_session.flush()

    adh = MedicationAdherence(
        id=uuid4(),
        order_id=med_order.id,
        patient_id=pat_id,
        adherence_rate=1.0,
        measured_date=datetime.now(timezone.utc)
    )
    db_session.add(adh)
    await db_session.flush()

    # Sync
    engine = TwinSynchronizationEngine(session=db_session)
    state, log = await engine.synchronize(pat_id)

    assert state.physiological_stability < 1.0  # due to abnormal HR 118
    assert state.medication_adherence == 1.0  # since 1/1 doses were taken
    assert log.sync_status == "SUCCESS"
    assert any("Metformin" in m for m in state.state_variables["medications"])


@pytest.mark.asyncio
async def test_twin_simulation_sandbox(db_session):
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-SIM-TEST",
        name="Rory Williams",
        age=31,
        gender="Male",
        date_of_birth=datetime(1995, 3, 3).date()
    )
    db_session.add(patient)
    await db_session.flush()

    # Sync to initialize state
    sync_engine = TwinSynchronizationEngine(session=db_session)
    await sync_engine.synchronize(pat_id)

    # Run simulation
    sim_engine = TwinSimulationEngine(session=db_session)
    
    # 1. Simulate Medication Adherence
    sim_adh = await sim_engine.simulate_intervention(
        pat_id,
        "MEDICATION_ADHERENCE",
        {"medication_adherence": 1.0}
    )
    assert sim_adh.simulated_risk <= sim_adh.baseline_risk
    assert sim_adh.risk_reduction >= 0.0

    # 2. Simulate Missed Medication
    sim_miss = await sim_engine.simulate_intervention(
        pat_id,
        "MISSED_MEDICATION",
        {}
    )
    assert sim_miss.simulated_risk > sim_miss.baseline_risk


@pytest.mark.asyncio
async def test_twin_trajectory_forecasting(db_session):
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-FORE-TEST",
        name="Amy Pond",
        age=30,
        gender="Female",
        date_of_birth=datetime(1996, 4, 4).date()
    )
    db_session.add(patient)
    await db_session.flush()

    sync_engine = TwinSynchronizationEngine(session=db_session)
    await sync_engine.synchronize(pat_id)

    fore_engine = TwinForecastingEngine(session=db_session)
    forecast = await fore_engine.generate_forecast(pat_id, horizon_days=30)

    assert forecast.horizon_days == 30
    assert len(forecast.forecasted_trajectory) == 30
    assert forecast.confidence_upper > forecast.confidence_lower


@pytest.mark.asyncio
async def test_twin_comparisons(db_session):
    # Patient A
    pat_a_id = uuid4()
    pat_a = Patient(id=pat_a_id, patient_id="PT-COMP-A", name="David Tennant", age=50, gender="Male", date_of_birth=datetime(1971, 4, 18).date())
    db_session.add(pat_a)

    # Patient B
    pat_b_id = uuid4()
    pat_b = Patient(id=pat_b_id, patient_id="PT-COMP-B", name="Matt Smith", age=38, gender="Male", date_of_birth=datetime(1982, 10, 28).date())
    db_session.add(pat_b)

    await db_session.flush()

    # Sync both
    sync_engine = TwinSynchronizationEngine(session=db_session)
    await sync_engine.synchronize(pat_a_id)
    await sync_engine.synchronize(pat_b_id)

    # Compare
    service = DigitalTwinService(session=db_session)
    comparison = await service.compare_twins(pat_a_id, pat_b_id)

    assert comparison["patient_id_a"] == str(pat_a_id)
    assert comparison["patient_id_b"] == str(pat_b_id)
    assert "jaccard_similarity" in comparison
