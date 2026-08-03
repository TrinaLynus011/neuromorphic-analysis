import logging
import math
from uuid import UUID, uuid4
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.database.models.digital_twin import TwinForecast
from app.repositories.twin_repository import TwinRepository
from app.services.digital_twin_service import DigitalTwinService

logger = logging.getLogger(__name__)

class TwinForecastingEngine:
    """
    Projects multi-step forward health trajectories (e.g. readmission risk curves)
    and computes confidence bands over a specified care horizon.
    """
    def __init__(self, session: AsyncSession):
        self.session = session
        self.twin_service = DigitalTwinService(session)
        self.repo = TwinRepository(session)

    async def generate_forecast(self, patient_uuid: UUID, horizon_days: int = 30) -> TwinForecast:
        """
        Projects patient readmission risk daily trajectories based on current wearable stability
        and medication adherence indices.
        """
        # 1. Fetch Twin
        twin = await self.twin_service.get_twin(patient_uuid)
        if not twin:
            raise ValueError(f"Digital Twin not found for patient: {patient_uuid}")

        # 2. Get active state
        active_state = await self.repo.get_latest_state(twin.id)
        if not active_state:
            raise ValueError(f"No active state vector exists for patient: {patient_uuid}")

        # Extract baseline parameters
        baseline_risk = 0.15
        state_vars = active_state.state_variables
        if "snn_risk_prediction" in state_vars:
            baseline_risk = state_vars["snn_risk_prediction"].get("risk_score", 0.15)

        stability = active_state.physiological_stability  # 0.0 to 1.0
        adherence = active_state.medication_adherence  # 0.0 to 1.0

        # 3. Compute trajectory
        # Health drift rate is positive (increasing risk) if stability/adherence are low,
        # and negative (recovering/stabilizing) if they are high.
        drift_rate = (0.015 * (1.0 - stability)) - (0.01 * adherence)

        trajectory = []
        current_risk = baseline_risk

        for day in range(1, horizon_days + 1):
            # Apply drift rate + small periodic physiological variance (e.g. sleep/circadian cycle)
            periodic_fluctuation = 0.012 * math.sin(day / 2.5)
            day_risk = current_risk + drift_rate + periodic_fluctuation
            
            # Clamp bounds
            day_risk = max(0.02, min(0.98, day_risk))
            trajectory.append({
                "day": day,
                "risk_score": round(day_risk, 3),
                "stability": round(max(0.1, stability - (day * 0.002)), 2)
            })
            current_risk = day_risk

        # 4. Compute confidence bands (wider uncertainty as horizon grows)
        final_risk = trajectory[-1]["risk_score"]
        uncertainty = 0.05 + (horizon_days * 0.004)  # expands over time
        lower_bound = max(0.01, final_risk - uncertainty)
        upper_bound = min(0.99, final_risk + uncertainty)

        # 5. Persist TwinForecast
        forecast = TwinForecast(
            id=uuid4(),
            twin_id=twin.id,
            forecasted_trajectory=trajectory,
            confidence_lower=round(lower_bound, 3),
            confidence_upper=round(upper_bound, 3),
            horizon_days=horizon_days
        )
        await self.repo.save_forecast(forecast)
        logger.info(f"Generated {horizon_days}-day trajectory forecast for patient {patient_uuid}. Final risk: {final_risk:.3f} ({lower_bound:.2f} - {upper_bound:.2f}).")
        return forecast
