import random
import hashlib
import json
from uuid import uuid4
from datetime import datetime, date, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.clinical import Patient, Admission, Discharge, Hospital, Department, PrimaryPhysician
from app.database.models.history import Diagnosis, Condition
from app.database.models.vitals import (
    HeartRate, BloodPressure, Respiration, Temperature,
    Weight, Height, BMI, OxygenSaturation, Glucose
)
from app.database.models.laboratory import LabResult, LabTest
from app.database.models.medication import Medication, MedicationOrder, MedicationAdherence
from app.database.models.appointments import Appointment, FollowUp
from app.database.models.lifestyle import ActivityLog, SleepLog
from app.database.models.wearables import WearableDevice, DeviceReading
from app.database.models.events import PatientEvent, EventType, EventSeverity, EventSource
from app.database.models.prediction import PredictionModel, RiskPrediction
from app.database.models.explainability import ShapExplanation
from app.database.models.recommendation import Recommendation, RecommendationAction, RecommendationHistory
from app.database.models.research import DatasetVersion, Experiment

class SyntheticDataGenerator:
    """Service to generate realistic synthetic patient data for evaluation and benchmarking."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def generate_dataset(
        self,
        num_patients: int = 100,
        disease_prevalence: float = 0.3,
        vital_anomaly_rate: float = 0.15,
        version_str: str = "v1.0.0"
    ) -> DatasetVersion:
        """Generate synthetic cohort including all clinical relationships."""
        # 1. Setup minimal hospitals, departments, and physicians if missing
        hospital = Hospital(name=f"NeuCare General-{uuid4().hex[:6]}", address="Boston, MA")
        self.session.add(hospital)
        await self.session.flush()

        dept = Department(hospital_id=hospital.id, name="Cardiology")
        self.session.add(dept)
        await self.session.flush()

        physician = PrimaryPhysician(
            name="Dr. Jane Doe",
            license_number=f"LIC-{uuid4().hex[:6].upper()}"
        )
        self.session.add(physician)
        await self.session.flush()

        # Setup event lookup tables
        e_type = EventType(name=f"ADMISSION-{uuid4().hex[:6]}", description="Admission events")
        self.session.add(e_type)
        e_sev = EventSeverity(name=f"HIGH-{uuid4().hex[:6]}", level=random.randint(1, 100))
        self.session.add(e_sev)
        e_src = EventSource(name=f"HOSPITAL-{uuid4().hex[:6]}", description="EHR Publisher")
        self.session.add(e_src)
        await self.session.flush()

        # Setup standard lab test if missing
        from sqlalchemy.future import select
        lab_test_query = select(LabTest).filter(LabTest.code == "HBA1C")
        lab_test_res = await self.session.execute(lab_test_query)
        lab_test = lab_test_res.scalars().first()
        if not lab_test:
            lab_test = LabTest(name="HbA1c", code="HBA1C", department="Chemistry")
            self.session.add(lab_test)
            await self.session.flush()
        
        # Setup standard model if missing
        model_query = select(PredictionModel).filter(
            PredictionModel.name == "logistic_regression",
            PredictionModel.version == "1.0.0"
        )
        model_res = await self.session.execute(model_query)
        model = model_res.scalars().first()
        if not model:
            model = PredictionModel(
                name="logistic_regression",
                version="1.0.0",
                architecture_type="logistic_regression",
                is_active=True
            )
            self.session.add(model)
            await self.session.flush()

        patients_list = []
        base_date = datetime.now(timezone.utc)

        # Batch-generate patients
        for i in range(num_patients):
            dob = date(1950 + random.randint(0, 40), random.randint(1, 12), random.randint(1, 28))
            gender = random.choice(["Male", "Female"])
            patient = Patient(
                id=uuid4(),
                patient_id=f"PAT-SYN-{uuid4().hex[:6].upper()}",
                name=f"Patient {i}",
                age=base_date.year - dob.year,
                gender=gender,
                date_of_birth=dob,
                primary_physician_id=physician.id
            )
            self.session.add(patient)
            patients_list.append(patient)
            
            # Nested clinical data
            # Admissions
            adm_date = base_date - timedelta(days=random.randint(30, 90))
            dis_date = adm_date + timedelta(days=random.randint(2, 7))
            admission = Admission(
                patient_id=patient.id,
                hospital_id=hospital.id,
                department_id=dept.id,
                admit_date=adm_date,
                reason="Congestive Heart Failure" if random.random() < disease_prevalence else "Routine Monitoring",
                status="discharged"
            )
            self.session.add(admission)
            await self.session.flush()

            discharge = Discharge(
                admission_id=admission.id,
                discharge_date=dis_date,
                diagnosis_at_discharge="Congestive Heart Failure resolved" if random.random() < disease_prevalence else "Routine Monitoring complete",
                status="discharged"
            )
            self.session.add(discharge)

            # Diagnoses
            if random.random() < disease_prevalence:
                diag = Diagnosis(
                    patient_id=patient.id,
                    admission_id=admission.id,
                    icd_code="I50.9",
                    description="Heart failure, unspecified",
                    diagnosed_date=adm_date.date()
                )
                self.session.add(diag)
            
            # Vitals
            hr_val = 110 if random.random() < vital_anomaly_rate else 75
            sbp = 145 if random.random() < vital_anomaly_rate else 120
            dbp = 95 if random.random() < vital_anomaly_rate else 80
            spo2 = 91 if random.random() < vital_anomaly_rate else 98

            self.session.add(HeartRate(patient_id=patient.id, value=hr_val, recorded_at=base_date))
            self.session.add(BloodPressure(patient_id=patient.id, systolic=sbp, diastolic=dbp, recorded_at=base_date))
            self.session.add(OxygenSaturation(patient_id=patient.id, value=spo2, recorded_at=base_date))
            self.session.add(Glucose(patient_id=patient.id, value=110.0, recorded_at=base_date))
            self.session.add(BMI(patient_id=patient.id, value=27.5, recorded_at=base_date))

            # Lab Results
            self.session.add(LabResult(patient_id=patient.id, lab_test_id=lab_test.id, value="6.2", numeric_value=6.2, status="normal", recorded_at=base_date))

            # Medications
            med = Medication(
                name="Carvedilol",
                ndc_code=f"NDC-{uuid4().hex[:8].upper()}",
                description="Beta blocker for heart failure"
            )
            self.session.add(med)
            await self.session.flush()

            order = MedicationOrder(
                patient_id=patient.id,
                medication_id=med.id,
                prescriber_id=physician.id,
                start_date=base_date,
                dosage="6.25mg",
                frequency="BID",
                status="active"
            )
            self.session.add(order)
            await self.session.flush()

            self.session.add(MedicationAdherence(
                patient_id=patient.id,
                order_id=order.id,
                adherence_rate=0.85,
                measured_date=base_date
            ))

            # Appointments
            self.session.add(Appointment(
                patient_id=patient.id,
                physician_id=physician.id,
                department_id=dept.id,
                scheduled_time=base_date + timedelta(days=7),
                status="scheduled"
            ))

            # Lifestyle
            self.session.add(ActivityLog(patient_id=patient.id, steps_count=6500, recorded_date=base_date.date()))
            self.session.add(SleepLog(patient_id=patient.id, duration_hours=7.2, recorded_date=base_date.date()))

            # Wearables
            dev = WearableDevice(
                patient_id=patient.id,
                device_type="SmartWatch",
                model="Charge 5",
                serial_number=f"SN-{uuid4().hex[:10].upper()}",
                registered_at=base_date
            )
            self.session.add(dev)
            await self.session.flush()
            self.session.add(DeviceReading(device_id=dev.id, metric_type="HeartRate", value=76.0, recorded_at=base_date))

            # Clinical Events
            self.session.add(PatientEvent(
                patient_id=patient.id,
                event_type_id=e_type.id,
                severity_id=e_sev.id,
                source_id=e_src.id,
                payload={"description": "Clinical event snapshot"}
            ))

            # Predictions
            risk_score = 0.78 if random.random() < disease_prevalence else 0.22
            prediction = RiskPrediction(
                patient_id=patient.id,
                model_id=model.id,
                risk_score=risk_score,
                classification="HIGH" if risk_score > 0.5 else "LOW",
                generated_at=base_date
            )
            self.session.add(prediction)
            await self.session.flush()

            # SHAP Explanations
            shap = ShapExplanation(
                prediction_id=prediction.id,
                shapley_values={"age": 0.05, "heart_rate": 0.12, "systolic_bp": 0.08},
                base_value=0.20
            )
            self.session.add(shap)

            # Recommendations & Decisions
            rec = Recommendation(
                patient_id=patient.id,
                prediction_id=prediction.id,
                risk_level_trigger="HIGH" if risk_score > 0.5 else "LOW",
                status="completed" if random.random() < 0.7 else "pending",
                created_at=base_date
            )
            self.session.add(rec)
            await self.session.flush()

            action = RecommendationAction(
                recommendation_id=rec.id,
                action_type="MEDICATION_ADJUSTMENT",
                description="Increase Carvedilol dosage to 12.5mg BID",
                urgency="HIGH",
                confidence_score=0.90
            )
            self.session.add(action)

        # Flushes all inserts
        await self.session.flush()

        # Compute checksum and metadata for dataset version
        checksum_payload = f"cohort-{num_patients}-{version_str}-{random.random()}".encode('utf-8')
        checksum_str = hashlib.sha256(checksum_payload).hexdigest()

        dataset_meta = {
            "version": version_str,
            "patient_count": num_patients,
            "disease_prevalence": disease_prevalence,
            "vital_anomaly_rate": vital_anomaly_rate,
            "feature_schema": ["age", "gender", "systolic_bp", "diastolic_bp", "heart_rate", "spo2", "bmi", "hba1c"],
            "missing_statistics": {"spo2": 0.02, "bmi": 0.05}
        }

        # Select a valid experiment to bind to (or create a dummy one)
        exp_query = select(Experiment).limit(1)
        exp_res = await self.session.execute(exp_query)
        dummy_exp = exp_res.scalars().first()
        if not dummy_exp:
            dummy_exp = Experiment(name=f"Cohort Experiment-{uuid4().hex[:6]}", description="Baseline benchmark run context")
            self.session.add(dummy_exp)
            await self.session.flush()

        dataset_version = DatasetVersion(
            experiment_id=dummy_exp.id,
            version_string=version_str,
            file_path=f"local://datasets/cohort_{version_str}.parquet",
            record_count=num_patients,
            metadata_json=dataset_meta
        )
        self.session.add(dataset_version)
        await self.session.flush()

        return dataset_version
