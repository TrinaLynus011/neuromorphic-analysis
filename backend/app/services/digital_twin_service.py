import logging
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.digital_twin import DigitalTwin, TwinState, TwinSnapshot, TwinHistory
from app.repositories.twin_repository import TwinRepository
from app.database.models.clinical import Patient
from app.exceptions.clinical_exceptions import PatientNotFoundError

logger = logging.getLogger(__name__)

class DigitalTwinService:
    """
    Coordinates Digital Twin registration, lifecycle, state snapshots, replay, and comparisons.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = TwinRepository(session)

    async def create_twin(self, patient_uuid: UUID) -> DigitalTwin:
        """Initializes a new clinical digital twin registry for a patient."""
        # Confirm patient exists
        stmt = select(Patient).filter(Patient.id == patient_uuid)
        result = await self.session.execute(stmt)
        patient = result.scalars().first()
        if not patient:
            raise PatientNotFoundError(str(patient_uuid))

        # Check if twin already exists
        existing = await self.repo.get_by_patient_id(patient_uuid)
        if existing:
            logger.info(f"Digital Twin already exists for patient: {patient_uuid}")
            return existing

        twin = DigitalTwin(
            id=uuid4(),
            patient_id=patient_uuid,
            status="ACTIVE",
            version=1
        )
        await self.repo.save(twin)
        logger.info(f"Initialized active Digital Twin registry for patient: {patient_uuid}")
        return twin

    async def get_twin(self, patient_uuid: UUID) -> Optional[DigitalTwin]:
        """Fetch digital twin registry metadata by patient UUID."""
        return await self.repo.get_by_patient_id(patient_uuid)

    async def get_active_state(self, patient_uuid: UUID) -> Optional[TwinState]:
        """Fetch current physiological state vector by patient UUID."""
        twin = await self.get_twin(patient_uuid)
        if not twin:
            return None
        return await self.repo.get_latest_state(twin.id)

    async def create_snapshot(self, patient_uuid: UUID, snapshot_name: str) -> TwinSnapshot:
        """Captures a snapshot checkpoint of the active twin state variables."""
        twin = await self.get_twin(patient_uuid)
        if not twin:
            raise ValueError(f"Digital Twin not initialized for patient: {patient_uuid}")

        active_state = await self.repo.get_latest_state(twin.id)
        if not active_state:
            raise ValueError(f"No active state vector exists to snapshot for patient: {patient_uuid}")

        snapshot = TwinSnapshot(
            id=uuid4(),
            twin_id=twin.id,
            snapshot_name=snapshot_name,
            state_variables=dict(active_state.state_variables)
        )
        await self.repo.save_snapshot(snapshot)
        logger.info(f"Created Twin state snapshot '{snapshot_name}' for patient {patient_uuid}")
        return snapshot

    async def rollback_to_snapshot(self, patient_uuid: UUID, snapshot_name: str) -> TwinState:
        """Rolls back the active twin state vector to variables from a saved snapshot."""
        twin = await self.get_twin(patient_uuid)
        if not twin:
            raise ValueError(f"Digital Twin not found for patient: {patient_uuid}")

        snapshot = await self.repo.get_snapshot_by_name(twin.id, snapshot_name)
        if not snapshot:
            raise ValueError(f"Snapshot '{snapshot_name}' not found for patient: {patient_uuid}")

        # Update version counter
        twin.version += 1

        # Save as new active state
        new_state = TwinState(
            id=uuid4(),
            twin_id=twin.id,
            state_variables=dict(snapshot.state_variables),
            physiological_stability=0.9,
            medication_adherence=0.95,
            clinical_confidence=0.85
        )
        await self.repo.save_state(new_state)
        
        # Save to history log
        history = TwinHistory(
            id=uuid4(),
            twin_id=twin.id,
            state_variables=dict(snapshot.state_variables),
            recorded_at=datetime.now(timezone.utc)
        )
        await self.repo.save_history(history)
        
        logger.info(f"Successfully rolled back Twin state for patient {patient_uuid} to snapshot '{snapshot_name}' (Version {twin.version}).")
        return new_state

    async def get_history_replay(self, patient_uuid: UUID, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves chronological state timeline for twin replay and auditing."""
        twin = await self.get_twin(patient_uuid)
        if not twin:
            return []
        
        history_records = await self.repo.get_history(twin.id, limit=limit)
        
        replay = []
        for rec in reversed(history_records): # Return in ascending chronological order
            replay.append({
                "timestamp": rec.recorded_at.isoformat(),
                "state_variables": rec.state_variables
            })
        return replay

    async def compare_twins(self, patient_uuid_a: UUID, patient_uuid_b: UUID) -> Dict[str, Any]:
        """Compares physiological state, stability, and overlaps between two patient twins."""
        twin_a = await self.get_twin(patient_uuid_a)
        twin_b = await self.get_twin(patient_uuid_b)
        
        if not twin_a or not twin_b:
            raise ValueError("Both patient digital twins must exist to perform comparison.")

        state_a = await self.repo.get_latest_state(twin_a.id)
        state_b = await self.repo.get_latest_state(twin_b.id)

        if not state_a or not state_b:
            raise ValueError("Active physiological states must exist for both digital twins.")

        variables_a = state_a.state_variables
        variables_b = state_b.state_variables

        # Compute Jaccard overlap on categorical factors (diagnoses and medications)
        concepts_a = set(variables_a.get("diagnoses", [])) | set(variables_a.get("medications", []))
        concepts_b = set(variables_b.get("diagnoses", [])) | set(variables_b.get("medications", []))

        intersection = concepts_a.intersection(concepts_b)
        union = concepts_a.union(concepts_b)
        jaccard = len(intersection) / len(union) if union else 1.0

        # Calculate absolute difference in telemetry stability
        stability_a = state_a.physiological_stability
        stability_b = state_b.physiological_stability
        variance = abs(stability_a - stability_b)

        return {
            "patient_id_a": str(patient_uuid_a),
            "patient_id_b": str(patient_uuid_b),
            "patient_a_stability": stability_a,
            "patient_b_stability": stability_b,
            "jaccard_similarity": round(jaccard, 3),
            "clinical_variance": {
                "stability_diff": round(variance, 3),
                "overlapping_concepts": list(intersection)
            }
        }
