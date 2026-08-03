from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.repositories.edge_repo import EdgeRepository
from app.services.edge_security import EdgeSecurityService
from app.services.edge_energy import EdgeEnergyService
from app.services.edge_twin import EdgeTwinService
from app.services.edge_event_processor import EdgeEventProcessor
from app.services.edge_sync import EdgeSyncService
from app.services.edge_runtime import EdgeRuntimeService

router = APIRouter(prefix="/edge", tags=["DCEI Edge Framework"])

# =========================================================================
# PYDANTIC SCHEMAS
# =========================================================================

class RegisterDeviceRequest(BaseModel):
    device_name: str
    device_type: str
    serial_number: str
    firmware_version: str
    patient_id: Optional[UUID] = None

class SyncRequest(BaseModel):
    device_id: UUID
    sync_direction: str = "INBOUND" # INBOUND, OUTBOUND
    incoming_events: List[Dict[str, Any]] = []
    hospital_sync: bool = False
    federated_sync: bool = False
    cloud_twin_state: Optional[Dict[str, Any]] = None

class InferRequest(BaseModel):
    device_id: UUID
    input_features: Dict[str, Any]
    framework: str = "tflite"
    offline_mode: bool = False

# =========================================================================
# ENDPOINTS
# =========================================================================

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_device(
    data: RegisterDeviceRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /edge/register
    Registers a new edge node, creating cryptographic keys and security configuration.
    """
    try:
        repo = EdgeRepository(session)
        security_svc = EdgeSecurityService(repo)
        energy_svc = EdgeEnergyService(repo)
        twin_svc = EdgeTwinService(repo)
        event_proc = EdgeEventProcessor()
        sync_svc = EdgeSyncService(repo)

        runtime = EdgeRuntimeService(repo, security_svc, energy_svc, twin_svc, event_proc, sync_svc)

        device = await runtime.register_device(
            device_name=data.device_name,
            device_type=data.device_type,
            serial_number=data.serial_number,
            firmware_version=data.firmware_version,
            patient_id=data.patient_id
        )

        return {
            "status": "success",
            "device_id": str(device.id),
            "device_name": device.device_name,
            "device_type": device.device_type,
            "serial_number": device.serial_number,
            "status_indicator": device.status,
            "hardware_security_token": device.hardware_security_token
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/sync", status_code=status.HTTP_200_OK)
async def synchronize_edge_data(
    data: SyncRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /edge/sync
    Pushes local edge event queue to the server and synchronizes patient digital twins.
    """
    try:
        repo = EdgeRepository(session)
        sync_svc = EdgeSyncService(repo)
        twin_svc = EdgeTwinService(repo)

        # Execute event synchronization
        sync_res = await sync_svc.execute_sync(
            device_id=data.device_id,
            sync_direction=data.sync_direction,
            incoming_events=data.incoming_events,
            hospital_sync=data.hospital_sync,
            federated_sync=data.federated_sync
        )

        # Digital Twin Synchronization
        device = await repo.get_by_id(data.device_id)
        twin_res = None
        if device and device.patient_id:
            twin_res = await twin_svc.synchronize_twin(
                patient_id=device.patient_id,
                cloud_twin_state=data.cloud_twin_state
            )

        return {
            "sync_results": sync_res,
            "digital_twin_results": twin_res
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Sync execution failed: {str(e)}"
        )


@router.get("/status", status_code=status.HTTP_200_OK)
async def get_edge_status(
    device_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /edge/status
    Retrieves status metrics and connectivity health for a specific device.
    """
    repo = EdgeRepository(session)
    device = await repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Edge device with ID {device_id} not found."
        )

    active_sess = await repo.get_active_session(device_id)
    
    return {
        "device_id": str(device.id),
        "device_name": device.device_name,
        "status": device.status,
        "last_seen_at": device.last_seen_at.isoformat() if device.last_seen_at else None,
        "active_session": {
            "session_id": str(active_sess.id),
            "status": active_sess.status,
            "start_time": active_sess.start_time.isoformat()
        } if active_sess else None
    }


@router.get("/devices", status_code=status.HTTP_200_OK)
async def list_registered_devices(
    limit: int = 100,
    offset: int = 0,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /edge/devices
    Lists all registered edge nodes on this hospital server.
    """
    repo = EdgeRepository(session)
    devices = await repo.list_devices(limit=limit, offset=offset)
    return [
        {
            "device_id": str(d.id),
            "device_name": d.device_name,
            "device_type": d.device_type,
            "serial_number": d.serial_number,
            "status": d.status,
            "last_seen_at": d.last_seen_at.isoformat() if d.last_seen_at else None
        }
        for d in devices
    ]


@router.get("/events", status_code=status.HTTP_200_OK)
async def list_edge_events(
    limit: int = 100,
    offset: int = 0,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /edge/events
    Returns a lists of synced/offline events logged on edge nodes.
    """
    repo = EdgeRepository(session)
    events = await repo.list_events(limit=limit, offset=offset)
    return [
        {
            "event_id": str(e.id),
            "device_id": str(e.device_id),
            "patient_id": str(e.patient_id) if e.patient_id else None,
            "event_type": e.event_type,
            "severity": e.severity,
            "payload": e.payload,
            "sync_status": e.sync_status,
            "local_timestamp": e.local_timestamp.isoformat()
        }
        for e in events
    ]


@router.post("/infer", status_code=status.HTTP_200_OK)
async def execute_edge_inference(
    data: InferRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /edge/infer
    Triggers local/edge inference simulation with the specified framework.
    """
    try:
        repo = EdgeRepository(session)
        security_svc = EdgeSecurityService(repo)
        energy_svc = EdgeEnergyService(repo)
        twin_svc = EdgeTwinService(repo)
        event_proc = EdgeEventProcessor()
        sync_svc = EdgeSyncService(repo)

        runtime = EdgeRuntimeService(repo, security_svc, energy_svc, twin_svc, event_proc, sync_svc)

        result = await runtime.execute_local_inference(
            device_id=data.device_id,
            input_features=data.input_features,
            framework=data.framework,
            offline_mode=data.offline_mode
        )
        return result
    except PermissionError as pe:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(pe)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Inference execution failed: {str(e)}"
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def get_device_health(
    device_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /edge/health
    Logs mock diagnostic health state and returns the current status.
    """
    repo = EdgeRepository(session)
    device = await repo.get_by_id(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Edge device with ID {device_id} not found."
        )

    # Log and fetch health
    now = datetime.now(timezone.utc)
    health = await repo.log_device_health(
        device_id=device_id,
        cpu_usage_pct=18.5,
        memory_usage_pct=42.0,
        storage_usage_pct=12.8,
        status_indicator="HEALTHY",
        temperature_c=36.4,
        uptime_seconds=3600,
        timestamp=now
    )

    return {
        "device_id": str(device_id),
        "cpu_usage_pct": health.cpu_usage_pct,
        "memory_usage_pct": health.memory_usage_pct,
        "storage_usage_pct": health.storage_usage_pct,
        "status_indicator": health.status_indicator,
        "temperature_c": health.temperature_c,
        "uptime_seconds": health.uptime_seconds,
        "timestamp": health.timestamp.isoformat()
    }
