import numpy as np
import pandas as pd
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from app.database.models.clinical import Patient
from app.ai.pipeline.preprocessing import DEFAULT_PHYSIOLOGICAL_BASELINE

class ClinicalFeatureExtractor:
    """Extracts and engineers static and temporal window features from patient clinical histories."""

    def __init__(self, reference_time: Optional[datetime] = None):
        self.reference_time = reference_time or datetime.now(timezone.utc)

    def extract_features_from_patient(self, patient: Patient) -> Dict[str, Any]:
        """Engineers a flat feature dictionary from a single Patient DB model instance."""
        features = {}

        # 1. Demographics
        features["age"] = float(patient.age) if patient.age is not None else DEFAULT_PHYSIOLOGICAL_BASELINE["age"]
        gender_str = str(patient.gender).lower() if patient.gender else "unknown"
        if "female" in gender_str:
            features["gender_encoded"] = 1.0
        elif "male" in gender_str:
            features["gender_encoded"] = 2.0
        else:
            features["gender_encoded"] = 0.0

        # 2. Admissions and Discharges
        admissions = getattr(patient, "admissions", []) or []
        features["admission_count"] = float(len(admissions))
        
        last_discharge_time = None
        for adm in admissions:
            if adm.discharge and adm.discharge.discharge_date:
                dt = adm.discharge.discharge_date
                if last_discharge_time is None or dt > last_discharge_time:
                    last_discharge_time = dt
        
            ref_t = self.reference_time.replace(tzinfo=None) if self.reference_time.tzinfo else self.reference_time
            dis_t = last_discharge_time.replace(tzinfo=None) if last_discharge_time.tzinfo else last_discharge_time
            time_diff = ref_t - dis_t
            features["days_since_last_discharge"] = float(max(0.0, time_diff.total_seconds() / 86400.0))
        else:
            features["days_since_last_discharge"] = 365.0 # default high value representing no recent discharge

        # 3. Time-Series Vitals Rolling Features
        # Heart Rate
        hr_readings = getattr(patient, "heart_rates", []) or []
        hr_vals = [r.value for r in hr_readings if r.value is not None]
        features["heart_rate"] = float(hr_vals[-1]) if hr_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["heart_rate"]
        features["heart_rate_mean"] = float(np.mean(hr_vals)) if hr_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["heart_rate"]
        features["heart_rate_std"] = float(np.std(hr_vals)) if len(hr_vals) > 1 else 0.0

        # Blood Pressure
        bp_readings = getattr(patient, "blood_pressures", []) or []
        systolic_vals = [r.systolic for r in bp_readings if r.systolic is not None]
        diastolic_vals = [r.diastolic for r in bp_readings if r.diastolic is not None]
        features["blood_pressure_systolic"] = float(systolic_vals[-1]) if systolic_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["blood_pressure_systolic"]
        features["blood_pressure_diastolic"] = float(diastolic_vals[-1]) if diastolic_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["blood_pressure_diastolic"]
        features["blood_pressure_systolic_mean"] = float(np.mean(systolic_vals)) if systolic_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["blood_pressure_systolic"]
        features["blood_pressure_diastolic_mean"] = float(np.mean(diastolic_vals)) if diastolic_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["blood_pressure_diastolic"]

        # Respiration
        resp_readings = getattr(patient, "respirations", []) or []
        resp_vals = [r.value for r in resp_readings if r.value is not None]
        features["respiration"] = float(resp_vals[-1]) if resp_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["respiration"]
        features["respiration_mean"] = float(np.mean(resp_vals)) if resp_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["respiration"]

        # Temperature
        temp_readings = getattr(patient, "temperatures", []) or []
        temp_vals = [r.value for r in temp_readings if r.value is not None]
        features["temperature"] = float(temp_vals[-1]) if temp_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["temperature"]
        features["temperature_mean"] = float(np.mean(temp_vals)) if temp_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["temperature"]

        # Oxygen Saturation
        o2_readings = getattr(patient, "oxygen_saturations", []) or []
        o2_vals = [r.value for r in o2_readings if r.value is not None]
        features["oxygen_saturation"] = float(o2_vals[-1]) if o2_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["oxygen_saturation"]
        features["oxygen_saturation_mean"] = float(np.mean(o2_vals)) if o2_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["oxygen_saturation"]

        # Glucose
        glu_readings = getattr(patient, "glucoses", []) or []
        glu_vals = [r.value for r in glu_readings if r.value is not None]
        features["glucose"] = float(glu_vals[-1]) if glu_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["glucose"]
        features["glucose_mean"] = float(np.mean(glu_vals)) if glu_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["glucose"]

        # BMI
        bmi_readings = getattr(patient, "bmis", []) or []
        bmi_vals = [r.value for r in bmi_readings if r.value is not None]
        features["bmi"] = float(bmi_vals[-1]) if bmi_vals else DEFAULT_PHYSIOLOGICAL_BASELINE["bmi"]

        # 4. Medication Order Count
        meds = getattr(patient, "medication_orders", []) or []
        features["medication_count"] = float(len(meds))

        # 5. Clinical Events & Frequency
        events = getattr(patient, "events", []) or []
        features["event_count"] = float(len(events))
        
        # Calculate event frequency (last 24 hours) and time since last event
        events_last_24h = 0
        last_event_time = None
        for ev in events:
            ev_time = ev.created_at
            if ev_time:
                # Make offset-aware if needed
                if ev_time.tzinfo is None:
                    ev_time = ev_time.replace(tzinfo=timezone.utc)
                diff = self.reference_time - ev_time
                diff_hours = diff.total_seconds() / 3600.0
                if 0 <= diff_hours <= 24.0:
                    events_last_24h += 1
                if last_event_time is None or ev_time > last_event_time:
                    last_event_time = ev_time

        features["event_frequency_24h"] = float(events_last_24h)
        if last_event_time:
            if last_event_time.tzinfo is None:
                last_event_time = last_event_time.replace(tzinfo=timezone.utc)
            time_since_ev = self.reference_time - last_event_time
            features["time_since_last_event"] = float(max(0.0, time_since_ev.total_seconds() / 3600.0))
        else:
            features["time_since_last_event"] = 720.0 # default high value representing 30 days

        # 6. Previous risk prediction history
        preds = getattr(patient, "predictions", []) or []
        sorted_preds = sorted(preds, key=lambda x: x.generated_at or self.reference_time)
        if sorted_preds:
            features["previous_risk_score"] = float(sorted_preds[-1].risk_score)
        else:
            features["previous_risk_score"] = 0.0

        # 7. Lifestyle logs
        sleep_logs = getattr(patient, "sleep_logs", []) or []
        sleep_durations = [log.duration_hours for log in sleep_logs if getattr(log, "duration_hours", None) is not None]
        features["sleep_hours_mean"] = float(np.mean(sleep_durations)) if sleep_durations else 8.0

        activity_logs = getattr(patient, "activity_logs", []) or []
        activity_durations = [log.duration_minutes for log in activity_logs if getattr(log, "duration_minutes", None) is not None]
        features["activity_minutes_mean"] = float(np.mean(activity_durations)) if activity_durations else 30.0

        return features

    def get_feature_names(self) -> List[str]:
        """Returns standard list of feature names in aligned schema order."""
        return [
            "age", "gender_encoded", "admission_count", "days_since_last_discharge",
            "heart_rate", "heart_rate_mean", "heart_rate_std",
            "blood_pressure_systolic", "blood_pressure_diastolic",
            "blood_pressure_systolic_mean", "blood_pressure_diastolic_mean",
            "respiration", "respiration_mean",
            "temperature", "temperature_mean",
            "oxygen_saturation", "oxygen_saturation_mean",
            "glucose", "glucose_mean",
            "bmi", "medication_count", "event_count",
            "event_frequency_24h", "time_since_last_event", "previous_risk_score",
            "sleep_hours_mean", "activity_minutes_mean"
        ]

    def to_feature_vector(self, features_dict: Dict[str, Any]) -> np.ndarray:
        """Converts feature dictionary into standard numpy shape array aligned with columns."""
        ordered_cols = self.get_feature_names()
        vector = []
        for col in ordered_cols:
            vector.append(features_dict.get(col, DEFAULT_PHYSIOLOGICAL_BASELINE.get(col, 0.0)))
        return np.array(vector).reshape(1, -1)
