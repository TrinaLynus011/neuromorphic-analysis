import logging
from uuid import UUID, uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.digital_twin import TwinSimulation
from app.repositories.twin_repository import TwinRepository
from app.services.digital_twin_service import DigitalTwinService

logger = logging.getLogger(__name__)

class TwinSimulationEngine:
    """
    Simulates clinical interventions (medication adjustments, follow-up delays, lifestyle shifts)
    on the virtual patient state and estimates risk changes.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.twin_service = DigitalTwinService(session)
        self.repo = TwinRepository(session)

    async def simulate_intervention(
        self, 
        patient_uuid: UUID, 
        intervention_type: str, 
        simulated_improvements: dict
    ) -> TwinSimulation:
        """
        Runs mathematical simulations of patient state changes under specific care interventions.
        """
        # 1. Fetch Twin registry
        twin = await self.twin_service.get_twin(patient_uuid)
        if not twin:
            raise ValueError(f"Digital Twin not found for patient: {patient_uuid}")

        # 2. Get active state
        active_state = await self.repo.get_latest_state(twin.id)
        if not active_state:
            raise ValueError(f"No active state vector exists for patient: {patient_uuid}")

        # Extract baseline risk score
        baseline_risk = 0.15
        state_vars = active_state.state_variables
        if "snn_risk_prediction" in state_vars:
            baseline_risk = state_vars["snn_risk_prediction"].get("risk_score", 0.15)

        # 3. Simulate adjustments based on intervention type
        simulated_risk = baseline_risk
        outcome_prob = 0.85
        expected_days = 30

        inter_type = intervention_type.upper()

        if inter_type == "MEDICATION_ADHERENCE":
            adherence_shift = simulated_improvements.get("medication_adherence", 1.0)
            # If adherence is improved, risk decreases.
            current_adherence = active_state.medication_adherence
            improvement = max(0.0, adherence_shift - current_adherence)
            simulated_risk = max(0.05, baseline_risk - (0.35 * improvement))
            outcome_prob = 0.90
            expected_days = 14

        elif inter_type == "MISSED_MEDICATION":
            # Risk increases due to non-adherence
            simulated_risk = min(0.95, baseline_risk * 1.45)
            outcome_prob = 0.95
            expected_days = 3

        elif inter_type == "DELAYED_FOLLOWUP":
            # Risk increases slightly due to deferred care check
            simulated_risk = min(0.95, baseline_risk * 1.18)
            outcome_prob = 0.80
            expected_days = 30

        elif inter_type == "LIFESTYLE_MODIFICATION":
            # Risk decreases gradually due to lifestyle habits
            simulated_risk = max(0.05, baseline_risk * 0.88)
            outcome_prob = 0.70
            expected_days = 60

        elif inter_type == "REMOTE_MONITORING":
            # Risk decreases due to early anomaly catches
            simulated_risk = max(0.05, baseline_risk * 0.82)
            outcome_prob = 0.88
            expected_days = 30

        elif inter_type == "TELEMEDICINE_CONSULTATION":
            # Direct clinical review reduces readmission risk
            simulated_risk = max(0.05, baseline_risk * 0.75)
            outcome_prob = 0.92
            expected_days = 7

        else:
            logger.warning(f"Unknown intervention type: {intervention_type}. Running baseline projection.")

        # Compute risk reduction
        risk_reduction = baseline_risk - simulated_risk

        # 4. Save simulation record
        simulation = TwinSimulation(
            id=uuid4(),
            twin_id=twin.id,
            intervention_type=inter_type,
            simulated_variables=simulated_improvements,
            baseline_risk=round(baseline_risk, 3),
            simulated_risk=round(simulated_risk, 3),
            risk_reduction=round(risk_reduction, 3),
            outcome_probability=outcome_prob
        )
        await self.repo.save_simulation(simulation)
        logger.info(f"Simulated intervention '{inter_type}' for patient {patient_uuid}. Risk change: {baseline_risk:.3f} -> {simulated_risk:.3f}.")
        return simulation
