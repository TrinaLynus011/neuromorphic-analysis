from typing import Dict, Any, List, Optional
from app.services.csdtvl_twin import CsdtvlTwinSimulator

class CsdtvlCounterfactualEngine:
    """
    Counterfactual "What If" Clinical Projection Engine:
    - Projects risk outcomes under improved medication adherence.
    - Projects risk outcomes under delayed or accelerated clinical follow-ups.
    - Compares counterfactual risk curves against standard baseline patient trajectories.
    """

    def __init__(self, simulator: CsdtvlTwinSimulator):
        self.simulator = simulator

    def project_improved_adherence(
        self, initial_vitals: Dict[str, float], baseline_risk: float
    ) -> Dict[str, Any]:
        """
        Projects risk trajectory assuming 100% medication adherence vs poor baseline adherence.
        """
        # Baseline projection under poor adherence
        baseline_traj = self.simulator.simulate_patient_trajectory(
            initial_vitals=initial_vitals,
            steps=5,
            intervention={"medication_adherence": 0.6} # poor adherence baseline
        )
        final_baseline_risk = baseline_traj[-1]["risk_score"]

        # Counterfactual projection under full adherence
        cf_traj = self.simulator.simulate_patient_trajectory(
            initial_vitals=initial_vitals,
            steps=5,
            intervention={"medication_adherence": 1.0} # perfect adherence
        )
        final_cf_risk = cf_traj[-1]["risk_score"]

        risk_reduction = final_baseline_risk - final_cf_risk

        return {
            "scenario": "What if medication adherence improved to 100%?",
            "baseline_final_risk": final_baseline_risk,
            "counterfactual_final_risk": final_cf_risk,
            "risk_reduction_absolute": max(risk_reduction, 0.0),
            "recommendation": "Prescribe automated adherence notifications and phone check-ins." if risk_reduction > 0.05 else "Standard post-discharge monitoring."
        }

    def project_followup_delay(
        self, initial_vitals: Dict[str, float], delay_days: int = 5
    ) -> Dict[str, Any]:
        """
        Projects risk trajectory assuming follow-up is delayed vs prompt follow-up.
        """
        # Prompt follow-up (no delay)
        cf_traj = self.simulator.simulate_patient_trajectory(
            initial_vitals=initial_vitals,
            steps=5,
            intervention={"followup_delay_days": 0}
        )
        final_cf_risk = cf_traj[-1]["risk_score"]

        # Delayed follow-up
        delayed_traj = self.simulator.simulate_patient_trajectory(
            initial_vitals=initial_vitals,
            steps=5,
            intervention={"followup_delay_days": delay_days}
        )
        final_delayed_risk = delayed_traj[-1]["risk_score"]

        risk_increase = final_delayed_risk - final_cf_risk

        return {
            "scenario": f"What if clinical follow-up was delayed by {delay_days} days?",
            "prompt_followup_risk": final_cf_risk,
            "delayed_followup_risk": final_delayed_risk,
            "risk_increase_absolute": max(risk_increase, 0.0),
            "critical_escalation_needed": risk_increase > 0.10
        }
