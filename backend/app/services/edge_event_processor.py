from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple
from uuid import UUID

class EdgeEventProcessor:
    """
    Processes real-time clinical stream events on distributed edge devices:
    - Vitals, medications, wearables, lifestyle streams.
    - Clinical alerts, emergencies, sensor failures, and connectivity indicators.
    """

    def __init__(self):
        pass

    def process_vital_reading(
        self, vital_type: str, reading: float
    ) -> Tuple[str, str]:
        """
        Processes a raw vital reading and extracts severity & alarm status.
        Returns (severity, alert_message).
        """
        # Lowercase for safe comparison
        vtype = vital_type.lower()
        if vtype == "heart_rate":
            if reading > 120.0 or reading < 45.0:
                return "CRITICAL", f"Critical heart rate: {reading} bpm"
            elif reading > 100.0 or reading < 55.0:
                return "HIGH", f"Abnormal heart rate: {reading} bpm"
        elif vtype == "oxygen_saturation":
            if reading < 90.0:
                return "CRITICAL", f"Critical blood oxygen: {reading}% (Hypoxia)"
            elif reading < 94.0:
                return "HIGH", f"Low blood oxygen: {reading}%"
        elif vtype == "systolic_bp":
            if reading > 160.0 or reading < 90.0:
                return "CRITICAL", f"Critical systolic BP: {reading} mmHg"
            elif reading > 140.0:
                return "HIGH", f"High systolic BP: {reading} mmHg"

        return "INFO", f"Normal {vital_type}: {reading}"

    def process_medication_event(
        self, medication_name: str, status: str
    ) -> Tuple[str, str]:
        """Processes medication adherence event (e.g. MISSED, TAKEN)."""
        if status.upper() in ("MISSED", "DELAYED"):
            return "HIGH", f"Medication adherence warning: Missed dosage of {medication_name}"
        return "INFO", f"Medication {medication_name} status: {status}"

    def process_wearable_stream(
        self, stream_type: str, metrics: Dict[str, Any]
    ) -> Tuple[str, str]:
        """Processes steps, sleep logs, activity logs."""
        steps = metrics.get("steps", 0)
        sleep_hours = metrics.get("sleep_hours", 8.0)
        
        if stream_type.lower() == "sleep" and sleep_hours < 4.0:
            return "WARNING", "Sleep deprivation alert: Less than 4 hours logged"
        elif stream_type.lower() == "activity" and steps > 15000:
            return "INFO", f"Active lifestyle milestone: {steps} steps logged"

        return "INFO", f"Processed {stream_type} metrics"

    def process_lifestyle_event(
        self, event_name: str, payload: Dict[str, Any]
    ) -> Tuple[str, str]:
        """Processes logs for nutrition, tobacco, alcohol, stress."""
        stress_level = payload.get("stress_level", "LOW")
        if stress_level.upper() == "HIGH":
            return "WARNING", f"Elevated patient stress level: {event_name}"
        return "INFO", f"Processed lifestyle event: {event_name}"

    def detect_emergencies(self, event_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Detects high-urgency/fall/cardiac arrest emergencies."""
        if event_data.get("fall_detected") or event_data.get("impact_detected"):
            return True, "EMERGENCY: Patient fall detected at edge node!"
        if event_data.get("cardiac_arrest_trigger"):
            return True, "EMERGENCY: Suspected cardiac event / cardiac arrest detected!"
        return False, "No active emergency"

    def detect_sensor_failure(self, reading: Dict[str, Any]) -> Tuple[bool, str]:
        """Detects leads-off, low battery, hardware sensor issues."""
        if reading.get("lead_off") or reading.get("signal_lost"):
            return True, "SENSOR_FAILURE: Lead-off or signal loss detected on device."
        if reading.get("sensor_value") == 0.0 and reading.get("vital_type") in ("heart_rate", "oxygen_saturation"):
            return True, "SENSOR_FAILURE: Constant zero value detected on active sensor."
        return False, "Sensor healthy"

    def process_event_stream(
        self, event_type: str, data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Main entry point for Edge stream processing.
        Categorizes, analyzes, and returns a unified clinical event.
        """
        is_emergency, emergency_msg = self.detect_emergencies(data)
        is_failure, failure_msg = self.detect_sensor_failure(data)
        
        severity = "INFO"
        message = f"Event processed: {event_type}"

        if is_emergency:
            severity = "CRITICAL"
            message = emergency_msg
        elif is_failure:
            severity = "HIGH"
            message = failure_msg
        else:
            # Route to vital, med, wearable processors
            etype = event_type.upper()
            if "VITALS" in etype:
                vtype = data.get("vital_type", "")
                val = data.get("value", 0.0)
                severity, message = self.process_vital_reading(vtype, val)
            elif "MEDICATION" in etype:
                med = data.get("medication_name", "")
                status = data.get("status", "TAKEN")
                severity, message = self.process_medication_event(med, status)
            elif "WEARABLE" in etype:
                stype = data.get("stream_type", "activity")
                metrics = data.get("metrics", {})
                severity, message = self.process_wearable_stream(stype, metrics)
            elif "LIFESTYLE" in etype:
                name = data.get("event_name", "")
                payload = data.get("payload", {})
                severity, message = self.process_lifestyle_event(name, payload)

        return {
            "event_type": event_type,
            "severity": severity,
            "message": message,
            "processed_at": datetime.now(timezone.utc).isoformat(),
            "payload": data
        }
