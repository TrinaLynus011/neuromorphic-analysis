from datetime import datetime, timezone
from typing import Dict, Any, Optional
from uuid import UUID

from app.database.models.edge import BatteryMetric
from app.repositories.edge_repo import EdgeRepository

class EdgeEnergyService:
    """
    Tracks and profiles edge device energy consumption:
    - Estimating battery usage and time remaining.
    - Calculating transmission and inference energy costs.
    - Adaptive power-saving modes recommendation.
    """

    def __init__(self, repo: EdgeRepository):
        self.repo = repo

    def calculate_inference_cost(
        self, framework: str, cpu_duration_ms: float
    ) -> float:
        """
        Calculate inference energy cost in microjoules.
        Estimation: CPU draws ~150 mW during execution.
        """
        # energy (uJ) = power (mW) * time (ms)
        power_consumption_mw = 150.0
        if framework.lower() == "tflite":
            power_consumption_mw = 80.0
        elif framework.lower() == "openvino":
            power_consumption_mw = 250.0
        elif framework.lower() == "onnx":
            power_consumption_mw = 120.0

        return power_consumption_mw * cpu_duration_ms

    def calculate_transmission_cost(
        self, bytes_count: int, network_type: str = "WIFI"
    ) -> float:
        """
        Calculate data synchronization communication energy cost in microjoules.
        Estimation: WiFi ~500 mW active; BLE ~40 mW active.
        """
        transmission_speed_bps = 5_000_000 if network_type == "WIFI" else 200_000
        active_power_mw = 500.0 if network_type == "WIFI" else 40.0
        
        # duration (sec) = bits / speed
        duration_sec = (bytes_count * 8) / transmission_speed_bps
        duration_ms = duration_sec * 1000.0
        
        return active_power_mw * duration_ms

    def determine_power_mode(
        self, battery_level_pct: float, temperature_c: float
    ) -> str:
        """
        Adaptive Scheduling Power Saving Modes.
        Modes: NORMAL, POWER_SAVING, CRITICAL_SUSPEND.
        """
        if battery_level_pct < 15.0 or temperature_c > 45.0:
            return "CRITICAL_SUSPEND"
        elif battery_level_pct < 35.0 or temperature_c > 40.0:
            return "POWER_SAVING"
        return "NORMAL"

    async def log_energy_telemetry(
        self,
        device_id: UUID,
        battery_level_pct: float,
        battery_status: str,
        cpu_duration_ms: float,
        sync_bytes: int,
        framework: str,
        network_type: str = "WIFI",
        temperature_c: float = 36.5
    ) -> BatteryMetric:
        """Calculates, logs, and stores detailed battery metrics to the database."""
        cpu_energy = self.calculate_inference_cost(framework, cpu_duration_ms)
        radio_energy = self.calculate_transmission_cost(sync_bytes, network_type)
        sensor_energy = 50.0 # Base constant sensor reading cost
        
        total_energy_uj = cpu_energy + radio_energy + sensor_energy
        # convert uJ to power draw (mW) for current interval
        power_draw_mw = total_energy_uj / 1000.0 # simple normalized value
        
        # Estimate remaining minutes based on discharge rate (approximate)
        if battery_status == "CHARGING":
            time_remaining = int((100.0 - battery_level_pct) * 3.0) # 3 min per %
        else:
            discharge_coefficient = 1.2 if battery_level_pct > 50 else 0.8
            time_remaining = int(battery_level_pct * 8.0 * discharge_coefficient)

        # Sleep mode percentage allocation
        power_mode = self.determine_power_mode(battery_level_pct, temperature_c)
        sleep_mode_pct = 95.0 if power_mode == "CRITICAL_SUSPEND" else (60.0 if power_mode == "POWER_SAVING" else 10.0)

        now = datetime.now(timezone.utc)
        return await self.repo.log_battery_metric(
            device_id=device_id,
            battery_level_pct=battery_level_pct,
            battery_status=battery_status,
            estimated_time_remaining_mins=time_remaining,
            power_draw_milliwatts=power_draw_mw,
            cpu_energy_microjoules=cpu_energy,
            radio_energy_microjoules=radio_energy,
            sensor_energy_microjoules=sensor_energy,
            sleep_mode_pct=sleep_mode_pct,
            timestamp=now
        )
