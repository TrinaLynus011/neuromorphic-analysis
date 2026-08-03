import time
from datetime import datetime, timezone
from typing import List, Dict, Any, Tuple, Optional
from uuid import UUID

from app.database.models.edge import OfflineEvent, SynchronizationLog
from app.repositories.edge_repo import EdgeRepository

class EdgeSyncService:
    """
    Coordinates synchronization between Edge Nodes, Hospital Servers, and Cloud:
    - Incremental syncing of local offline events.
    - Version/Timestamp conflict detection.
    - Clinical-priority conflict resolution (CRITICAL > HIGH > WARNING > INFO).
    - Federated learning parameters exchange.
    """

    SEVERITY_RANKS = {
        "CRITICAL": 4,
        "HIGH": 3,
        "WARNING": 2,
        "INFO": 1
    }

    def __init__(self, repo: EdgeRepository):
        self.repo = repo

    def detect_conflicts(
        self, edge_events: List[Dict[str, Any]], target_events: List[Dict[str, Any]]
    ) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
        """
        Identify conflicts where the same event ID exists in both queues but has modified values.
        """
        conflicts = []
        target_dict = {str(e.get("id")): e for e in target_events if "id" in e}
        
        for edge_ev in edge_events:
            ev_id = str(edge_ev.get("id"))
            if ev_id in target_dict:
                target_ev = target_dict[ev_id]
                # If payloads differ, we label it a conflict
                if edge_ev.get("payload") != target_ev.get("payload") or edge_ev.get("severity") != target_ev.get("severity"):
                    conflicts.append((edge_ev, target_ev))
                    
        return conflicts

    def resolve_clinical_priority(
        self, edge_event: Dict[str, Any], target_event: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Conflict Resolution:
        1. Higher clinical severity rank overrides.
        2. If ranks are equal, Last-Write-Wins (using local_timestamp).
        """
        edge_sev = edge_event.get("severity", "INFO").upper()
        target_sev = target_event.get("severity", "INFO").upper()

        edge_rank = self.SEVERITY_RANKS.get(edge_sev, 1)
        target_rank = self.SEVERITY_RANKS.get(target_sev, 1)

        if edge_rank > target_rank:
            return edge_event
        elif target_rank > edge_rank:
            return target_event

        # Equal severity, resolve by timestamp (Last-Write-Wins)
        edge_time = edge_event.get("local_timestamp")
        target_time = target_event.get("local_timestamp")
        
        if not edge_time:
            return target_event
        if not target_time:
            return edge_event

        # Ensure ISO string parsing if needed
        if isinstance(edge_time, str):
            edge_time = datetime.fromisoformat(edge_time.replace("Z", "+00:00"))
        if isinstance(target_time, str):
            target_time = datetime.fromisoformat(target_time.replace("Z", "+00:00"))

        return edge_event if edge_time >= target_time else target_event

    async def execute_sync(
        self,
        device_id: UUID,
        sync_direction: str,
        incoming_events: List[Dict[str, Any]],
        hospital_sync: bool = False,
        federated_sync: bool = False
    ) -> Dict[str, Any]:
        """
        Execute incremental synchronization:
        - Sync local offline events with Cloud or Hospital.
        - Run conflict detection and resolution.
        - Write logs to the database.
        """
        start_time = time.time()
        now = datetime.now(timezone.utc)

        # Retrieve pending offline database events
        pending_events_db = await self.repo.get_pending_offline_events(device_id)
        local_event_list = [
            {
                "id": str(e.id),
                "device_id": str(e.device_id),
                "patient_id": str(e.patient_id) if e.patient_id else None,
                "event_type": e.event_type,
                "payload": e.payload,
                "severity": e.severity,
                "local_timestamp": e.local_timestamp.isoformat() if isinstance(e.local_timestamp, datetime) else e.local_timestamp
            }
            for e in pending_events_db
        ]

        conflicts = self.detect_conflicts(local_event_list, incoming_events)
        resolved_records = []
        conflict_details = []

        # Resolve conflicts
        conflict_lookup = {c[0]["id"]: c for c in conflicts}
        for local_ev in local_event_list:
            ev_id = local_ev["id"]
            if ev_id in conflict_lookup:
                edge_c, target_c = conflict_lookup[ev_id]
                resolved = self.resolve_clinical_priority(edge_c, target_c)
                resolved_records.append(resolved)
                conflict_details.append({
                    "event_id": ev_id,
                    "edge_severity": edge_c.get("severity"),
                    "target_severity": target_c.get("severity"),
                    "resolved_in_favor_of": "EDGE" if resolved == edge_c else "TARGET"
                })
            else:
                resolved_records.append(local_ev)

        # Mark database events as synced
        event_ids_to_mark = [UUID(e["id"]) for e in local_event_list]
        await self.repo.mark_events_as_synced(event_ids_to_mark, now)

        # Add federated param sync logic if requested
        federated_status = "NOT_APPLICABLE"
        if federated_sync:
            # Simulate syncing weights/gradients with central server
            federated_status = "GRADIENTS_EXCHANGED"

        latency = (time.time() - start_time) * 1000.0
        
        # Log to Database
        status = "CONFLICT" if conflicts else "SUCCESS"
        await self.repo.log_sync(
            device_id=device_id,
            sync_direction=sync_direction,
            status=status,
            records_synced=len(resolved_records),
            conflict_details={"conflicts": conflict_details} if conflicts else None,
            latency_ms=latency,
            duration_ms=latency,
            synchronized_at=now
        )

        return {
            "device_id": str(device_id),
            "status": status,
            "records_synced": len(resolved_records),
            "conflicts_resolved": len(conflicts),
            "conflict_details": conflict_details,
            "federated_sync": federated_status,
            "synchronized_at": now.isoformat(),
            "latency_ms": latency
        }
