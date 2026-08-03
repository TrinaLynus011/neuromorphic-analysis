from sqlalchemy import Column, String, ForeignKey, DateTime, Integer, JSON, Double, Boolean
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class EdgeDevice(Base, UUIDMixin, TimestampMixin):
    """
    Registry for distributed edge devices.
    """
    __tablename__ = "edge_devices"
    __table_args__ = {"comment": "DCEI distributed edge device registry"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="SET NULL"), nullable=True, index=True, comment="Associated patient")
    device_name = Column(String(100), nullable=False)
    device_type = Column(String(50), nullable=False, comment="WEARABLE, SMARTWATCH, PULSE_OXIMETER, BEDSIDE, GATEWAY, SMARTPHONE, EMBEDDED")
    status = Column(String(50), default="REGISTERED", nullable=False, comment="REGISTERED, ACTIVE, REVOKED")
    serial_number = Column(String(100), unique=True, nullable=False)
    firmware_version = Column(String(50), nullable=False)
    hardware_security_token = Column(String(255), nullable=True)
    public_key = Column(String(1024), nullable=True)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)

    patient = relationship("Patient", back_populates="edge_devices")
    sessions = relationship("EdgeSession", back_populates="device", cascade="all, delete-orphan")
    offline_events = relationship("OfflineEvent", back_populates="device", cascade="all, delete-orphan")
    sync_logs = relationship("SynchronizationLog", back_populates="device", cascade="all, delete-orphan")
    health_metrics = relationship("DeviceHealth", back_populates="device", cascade="all, delete-orphan")
    battery_metrics = relationship("BatteryMetric", back_populates="device", cascade="all, delete-orphan")


class EdgeSession(Base, UUIDMixin, TimestampMixin):
    """
    Edge device communication and inference session manager.
    """
    __tablename__ = "edge_sessions"
    __table_args__ = {"comment": "Active sessions for edge devices"}

    device_id = Column(ForeignKey("edge_devices.id", ondelete="CASCADE"), nullable=False, index=True)
    token = Column(String(255), nullable=False)
    status = Column(String(50), default="ACTIVE", nullable=False, comment="ACTIVE, EXPIRED, TERMINATED")
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=True)

    device = relationship("EdgeDevice", back_populates="sessions")


class OfflineEvent(Base, UUIDMixin, TimestampMixin):
    """
    Events logged offline on the edge device that are queued for deferred synchronization.
    """
    __tablename__ = "edge_offline_events"
    __table_args__ = {"comment": "Deferred local events queued offline on edge"}

    device_id = Column(ForeignKey("edge_devices.id", ondelete="CASCADE"), nullable=False, index=True)
    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=True, index=True)
    event_type = Column(String(100), nullable=False, comment="VITALS, MEDICATION, WEARABLE, LIFESTYLE, ALERT, EMERGENCY, FAILURE, CONNECTIVITY")
    payload = Column(JSON, nullable=False)
    severity = Column(String(50), default="INFO", nullable=False, comment="INFO, WARNING, HIGH, CRITICAL")
    local_timestamp = Column(DateTime(timezone=True), nullable=False)
    synced_at = Column(DateTime(timezone=True), nullable=True)
    sync_status = Column(String(50), default="PENDING", nullable=False, comment="PENDING, SYNCED, CONFLICT")

    device = relationship("EdgeDevice", back_populates="offline_events")


class SynchronizationLog(Base, UUIDMixin, TimestampMixin):
    """
    Telemetry and logs for edge-to-cloud/hospital sync.
    """
    __tablename__ = "edge_sync_logs"
    __table_args__ = {"comment": "Sync execution telemetry logs"}

    device_id = Column(ForeignKey("edge_devices.id", ondelete="CASCADE"), nullable=False, index=True)
    sync_direction = Column(String(50), nullable=False, comment="INBOUND, OUTBOUND")
    status = Column(String(50), nullable=False, comment="SUCCESS, CONFLICT, FAILED")
    records_synced = Column(Integer, default=0, nullable=False)
    conflict_details = Column(JSON, nullable=True)
    latency_ms = Column(Double, default=0.0, nullable=False)
    duration_ms = Column(Double, default=0.0, nullable=False)
    synchronized_at = Column(DateTime(timezone=True), nullable=False)

    device = relationship("EdgeDevice", back_populates="sync_logs")


class DeviceHealth(Base, UUIDMixin, TimestampMixin):
    """
    Diagnostic telemetry tracking hardware metrics of the edge device.
    """
    __tablename__ = "edge_device_health"
    __table_args__ = {"comment": "Hardware diagnostic logs for edge nodes"}

    device_id = Column(ForeignKey("edge_devices.id", ondelete="CASCADE"), nullable=False, index=True)
    cpu_usage_pct = Column(Double, default=0.0, nullable=False)
    memory_usage_pct = Column(Double, default=0.0, nullable=False)
    storage_usage_pct = Column(Double, default=0.0, nullable=False)
    status_indicator = Column(String(50), default="HEALTHY", nullable=False, comment="HEALTHY, DEGRADED, CRITICAL")
    temperature_c = Column(Double, default=0.0, nullable=False)
    uptime_seconds = Column(Integer, default=0, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)

    device = relationship("EdgeDevice", back_populates="health_metrics")


class BatteryMetric(Base, UUIDMixin, TimestampMixin):
    """
    Energy profiling logs for edge devices.
    """
    __tablename__ = "edge_battery_metrics"
    __table_args__ = {"comment": "Edge battery profiles and power draw logs"}

    device_id = Column(ForeignKey("edge_devices.id", ondelete="CASCADE"), nullable=False, index=True)
    battery_level_pct = Column(Double, default=100.0, nullable=False)
    battery_status = Column(String(50), default="DISCHARGING", nullable=False, comment="CHARGING, DISCHARGING, FULL")
    estimated_time_remaining_mins = Column(Integer, nullable=True)
    power_draw_milliwatts = Column(Double, default=0.0, nullable=False)
    cpu_energy_microjoules = Column(Double, default=0.0, nullable=False)
    radio_energy_microjoules = Column(Double, default=0.0, nullable=False)
    sensor_energy_microjoules = Column(Double, default=0.0, nullable=False)
    sleep_mode_pct = Column(Double, default=0.0, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False)

    device = relationship("EdgeDevice", back_populates="battery_metrics")
