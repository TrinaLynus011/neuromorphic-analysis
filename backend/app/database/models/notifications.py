from sqlalchemy import Column, String, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from app.database.models.base import Base, UUIDMixin, TimestampMixin

class Notification(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "notifications"
    __table_args__ = {"comment": "Pending or outbound notification queues"}

    patient_id = Column(ForeignKey("clinical_patients.id", ondelete="CASCADE"), nullable=False, index=True, comment="Patient reference")
    message = Column(Text, nullable=False, comment="Content of the notification message")
    channels = Column(JSON, nullable=False, comment="Target delivery channels, e.g. ['SMS', 'EMAIL']")
    status = Column(String(50), default="pending", nullable=False, comment="pending, sent, failed")
    created_at = Column(DateTime(timezone=True), index=True, nullable=False, comment="Generation timestamp")

    history = relationship("NotificationHistory", back_populates="notification", cascade="all, delete-orphan")

class NotificationHistory(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "notifications_history"
    __table_args__ = {"comment": "Audit history logs of sent notifications"}

    notification_id = Column(ForeignKey("notifications.id", ondelete="CASCADE"), nullable=False, index=True, comment="Notification parent reference")
    sent_at = Column(DateTime(timezone=True), nullable=False, comment="Timestamp notification was transmitted")
    channel_used = Column(String(50), nullable=False, comment="Channel used (SMS/EMAIL/PAGER)")
    delivery_status = Column(String(50), nullable=False, comment="E.g. delivered, failed, bounced")

    notification = relationship("Notification", back_populates="history")
