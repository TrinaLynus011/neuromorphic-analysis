from datetime import datetime, timezone, timedelta
from typing import Dict, Any

class DshprfResilienceManager:
    """
    Resilience & Disaster Recovery Manager:
    - Implements Circuit Breaker state machines (Closed, Open, Half-Open).
    - Coordinates point-in-time backup simulations.
    - Tracks geo-replication status and Business Continuity parameters.
    """

    def __init__(self):
        # In-memory store for circuit states: {service_name: {"state": "CLOSED", "failures": 0, "last_transition": datetime}}
        self._circuit_states = {}

    def execute_with_circuit_breaker(
        self, service_name: str, request_succeeds: bool
    ) -> Dict[str, Any]:
        """
        Processes a call through a circuit breaker.
        Fails fast if state is OPEN. Transitions back to CLOSED upon recovery probe.
        """
        now = datetime.now(timezone.utc)
        state_record = self._circuit_states.setdefault(
            service_name,
            {"state": "CLOSED", "failures": 0, "last_transition": now}
        )

        state = state_record["state"]
        failures = state_record["failures"]

        # Check transition from OPEN to HALF_OPEN (after 10 seconds cooldown)
        if state == "OPEN":
            cooldown_period = timedelta(seconds=10)
            if now - state_record["last_transition"] > cooldown_period:
                state = "HALF_OPEN"
                state_record["state"] = "HALF_OPEN"
                state_record["last_transition"] = now

        # Handle request outcome
        if state == "OPEN":
            return {
                "service_name": service_name,
                "circuit_state": "OPEN",
                "request_executed": False,
                "outcome": "FAST_FAIL"
            }

        if request_succeeds:
            if state == "HALF_OPEN":
                # Probe succeeded, close the circuit
                state = "CLOSED"
                state_record["state"] = "CLOSED"
                state_record["failures"] = 0
                state_record["last_transition"] = now
            else:
                # Normal closed behavior: reset count gradually
                state_record["failures"] = max(0, failures - 1)
            
            return {
                "service_name": service_name,
                "circuit_state": state,
                "request_executed": True,
                "outcome": "SUCCESS"
            }
        else:
            # Request failed
            failures += 1
            state_record["failures"] = failures
            
            # Open circuit if failures threshold exceeded (e.g. 3 failures)
            if failures >= 3:
                state = "OPEN"
                state_record["state"] = "OPEN"
                state_record["last_transition"] = now

            return {
                "service_name": service_name,
                "circuit_state": state,
                "request_executed": True,
                "outcome": "FAILURE"
            }

    def simulate_geo_replication(
        self, backup_name: str, db_size_mb: float = 250.0
    ) -> Dict[str, Any]:
        """
        Simulates POINT-IN-TIME geo-replication backup logs.
        Estimates recovery benchmarks (RTO, RPO).
        """
        now = datetime.now(timezone.utc)
        
        # Simulated point-in-time parameters: RTO=5 min, RPO=1 min
        rto_minutes = 5.0
        rpo_minutes = 1.0

        return {
            "backup_name": backup_name,
            "backup_size_mb": db_size_mb,
            "geo_replication_targets": ["GCP-US-EAST4", "GCP-US-CENTRAL1"],
            "status": "GEO_REPLICATED",
            "recovery_point_objective_target_min": rpo_minutes,
            "recovery_time_objective_target_min": rto_minutes,
            "simulated_restore_time_sec": 45.5,
            "timestamp": now.isoformat()
        }
