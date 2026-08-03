import math
import random
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List, Optional

class CsdtvlTwinSimulator:
    """
    Patient and Population Digital Twin simulator:
    - Generates synthetic cohorts with demographics and comorbidity skews.
    - Simulates multi-step patient recovery trajectories (physiological states, vital timelines).
    - Applies scenario modifiers (medication delays, poor adherence, sensor failure).
    - Computes step-level readmission risk scores using a physiological logistic equation.
    """

    def __init__(self):
        pass

    def simulate_patient_trajectory(
        self,
        initial_vitals: Dict[str, float],
        steps: int = 7,
        intervention: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Simulates step-by-step vital progression and logs risk scores.
        Intervention parameter modifies vital drifts:
        - "poor_adherence": reduces SpO2, increases HR.
        - "delayed_medication": delays recovery drift.
        - "sensor_failure": random SpO2 drops.
        """
        rng = random.Random(42)
        trajectory = []
        now = datetime.now(timezone.utc)

        hr = initial_vitals.get("heart_rate", 75.0)
        spo2 = initial_vitals.get("oxygen_saturation", 98.0)
        temp = initial_vitals.get("temperature", 36.8)

        # Baseline targets (Healthy homeostasis state)
        target_hr = 70.0
        target_spo2 = 98.5
        target_temp = 36.6

        for i in range(steps):
            timestamp = now + timedelta(days=i)
            
            # 1. Physiological drift back to homeostasis (natural recovery)
            # Drift rate: 10% closer to target per step
            hr += (target_hr - hr) * 0.15
            spo2 += (target_spo2 - spo2) * 0.15
            temp += (target_temp - temp) * 0.15

            # 2. Apply intervention / scenario perturbations
            if intervention:
                adherence = intervention.get("medication_adherence", 1.0)
                delay_days = intervention.get("followup_delay_days", 0)
                sensor_fail = intervention.get("sensor_failure_active", False)

                if adherence < 0.8: # Poor adherence
                    hr += rng.uniform(1.0, 4.0)
                    spo2 -= rng.uniform(0.5, 1.5)
                
                if delay_days > 3: # Delayed clinical follow-up
                    hr += rng.uniform(0.5, 2.0)
                    temp += rng.uniform(0.05, 0.15)
                
                if sensor_fail: # Sensor failure (Simulating raw artifact noise)
                    spo2 = rng.choice([spo2, 85.0]) # Spurious drop

            # Clamp boundaries
            hr = max(min(hr, 160.0), 40.0)
            spo2 = max(min(spo2, 100.0), 60.0)
            temp = max(min(temp, 42.0), 34.0)

            # 3. Risk score calculation
            # Logistic model based on vital metrics
            # Normal: HR=72, SpO2=98, Temp=36.7 -> z = (0.05*72 - 0.2*98 + 1.5*36.7 - 45) = 3.6 - 19.6 + 55.05 - 45 = -5.95 -> Risk ~ 0.002
            # Critical: HR=120, SpO2=88, Temp=39 -> z = (0.05*120 - 0.2*88 + 1.5*39 - 45) = 6 - 17.6 + 58.5 - 45 = 1.9 -> Risk ~ 0.87
            z = (0.05 * hr) - (0.22 * spo2) + (1.6 * temp) - 43.5
            risk = 1.0 / (1.0 + math.exp(-z))

            trajectory.append({
                "step_index": i,
                "timestamp": timestamp,
                "vitals": {
                    "heart_rate": hr,
                    "oxygen_saturation": spo2,
                    "temperature": temp
                },
                "risk_score": risk
            })

        return trajectory

    def generate_synthetic_cohort(
        self, size: int = 50, high_comorbidity_ratio: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Creates a cohort of synthetic patients with demographics and comorbidities.
        """
        rng = random.Random(777)
        cohort = []
        genders = ["Male", "Female"]
        socioeconomic_levels = ["LOW", "HIGH"]

        for i in range(size):
            p_id = f"PAT-SYN-{1000 + i}"
            age = rng.randint(25, 85)
            gender = rng.choice(genders)
            se_level = rng.choice(socioeconomic_levels)
            
            # Assign comorbidity index
            if rng.random() < high_comorbidity_ratio:
                comorbidity_index = rng.randint(3, 6)
                # High comorbidity cohort start with abnormal vitals
                hr = rng.uniform(80.0, 95.0)
                spo2 = rng.uniform(92.0, 95.0)
                temp = rng.uniform(37.0, 37.8)
            else:
                comorbidity_index = rng.randint(0, 2)
                hr = rng.uniform(70.0, 78.0)
                spo2 = rng.uniform(97.0, 99.0)
                temp = rng.uniform(36.5, 36.9)

            cohort.append({
                "patient_id": p_id,
                "age": age,
                "gender": gender,
                "comorbidity_index": comorbidity_index,
                "socioeconomic_level": se_level,
                "initial_vitals": {
                    "heart_rate": hr,
                    "oxygen_saturation": spo2,
                    "temperature": temp
                }
            })

        return cohort
