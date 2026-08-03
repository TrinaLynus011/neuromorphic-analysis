import logging
from typing import Dict, Any, List, Tuple
from uuid import UUID

logger = logging.getLogger(__name__)

class RewardEngine:
    """
    Constructs outcome-based rewards and clinical penalties to optimize adaptive care paths.
    """
    def calculate_composite_reward(
        self,
        patient_uuid: UUID,
        outcomes: Dict[str, Any],
        feedbacks: List[Dict[str, Any]]
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Calculates a composite reward based on risk reduction, clinician acceptance,
        stabilization times, and patient adherence scores.
        """
        # Components dictionary
        components = {
            "clinician_acceptance": 0.0,
            "risk_reduction": 0.0,
            "readmission_avoidance": 0.0,
            "stabilization_efficiency": 0.0,
            "adherence_compliance": 0.0
        }

        # 1. Clinician Acceptance feedback signals
        for fb in feedbacks:
            action = fb.get("action", "").upper()
            if "ACCEPT" in action:
                components["clinician_acceptance"] += 5.0
            elif "REJECT" in action:
                components["clinician_acceptance"] -= 3.0

        # 2. Risk Reduction (change in risk index)
        prev_risk = outcomes.get("prev_risk", 0.5)
        curr_risk = outcomes.get("current_risk", 0.3)
        risk_diff = prev_risk - curr_risk
        components["risk_reduction"] = round(risk_diff * 10.0, 3)

        # 3. Readmission Avoidance
        if outcomes.get("readmitted", False):
            components["readmission_avoidance"] = -15.0
        else:
            components["readmission_avoidance"] = 5.0

        # 4. Stabilization Efficiency (Time-to-stabilization penalty)
        stab_days = outcomes.get("stabilization_time_days", 7.0)
        if stab_days < 5.0:
            components["stabilization_efficiency"] = 4.0
        elif stab_days > 12.0:
            components["stabilization_efficiency"] = -5.0
        else:
            components["stabilization_efficiency"] = 1.0

        # 5. Adherence Compliance
        adherence = outcomes.get("adherence_rate", 1.0)
        components["adherence_compliance"] = round(adherence * 5.0, 3)

        total_reward = sum(components.values())
        logger.info(f"Composite reward calculated for patient {patient_uuid}: {total_reward:.3f} (Details: {components})")
        return round(total_reward, 3), components
