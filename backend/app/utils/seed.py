import asyncio
import sys
import uuid
from datetime import datetime, timezone, date, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Import models
from app.database.models import Base
from app.database.models.auth import Role, User, Permission
from app.database.models.clinical import Hospital, Department, PrimaryPhysician, Patient, Admission
from app.database.models.vitals import HeartRate, BloodPressure
from app.database.models.prediction import PredictionModel, RiskPrediction
from app.core.config.settings import settings
from app.core.logging.logger import logger

async def seed_data():
    logger.info("Initializing database connection for seeding...")
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            logger.info("Starting data seed transaction...")

            # 1. Seed Permissions
            read_patient = Permission(name="read_patient", description="Read patient health profile data")
            write_vitals = Permission(name="write_vitals", description="Log physiological telemetry values")
            session.add_all([read_patient, write_vitals])
            await session.flush()

            # 2. Seed Roles
            physician_role = Role(name="physician", description="Licensed Clinical Physician")
            physician_role.permissions.append(read_patient)
            physician_role.permissions.append(write_vitals)
            session.add(physician_role)
            await session.flush()

            # 3. Seed Users
            admin_user = User(
                email="doctor.house@neucareflow.org",
                hashed_password="pbkdf2:sha256:260000$supersecurehash", # Plaintext passwords never stored
                name="Gregory House",
                is_active=True
            )
            admin_user.roles.append(physician_role)
            session.add(admin_user)
            await session.flush()

            # 4. Seed Hospital & Departments
            hospital = Hospital(name="St. Sebastian Research Hospital", address="100 Medical Plaza, Cityville")
            session.add(hospital)
            await session.flush()

            icu_dept = Department(hospital_id=hospital.id, name="Intensive Care Unit")
            cardio_dept = Department(hospital_id=hospital.id, name="Cardiology")
            session.add_all([icu_dept, cardio_dept])
            await session.flush()

            # 5. Seed Physician
            physician = PrimaryPhysician(
                name="Gregory House",
                license_number="LIC-8901245",
                contact_number="555-019-2834"
            )
            session.add(physician)
            await session.flush()

            # 6. Seed Patient (EHR attributes)
            patient = Patient(
                patient_id="PT-90412",
                name="John Doe", # Standard application layer will encrypt this
                age=67,
                gender="Male",
                date_of_birth=date(1959, 7, 7),
                encrypted_ssn="ENCRYPTED-SSN-VALUE",
                primary_physician_id=physician.id
            )
            session.add(patient)
            await session.flush()

            # 7. Seed Active Admission
            admission = Admission(
                patient_id=patient.id,
                hospital_id=hospital.id,
                department_id=cardio_dept.id,
                admit_date=datetime.now(timezone.utc) - timedelta(days=3),
                reason="Congestive heart failure symptoms with acute dyspnea",
                status="active"
            )
            session.add(admission)
            await session.flush()

            # 8. Seed time-series vitals (Heart rate & Blood pressure)
            now = datetime.now(timezone.utc)
            hr1 = HeartRate(patient_id=patient.id, value=88, recorded_at=now - timedelta(hours=2))
            hr2 = HeartRate(patient_id=patient.id, value=94, recorded_at=now - timedelta(hours=1))
            bp = BloodPressure(patient_id=patient.id, systolic=135, diastolic=85, recorded_at=now - timedelta(hours=1))
            session.add_all([hr1, hr2, bp])
            await session.flush()

            # 9. Seed Active ML Model
            model = PredictionModel(
                name="NeuCareFlow SNN Readmission Predictor",
                version="1.0.0",
                architecture_type="spiking_neural_network",
                parameters={"threshold": 0.45, "dt": 0.001},
                is_active=True
            )
            session.add(model)
            await session.flush()

            # 10. Seed Risk Prediction
            prediction = RiskPrediction(
                patient_id=patient.id,
                model_id=model.id,
                risk_score=0.78,
                classification="HIGH",
                generated_at=now
            )
            session.add(prediction)
            await session.flush()

            await session.commit()
            logger.info("Database seeding completed successfully.")
        except Exception as e:
            await session.rollback()
            logger.error("Seeding failed, transaction rolled back.", error=str(e), exc_info=True)
            sys.exit(1)
        finally:
            await engine.dispose()

if __name__ == "__main__":
    asyncio.run(seed_data())
