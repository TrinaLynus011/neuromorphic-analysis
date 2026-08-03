from sqlalchemy import Column, String, ForeignKey, DateTime, Double, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class WearableDevice(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "wearable_devices"
    __table_args__ = {"comment": "Registered patient wearable devices (Fitbit, Apple Watch, etc.)"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    device_type = Column(String(50), nullable=False, comment="E.g. Smart Watch, Ring, Pulse Oximeter")
    model = Column(String(100), nullable=False, comment="Brand/Model name")
    serial_number = Column(String(100), unique=True, index=True, nullable=False, comment="Device serial identifier")
    registered_at = Column(DateTime(timezone=True), nullable=False, comment="Registration timestamp")

    patient = relationship("Patient", back_populates="wearable_devices")
    readings = relationship("DeviceReading", back_populates="device", cascade="all, delete-orphan")

class DeviceReading(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "wearables_readings"
    __table_args__ = {"comment": "Raw high-frequency telemetry logs from wearable sensors"}

    device_id = Column(ForeignKey("wearable_devices.id", ondelete="CASCADE"), nullable=False, index=True, comment="Device reference")
    metric_type = Column(String(50), index=True, nullable=False, comment="E.g. heart_rate, spo2, steps")
    value = Column(Double, nullable=False, comment="Logged sensor reading")
    recorded_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Sensor recording timestamp")

    device = relationship("WearableDevice", back_populates="readings")
