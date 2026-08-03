import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from uuid import UUID

from app.database.models.digital_twin import DigitalTwin, TwinState, TwinSynchronizationLog
from app.repositories.edge_repo import EdgeRepository

class EdgeTwinService:
    """
    Manages partial Digital Twin states on edge devices:
    - Maintains local twin state cache.
    - Triggers incremental twin updates.
    - Resolves state drift and coordinates recovery.
    """

    def __init__(self, repo: EdgeRepository):
        self.repo = repo
        # Local in-memory cache for fast access
        self._local_twin_cache: Dict[UUID, Dict[str, Any]] = {}

    def get_local_cache(self, patient_id: UUID) -> Optional[Dict[str, Any]]:
        """Retrieve local twin state cache."""
        return self._local_twin_cache.get(patient_id)

    def update_local_cache(self, patient_id: UUID, state_variables: Dict[str, Any]) -> None:
        """Update local in-memory cache of twin state."""
        if patient_id not in self._local_twin_cache:
            self._local_twin_cache[patient_id] = {}
        self._local_twin_cache[patient_id].update(state_variables)

    def calculate_drift(
        self, local_state: Dict[str, Any], cloud_state: Dict[str, Any]
    ) -> float:
        """
        Calculate drift rate between local edge twin and cloud twin state.
        Values between 0.0 (aligned) and 1.0 (highly drifted).
        """
        keys = set(local_state.keys()).intersection(set(cloud_state.keys()))
        if not keys:
            return 1.0

        differences = 0.0
        for k in keys:
            v_l = local_state[k]
            v_c = cloud_state[k]
            if isinstance(v_l, (int, float)) and isinstance(v_c, (int, float)):
                if v_c != 0:
                    differences += min(abs(v_l - v_c) / abs(v_c), 1.0)
                else:
                    differences += 1.0 if v_l != 0 else 0.0
            else:
                differences += 1.0 if v_l != v_c else 0.0

        return differences / len(keys)

    async def synchronize_twin(
        self,
        patient_id: UUID,
        cloud_twin_state: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Synchronize local twin state with cloud digital twin.
        Implements incremental updates.
        """
        local_state = self.get_local_cache(patient_id) or {}
        
        if not cloud_twin_state:
            # Cloud has no updates, edge pushes local state
            return {
                "status": "ALIGNED",
                "drift_score": 0.0,
                "synced_state": local_state
            }

        drift = self.calculate_drift(local_state, cloud_twin_state)
        
        # Merge local and cloud states. In this system, clinical priority:
        # Edge local changes for active vitals overwrite cloud historical values.
        merged_state = cloud_twin_state.copy()
        merged_state.update(local_state) # Edge takes precedence for recent sensor data

        # Save to local cache
        self.update_local_cache(patient_id, merged_state)

        return {
            "status": "ALIGNED" if drift < 0.2 else "DRIFT_RECOVERED",
            "drift_score": drift,
            "synced_state": merged_state
        }

    async def recover_twin_state(
        self, patient_id: UUID, backup_snapshot: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Recover twin state from last known good backup snapshot."""
        self._local_twin_cache[patient_id] = backup_snapshot.copy()
        return {
            "status": "RECOVERED",
            "state": backup_snapshot
        }
