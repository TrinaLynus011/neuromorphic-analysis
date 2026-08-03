from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.edge import (
    EdgeDevice,
    EdgeSession,
    OfflineEvent,
    SynchronizationLog,
    DeviceHealth,
    BatteryMetric
)

class EdgeRepository(BaseRepository[EdgeDevice]):
    """
    Repository for all edge-related database operations.
    Inherits BaseRepository and provides specific data access logic for DCEI.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=EdgeDevice, session=session)

    async def get_device_by_serial(self, serial_number: str) -> Optional[EdgeDevice]:
        """Retrieve an edge device by its serial number."""
        query = select(self.model).filter(self.model.serial_number == serial_number)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def create_session(
        self, device_id: UUID, token: str, start_time: datetime
    ) -> EdgeSession:
        """Create a new communication session for an edge device."""
        session_obj = EdgeSession(
            device_id=device_id,
            token=token,
            status="ACTIVE",
            start_time=start_time
        )
        self.session.add(session_obj)
        await self.session.flush()
        return session_obj

    async def get_active_session(self, device_id: UUID) -> Optional[EdgeSession]:
        """Retrieve the currently active session for a device."""
        query = (
            select(EdgeSession)
            .filter(EdgeSession.device_id == device_id)
            .filter(EdgeSession.status == "ACTIVE")
            .order_by(EdgeSession.start_time.desc())
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def end_session(self, session_id: UUID, end_time: datetime) -> Optional[EdgeSession]:
        """Close an active communication session."""
        query = select(EdgeSession).filter(EdgeSession.id == session_id)
        result = await self.session.execute(query)
        session_obj = result.scalars().first()
        if session_obj:
            session_obj.status = "EXPIRED"
            session_obj.end_time = end_time
            self.session.add(session_obj)
            await self.session.flush()
        return session_obj

    async def save_offline_event(
        self,
        device_id: UUID,
        patient_id: Optional[UUID],
        event_type: str,
        payload: dict,
        severity: str,
        local_timestamp: datetime,
        sync_status: str = "PENDING"
    ) -> OfflineEvent:
        """Store a deferred offline event from an edge device."""
        event = OfflineEvent(
            device_id=device_id,
            patient_id=patient_id,
            event_type=event_type,
            payload=payload,
            severity=severity,
            local_timestamp=local_timestamp,
            sync_status=sync_status
        )
        self.session.add(event)
        await self.session.flush()
        return event

    async def get_pending_offline_events(self, device_id: UUID) -> List[OfflineEvent]:
        """Fetch all offline events pending synchronization for a device."""
        query = (
            select(OfflineEvent)
            .filter(OfflineEvent.device_id == device_id)
            .filter(OfflineEvent.sync_status == "PENDING")
            .order_by(OfflineEvent.local_timestamp.asc())
        )
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def mark_events_as_synced(
        self, event_ids: List[UUID], sync_timestamp: datetime
    ) -> None:
        """Mark a list of offline events as synchronized."""
        if not event_ids:
            return
        stmt = (
            update(OfflineEvent)
            .where(OfflineEvent.id.in_(event_ids))
            .values(sync_status="SYNCED", synced_at=sync_timestamp)
        )
        await self.session.execute(stmt)
        await self.session.flush()

    async def log_sync(
        self,
        device_id: UUID,
        sync_direction: str,
        status: str,
        records_synced: int,
        conflict_details: Optional[dict],
        latency_ms: float,
        duration_ms: float,
        synchronized_at: datetime
    ) -> SynchronizationLog:
        """Log the result of a synchronization operation."""
        log = SynchronizationLog(
            device_id=device_id,
            sync_direction=sync_direction,
            status=status,
            records_synced=records_synced,
            conflict_details=conflict_details,
            latency_ms=latency_ms,
            duration_ms=duration_ms,
            synchronized_at=synchronized_at
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def log_device_health(
        self,
        device_id: UUID,
        cpu_usage_pct: float,
        memory_usage_pct: float,
        storage_usage_pct: float,
        status_indicator: str,
        temperature_c: float,
        uptime_seconds: int,
        timestamp: datetime
    ) -> DeviceHealth:
        """Record device health and diagnostic telemetry."""
        health = DeviceHealth(
            device_id=device_id,
            cpu_usage_pct=cpu_usage_pct,
            memory_usage_pct=memory_usage_pct,
            storage_usage_pct=storage_usage_pct,
            status_indicator=status_indicator,
            temperature_c=temperature_c,
            uptime_seconds=uptime_seconds,
            timestamp=timestamp
        )
        self.session.add(health)
        await self.session.flush()
        return health

    async def log_battery_metric(
        self,
        device_id: UUID,
        battery_level_pct: float,
        battery_status: str,
        estimated_time_remaining_mins: Optional[int],
        power_draw_milliwatts: float,
        cpu_energy_microjoules: float,
        radio_energy_microjoules: float,
        sensor_energy_microjoules: float,
        sleep_mode_pct: float,
        timestamp: datetime
    ) -> BatteryMetric:
        """Log battery metrics and simulated energy consumption profiling."""
        metric = BatteryMetric(
            device_id=device_id,
            battery_level_pct=battery_level_pct,
            battery_status=battery_status,
            estimated_time_remaining_mins=estimated_time_remaining_mins,
            power_draw_milliwatts=power_draw_milliwatts,
            cpu_energy_microjoules=cpu_energy_microjoules,
            radio_energy_microjoules=radio_energy_microjoules,
            sensor_energy_microjoules=sensor_energy_microjoules,
            sleep_mode_pct=sleep_mode_pct,
            timestamp=timestamp
        )
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def list_devices(self, limit: int = 100, offset: int = 0) -> List[EdgeDevice]:
        """List registered edge devices."""
        return await self.list_all(limit=limit, offset=offset)

    async def list_events(self, limit: int = 100, offset: int = 0) -> List[OfflineEvent]:
        """List recent offline events across devices."""
        query = select(OfflineEvent).order_by(OfflineEvent.local_timestamp.desc()).limit(limit).offset(offset)
        result = await self.session.execute(query)
        return list(result.scalars().all())
