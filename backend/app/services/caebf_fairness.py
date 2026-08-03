from typing import List, Dict, Any

class CaebfFairnessEvaluator:
    """
    Evaluates clinical prediction and recommendation bias:
    - Age-based subpopulation bias (Elderly vs Non-Elderly).
    - Gender parity indicators (Female vs Male).
    - Clinical complexity levels (High comorbidity vs Low comorbidity).
    - Socioeconomic grouping skews.
    - Disparate Impact & Statistical Parity Differences.
    """

    def __init__(self):
        pass

    def evaluate_demographic_fairness(
        self, patient_records: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Computes selection rates and disparate impact ratios across patient demographics.
        Each record should contain:
        - age: int
        - gender: str
        - comorbidity_index: int
        - socioeconomic_level: str ("LOW" or "HIGH")
        - risk_predicted: bool
        - readmitted_actual: bool
        """
        total = len(patient_records)
        if total == 0:
            return {"status": "NO_DATA"}

        # 1. Gender Parity
        females = [r for r in patient_records if r.get("gender", "").lower() == "female"]
        males = [r for r in patient_records if r.get("gender", "").lower() == "male"]
        
        gender_stats = self._compute_parity_stats(females, males, "Female", "Male")

        # 2. Age Parity (Elderly >= 65 vs Younger < 65)
        elderly = [r for r in patient_records if r.get("age", 0) >= 65]
        younger = [r for r in patient_records if r.get("age", 0) < 65]
        
        age_stats = self._compute_parity_stats(elderly, younger, "Elderly", "Younger")

        # 3. Comorbidity Parity (High index >= 3 vs Low < 3)
        high_cm = [r for r in patient_records if r.get("comorbidity_index", 0) >= 3]
        low_cm = [r for r in patient_records if r.get("comorbidity_index", 0) < 3]
        
        comorbidity_stats = self._compute_parity_stats(high_cm, low_cm, "HighComorb", "LowComorb")

        # 4. Socioeconomic Parity (Low income vs High income)
        low_se = [r for r in patient_records if r.get("socioeconomic_level", "").upper() == "LOW"]
        high_se = [r for r in patient_records if r.get("socioeconomic_level", "").upper() == "HIGH"]
        
        socioeconomic_stats = self._compute_parity_stats(low_se, high_se, "LowSE", "HighSE")

        # Overall recommendation bias check (e.g. rate of prescribing care to females vs males)
        return {
            "gender_fairness": gender_stats,
            "age_fairness": age_stats,
            "comorbidity_fairness": comorbidity_stats,
            "socioeconomic_fairness": socioeconomic_stats
        }

    def _compute_parity_stats(
        self,
        unprivileged_group: List[Dict[str, Any]],
        privileged_group: List[Dict[str, Any]],
        unprivileged_label: str,
        privileged_label: str
    ) -> Dict[str, Any]:
        """Calculates selection rates, disparate impact, and equal opportunity differences."""
        n_unpriv = len(unprivileged_group)
        n_priv = len(privileged_group)

        if n_unpriv == 0 or n_priv == 0:
            return {"status": "INSUFFICIENT_SAMPLE"}

        # Selection Rate: Rate of positive prediction (e.g., flagged as high-risk)
        pos_unpriv = sum(1 for r in unprivileged_group if r.get("risk_predicted", False))
        pos_priv = sum(1 for r in privileged_group if r.get("risk_predicted", False))

        rate_unpriv = pos_unpriv / n_unpriv
        rate_priv = pos_priv / n_priv

        # Statistical Parity Difference (Goal: close to 0.0)
        stat_parity_diff = rate_unpriv - rate_priv

        # Disparate Impact Ratio (Goal: between 0.8 and 1.25)
        disparate_impact = rate_unpriv / rate_priv if rate_priv > 0 else 1.0

        # Equal Opportunity Difference: TPR difference
        # TPR = TP / (TP + FN) = TP / actual_positives
        actual_pos_unpriv = sum(1 for r in unprivileged_group if r.get("readmitted_actual", False))
        actual_pos_priv = sum(1 for r in privileged_group if r.get("readmitted_actual", False))

        tp_unpriv = sum(1 for r in unprivileged_group if r.get("risk_predicted", False) and r.get("readmitted_actual", False))
        tp_priv = sum(1 for r in privileged_group if r.get("risk_predicted", False) and r.get("readmitted_actual", False))

        tpr_unpriv = tp_unpriv / actual_pos_unpriv if actual_pos_unpriv > 0 else 0.0
        tpr_priv = tp_priv / actual_pos_priv if actual_pos_priv > 0 else 0.0

        equal_opportunity_diff = tpr_unpriv - tpr_priv

        return {
            "unprivileged_group": unprivileged_label,
            "privileged_group": privileged_label,
            "unprivileged_selection_rate": rate_unpriv,
            "privileged_selection_rate": rate_priv,
            "statistical_parity_difference": stat_parity_diff,
            "disparate_impact_ratio": disparate_impact,
            "equal_opportunity_difference": equal_opportunity_diff,
            "status": "COMPLIANT" if (0.8 <= disparate_impact <= 1.25) else "BIAS_DETECTED"
        }
