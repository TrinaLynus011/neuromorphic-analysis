import numpy as np
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple, Optional
from uuid import UUID

class TrustSafetyManager:
    """
    Enforces clinical safety and AI validation safeguards:
    - Prediction Confidence rating.
    - Out-of-Distribution (OOD) input detection.
    - Adversarial perturbation checking.
    - Clinical safety rule verification for recommendations.
    - Human override auditing.
    - Model drift analysis.
    """

    def __init__(self):
        pass

    def evaluate_prediction_confidence(
        self, risk_score: float, input_features: Dict[str, Any]
    ) -> float:
        """
        Compute prediction confidence rating (0.0 to 1.0) based on
        feature completeness and variance from standard population boundaries.
        """
        completeness = len([v for v in input_features.values() if v is not None]) / max(len(input_features), 1)
        # Higher confidence if features are complete and risk is clear
        if risk_score > 0.85 or risk_score < 0.15:
            return min(completeness * 0.95, 1.0)
        return min(completeness * 0.85, 1.0)

    def detect_ood(self, input_features: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Out-of-Distribution (OOD) Detection.
        Checks if inputs exceed reasonable physiological bounds.
        """
        hr = input_features.get("heart_rate")
        spo2 = input_features.get("oxygen_saturation")
        temp = input_features.get("temperature")

        if hr is not None and (hr > 220.0 or hr < 30.0):
            return True, f"Out-of-distribution heart rate: {hr} bpm. Exceeds clinical thresholds."
        if spo2 is not None and (spo2 < 60.0 or spo2 > 100.0):
            return True, f"Out-of-distribution oxygen saturation: {spo2}%. Exceeds clinical thresholds."
        if temp is not None and (temp > 44.0 or temp < 30.0):
            return True, f"Out-of-distribution body temperature: {temp}°C."

        return False, "Inputs lie within acceptable distribution parameters."

    def detect_adversarial_noise(self, input_features: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Adversarial Attack Detection.
        Identifies artificial float noise (high precision decimal signatures) 
        commonly added by adversarial FGSM/PGD attacks.
        """
        for key, val in input_features.items():
            if isinstance(val, float):
                # Check for suspicious precision (e.g. more than 7 decimal places)
                # Sensor metrics generally hold 1-2 decimals
                decimals = str(val).split('.')[-1]
                if len(decimals) > 6:
                    return True, f"Adversarial alert: Suspicious floating point precision detected on {key}: {val}"
        return False, "No adversarial signatures detected."

    def verify_recommendation_safety(
        self, contraindications: List[str], actions: List[str]
    ) -> List[str]:
        """
        Clinical Safety Rules.
        Checks if recommendation actions trigger contraindications.
        Returns safety warnings.
        """
        warnings = []
        for action in actions:
            act_lower = action.lower()
            for contra in contraindications:
                if contra.lower() in act_lower:
                    warnings.append(f"Safety ALERT: Action '{action}' contraindicated due to '{contra}'.")
        return warnings

    def audit_human_override(
        self, recommendation_id: UUID, is_overridden: bool, override_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Record and validate human override status."""
        return {
            "recommendation_id": str(recommendation_id),
            "human_override_active": is_overridden,
            "override_reason": override_reason if is_overridden else None,
            "timestamp": datetime.now(timezone.utc).isoformat() if is_overridden else None
        }

    def detect_model_drift(
        self, baseline_predictions: List[float], recent_predictions: List[float]
    ) -> Dict[str, Any]:
        """
        Compute drift score based on risk distribution shifts.
        Returns drift rating.
        """
        if not baseline_predictions or not recent_predictions:
            return {"drift_detected": False, "drift_score": 0.0}

        avg_base = sum(baseline_predictions) / len(baseline_predictions)
        avg_recent = sum(recent_predictions) / len(recent_predictions)
        drift = abs(avg_base - avg_recent)

        # Drift alert if shift exceeds threshold
        drift_detected = drift > 0.15
        
        return {
            "drift_detected": drift_detected,
            "drift_score": drift,
            "baseline_mean": avg_base,
            "recent_mean": avg_recent
        }
