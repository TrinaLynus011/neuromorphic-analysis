from typing import Dict, Any, List
from app.services.csdtvl_twin import CsdtvlTwinSimulator
from app.services.csdtvl_causal import CsdtvlCausalEngine

class CsdtvlVirtualTrialManager:
    """
    Virtual Clinical Trials Manager:
    - Allocates synthetic patients into control and treatment arms.
    - Simulates parallel cohorts to model comparative treatment trajectories.
    - Interfaces with CsdtvlCausalEngine to estimate Average Treatment Effect (ATE).
    - Evaluates trial outcomes and clinical efficacy metrics.
    """

    def __init__(self, simulator: CsdtvlTwinSimulator, causal: CsdtvlCausalEngine):
        self.simulator = simulator
        self.causal = causal

    def execute_virtual_trial(
        self, trial_name: str, sample_size: int = 30
    ) -> Dict[str, Any]:
        """
        Executes a parallel virtual trial:
        - Control Group: standard post-discharge recovery (unmonitored, adherence = 0.7)
        - Treatment Group: continuous mobile monitoring + intervention alerts (adherence = 1.0)
        """
        # 1. Generate Synthetic Cohort
        full_cohort = self.simulator.generate_synthetic_cohort(size=sample_size * 2)
        
        # 2. Allocate control and treatment arms (1:1 ratio)
        control_group = full_cohort[:sample_size]
        treatment_group = full_cohort[sample_size:]

        control_outcomes = []
        treatment_outcomes = []

        # 3. Simulate Control Group Trajectories
        for patient in control_group:
            vitals = patient["initial_vitals"]
            traj = self.simulator.simulate_patient_trajectory(
                initial_vitals=vitals,
                steps=5,
                intervention={"medication_adherence": 0.7} # Standard adherence
            )
            control_outcomes.append(traj[-1]["risk_score"])

        # 4. Simulate Treatment Group Trajectories
        for patient in treatment_group:
            vitals = patient["initial_vitals"]
            traj = self.simulator.simulate_patient_trajectory(
                initial_vitals=vitals,
                steps=5,
                intervention={"medication_adherence": 1.0} # Optimized adherence
            )
            treatment_outcomes.append(traj[-1]["risk_score"])

        # 5. Estimate Treatment Effect
        causal_results = self.causal.estimate_average_treatment_effect(
            control_risks=control_outcomes,
            treatment_risks=treatment_outcomes
        )

        ate = causal_results["ate"]
        # Efficacy holds if treatment risk is significantly lower than control (ATE < 0)
        is_effective = ate < -0.05 and causal_results["ci_upper"] < 0.0

        return {
            "trial_name": trial_name,
            "control_group_size": len(control_group),
            "treatment_group_size": len(treatment_group),
            "average_treatment_effect": ate,
            "confidence_interval": {
                "lower": causal_results["ci_lower"],
                "upper": causal_results["ci_upper"]
            },
            "efficacy_status": "SUCCESS" if is_effective else "INCONCLUSIVE",
            "clinical_insight": "Highly recommended: Roll out automated adherence notifications." if is_effective else "Further evaluation required."
        }
