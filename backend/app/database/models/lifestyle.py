from sqlalchemy import Column, String, ForeignKey, Integer, Double, Date, DateTime
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class ActivityLog(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lifestyle_activity"
    __table_args__ = {"comment": "Daily patient physical activity logs"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    steps_count = Column(Integer, default=0, nullable=False, comment="Steps count")
    active_minutes = Column(Integer, default=0, nullable=False, comment="Total active duration")
    calories_burned = Column(Double, default=0.0, nullable=False, comment="Estimated calories burned")
    recorded_date = Column(Date, index=True, nullable=False, comment="Date of activity log")

    patient = relationship("Patient", back_populates="activity_logs")

class SleepLog(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lifestyle_sleep"
    __table_args__ = {"comment": "Daily patient sleep profiles"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    duration_hours = Column(Double, nullable=False, comment="Total sleep hours")
    deep_sleep_hours = Column(Double, nullable=True, comment="Total deep sleep duration")
    quality_score = Column(Integer, nullable=True, comment="Subjective quality score (1-100)")
    recorded_date = Column(Date, index=True, nullable=False, comment="Date of sleep log")

    patient = relationship("Patient", back_populates="sleep_logs")

class NutritionLog(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "lifestyle_nutrition"
    __table_args__ = {"comment": "Daily nutritional intake records"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    calorie_intake = Column(Double, nullable=False, comment="Calorie intake")
    protein_g = Column(Double, nullable=True, comment="Protein grams")
    carbs_g = Column(Double, nullable=True, comment="Carbohydrates grams")
    fat_g = Column(Double, nullable=True, comment="Fat grams")
    recorded_date = Column(Date, index=True, nullable=False, comment="Date of nutrition log")

    patient = relationship("Patient", back_populates="nutrition_logs")
