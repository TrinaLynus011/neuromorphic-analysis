from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.csdtvl import (
    SimulationSession,
    SimulatedTwinState,
    ScenarioLibrary,
    VirtualTrial,
    SimulationMetric,
    EvidenceReport
)

class CsdtvlRepository(BaseRepository[SimulationSession]):
    """
    Repository for all CSDTVL (Clinical Simulation & Digital Twin Validation Laboratory) database operations.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=SimulationSession, session=session)

    async def get_session_by_name(self, name: str) -> Optional[SimulationSession]:
        """Retrieve simulation session by its descriptor name."""
        query = select(self.model).filter(self.model.name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_simulation_session(
        self,
        name: str,
        configuration: dict,
        status: str = "COMPLETED",
        patient_id: Optional[str] = None
    ) -> SimulationSession:
        """Create or update a simulation run session log."""
        existing = await self.get_session_by_name(name)
        now = datetime.now(timezone.utc)
        if existing:
            existing.configuration_snapshot = configuration
            existing.status = status
            existing.updated_at = now
            await self.session.flush()
            return existing

        session = SimulationSession(
            name=name,
            configuration_snapshot=configuration,
            status=status,
            patient_id=patient_id
        )
        self.session.add(session)
        await self.session.flush()
        return session

    async def save_twin_state(
        self,
        session_id: UUID,
        step_index: int,
        timestamp: datetime,
        vitals_snapshot: dict,
        risk_score: float
    ) -> SimulatedTwinState:
        """Log a time-series vital state snapshot for a running twin simulation step."""
        state = SimulatedTwinState(
            session_id=session_id,
            step_index=step_index,
            timestamp=timestamp,
            vitals_snapshot=vitals_snapshot,
            risk_score=risk_score
        )
        self.session.add(state)
        await self.session.flush()
        return state

    async def get_states_by_session(self, session_id: UUID) -> List[SimulatedTwinState]:
        """Fetch all simulated step state logs registered under a session."""
        query = select(SimulatedTwinState).filter(SimulatedTwinState.session_id == session_id).order_by(SimulatedTwinState.step_index.asc())
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_scenario(
        self,
        name: str,
        description: Optional[str],
        intervention_parameters: dict
    ) -> ScenarioLibrary:
        """Save a custom scenario preset to the scenario library."""
        query = select(ScenarioLibrary).filter(ScenarioLibrary.name == name)
        result = await self.session.execute(query)
        existing = result.scalars().first()

        if existing:
            existing.description = description
            existing.intervention_parameters = intervention_parameters
            existing.updated_at = datetime.now(timezone.utc)
            await self.session.flush()
            return existing

        scenario = ScenarioLibrary(
            name=name,
            description=description,
            intervention_parameters=intervention_parameters
        )
        self.session.add(scenario)
        await self.session.flush()
        return scenario

    async def get_scenario_by_name(self, name: str) -> Optional[ScenarioLibrary]:
        """Fetch scenario preset details from library."""
        query = select(ScenarioLibrary).filter(ScenarioLibrary.name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_virtual_trial(
        self,
        name: str,
        protocol_description: Optional[str],
        control_cohort_size: int,
        treatment_cohort_size: int,
        trial_metrics: Optional[dict] = None
    ) -> VirtualTrial:
        """Log virtual trial parameters and comparative cohort aggregate variables."""
        trial = VirtualTrial(
            name=name,
            protocol_description=protocol_description,
            control_cohort_size=control_cohort_size,
            treatment_cohort_size=treatment_cohort_size,
            trial_metrics=trial_metrics or {}
        )
        self.session.add(trial)
        await self.session.flush()
        return trial

    async def get_latest_trials(self, limit: int = 5) -> List[VirtualTrial]:
        """Retrieve recent virtual clinical trials."""
        query = select(VirtualTrial).order_by(VirtualTrial.created_at.desc()).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_simulation_metric(
        self,
        session_id: UUID,
        twin_fidelity: float,
        trajectory_similarity: float,
        prediction_accuracy: float,
        state_consistency: float
    ) -> SimulationMetric:
        """Persist validation indicators for a simulation run."""
        metric = SimulationMetric(
            session_id=session_id,
            twin_fidelity=twin_fidelity,
            trajectory_similarity=trajectory_similarity,
            prediction_accuracy=prediction_accuracy,
            state_consistency=state_consistency
        )
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def save_evidence_report(
        self,
        trial_id: UUID,
        report_name: str,
        evidence_data: dict
    ) -> EvidenceReport:
        """Log scientific evidence summary registry outputs."""
        report = EvidenceReport(
            trial_id=trial_id,
            report_name=report_name,
            evidence_data=evidence_data
        )
        self.session.add(report)
        await self.session.flush()
        return report

    async def get_reports_by_trial(self, trial_id: UUID) -> List[EvidenceReport]:
        """Fetch evidence reports logged under a trial."""
        query = select(EvidenceReport).filter(EvidenceReport.trial_id == trial_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())
