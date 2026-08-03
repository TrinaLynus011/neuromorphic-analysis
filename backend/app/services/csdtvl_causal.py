import math
from typing import List, Dict, Any

class CsdtvlCausalEngine:
    """
    Causal Inference & Effect Estimation Engine:
    - Average Treatment Effect (ATE) estimation.
    - Confidence bounds calculation for clinical endpoints.
    - Sensitivity audits for unobserved confounders.
    - Causal dependency graph construction.
    """

    def __init__(self):
        pass

    def estimate_average_treatment_effect(
        self, control_risks: List[float], treatment_risks: List[float]
    ) -> Dict[str, float]:
        """
        Estimates the Average Treatment Effect (ATE) of an intervention on readmission risk.
        ATE = Mean(Treatment) - Mean(Control)
        """
        n_c = len(control_risks)
        n_t = len(treatment_risks)

        if n_c == 0 or n_t == 0:
            return {"ate": 0.0, "ci_lower": 0.0, "ci_upper": 0.0}

        mean_c = sum(control_risks) / n_c
        mean_t = sum(treatment_risks) / n_t

        ate = mean_t - mean_c

        # Variance calculations
        var_c = sum((x - mean_c) ** 2 for x in control_risks) / max(n_c - 1, 1)
        var_t = sum((x - mean_t) ** 2 for x in treatment_risks) / max(n_t - 1, 1)

        # Standard error
        se = math.sqrt((var_c / n_c) + (var_t / n_t))
        
        # 95% Confidence Interval (z = 1.96)
        ci_lower = ate - (1.96 * se)
        ci_upper = ate + (1.96 * se)

        return {
            "ate": ate,
            "standard_error": se,
            "ci_lower": ci_lower,
            "ci_upper": ci_upper
        }

    def run_sensitivity_analysis(
        self, estimated_ate: float, confounder_bias_factor: float = 0.05
    ) -> Dict[str, Any]:
        """
        Evaluates how unobserved confounders affect treatment significance.
        Adjusted ATE = Estimated ATE - Confounder Bias
        """
        adjusted_ate = estimated_ate - confounder_bias_factor
        is_robust = (estimated_ate > 0 and adjusted_ate > 0) or (estimated_ate < 0 and adjusted_ate < 0)

        return {
            "original_ate": estimated_ate,
            "confounder_bias_applied": confounder_bias_factor,
            "adjusted_ate": adjusted_ate,
            "robustness_status": "ROBUST" if is_robust else "SENSITIVE_TO_CONFOUNDING"
        }

    def construct_causal_graph(self) -> Dict[str, Any]:
        """
        Builds causal dependency relations for clinical risk evaluation.
        """
        return {
            "nodes": [
                {"id": "Age", "type": "Confounder"},
                {"id": "Comorbidities", "type": "Confounder"},
                {"id": "MedicationAdherence", "type": "Treatment"},
                {"id": "VitalStability", "type": "Mediator"},
                {"id": "ReadmissionRisk", "type": "Outcome"}
            ],
            "edges": [
                {"source": "Age", "target": "Comorbidities"},
                {"source": "Age", "target": "ReadmissionRisk"},
                {"source": "Comorbidities", "target": "VitalStability"},
                {"source": "Comorbidities", "target": "ReadmissionRisk"},
                {"source": "MedicationAdherence", "target": "VitalStability"},
                {"source": "VitalStability", "target": "ReadmissionRisk"}
            ]
        }
