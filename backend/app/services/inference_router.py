import logging
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger(__name__)

class InferenceRouter:
    """
    Ranks clinical event severity and dynamically selects model backends
    based on latency, energy budgets, confidence, and hardware availability.
    """
    def prioritize_event(self, event_type: str, payload: Dict[str, Any]) -> Tuple[float, str]:
        """
        Determines the clinical priority (0.0 to 1.0) and urgency classification
        for incoming event payloads.
        """
        severity = 0.2
        urgency = "LOW"

        ev_type = event_type.upper()

        if "VITALS" in ev_type:
            # Check heart rate
            hr = payload.get("heart_rate", 75.0)
            if hr > 120 or hr < 50:
                severity = 0.9
                urgency = "HIGH"
            elif hr > 100 or hr < 60:
                severity = 0.6
                urgency = "MEDIUM"
        
        elif "MEDICATION" in ev_type:
            # Missed medication is medium priority
            adherence = payload.get("adherence_rate", 1.0)
            if adherence < 0.6:
                severity = 0.7
                urgency = "MEDIUM"

        elif "LABORATORY" in ev_type:
            # Out of bounds lab result is critical
            is_abnormal = payload.get("is_abnormal", False)
            if is_abnormal:
                severity = 0.8
                urgency = "HIGH"

        reason = f"Calculated severity {severity} for event {event_type} based on telemetry parameters."
        logger.info(f"Prioritization result: {urgency} (Score: {severity})")
        return severity, urgency

    def select_backend(
        self, 
        event_type: str, 
        payload: Dict[str, Any], 
        max_latency_ms: Optional[float] = None, 
        max_energy_microjoules: Optional[float] = None
    ) -> str:
        """
        Dynamically selects the optimal execution backend balancing accuracy against
        latency and energy limits.
        """
        severity, urgency = self.prioritize_event(event_type, payload)

        # 1. Enforce strict energy constraint
        if max_energy_microjoules is not None and max_energy_microjoules < 45.0:
            logger.info("Routing to SNN backend due to low energy budget constraints.")
            return "SNN"

        # 2. Enforce strict latency constraint
        if max_latency_ms is not None and max_latency_ms < 5.0:
            logger.info("Routing to CLASSICAL_ML due to strict latency constraint (< 5ms).")
            return "CLASSICAL_ML"

        # 3. High severity events require maximum accuracy (Transformer) if limits allow
        if urgency == "HIGH":
            logger.info("Routing critical severity event to TRANSFORMER for maximum prediction accuracy.")
            return "TRANSFORMER"

        # 4. Sequential vitals/wearable streams use LSTM
        if "WEARABLE" in event_type.upper() or "VITALS" in event_type.upper():
            return "LSTM"

        # 5. Default fallback to energy-efficient SNN
        return "SNN"
