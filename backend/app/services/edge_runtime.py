import time
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from uuid import UUID

from app.database.models.edge import EdgeDevice, EdgeSession, OfflineEvent
from app.repositories.edge_repo import EdgeRepository
from app.services.edge_security import EdgeSecurityService
from app.services.edge_energy import EdgeEnergyService
from app.services.edge_twin import EdgeTwinService
from app.services.edge_event_processor import EdgeEventProcessor
from app.services.edge_sync import EdgeSyncService
from app.services.edge_tinyml import TinyMLRegistry

class EdgeRuntimeService:
    """
    Main Coordinator for Distributed Clinical Edge Intelligence (DCEI).
    Manages runtime orchestration:
    - Device Registry & Capabilities
    - Edge Sessions & Security checks
    - Inference Scheduling with TinyML models (TFLite, ONNX, OpenVINO)
    - Offline decision support & explainability
    - Telemetry tracking and synchronization
    """

    def __init__(
        self,
        repo: EdgeRepository,
        security_svc: EdgeSecurityService,
        energy_svc: EdgeEnergyService,
        twin_svc: EdgeTwinService,
        event_proc: EdgeEventProcessor,
        sync_svc: EdgeSyncService
    ):
        self.repo = repo
        self.security = security_svc
        self.energy = energy_svc
        self.twin = twin_svc
        self.event_processor = event_proc
        self.sync = sync_svc

    # =========================================================================
    # DEVICE REGISTRY & CAPABILITY MANAGEMENT
    # =========================================================================

    def get_device_capabilities(self, device_type: str) -> Dict[str, Any]:
        """
        Device Capability Manager: Define what each Edge node is capable of executing.
        """
        dtype = device_type.upper()
        if dtype in ("WEARABLE", "FITNESS_BAND", "PULSE_OXIMETER", "BP_MONITOR"):
            return {
                "supported_frameworks": ["tflite"],
                "battery_constrained": True,
                "preferred_network": "BLE",
                "can_run_explainability": False,
                "local_kg_query": False
            }
        elif dtype in ("SMARTWATCH", "SMART_WATCH"):
            return {
                "supported_frameworks": ["tflite", "onnx"],
                "battery_constrained": True,
                "preferred_network": "WIFI",
                "can_run_explainability": False,
                "local_kg_query": False
            }
        elif dtype in ("HOSPITAL_BEDSIDE", "BEDSIDE", "MEDICAL_GATEWAY"):
            return {
                "supported_frameworks": ["tflite", "onnx", "openvino"],
                "battery_constrained": False,
                "preferred_network": "ETHERNET",
                "can_run_explainability": True,
                "local_kg_query": True
            }
        elif dtype in ("SMARTPHONE", "TABLET"):
            return {
                "supported_frameworks": ["tflite", "onnx"],
                "battery_constrained": True,
                "preferred_network": "5G",
                "can_run_explainability": True,
                "local_kg_query": True
            }
        
        # Future/Unknown Embedded Devices fallback
        return {
            "supported_frameworks": ["tflite"],
            "battery_constrained": True,
            "preferred_network": "BLE",
            "can_run_explainability": False,
            "local_kg_query": False
        }

    async def register_device(
        self,
        device_name: str,
        device_type: str,
        serial_number: str,
        firmware_version: str,
        patient_id: Optional[UUID] = None
    ) -> EdgeDevice:
        """Register a new edge device and generate security credentials."""
        existing = await self.repo.get_device_by_serial(serial_number)
        if existing:
            if existing.status == "REVOKED":
                existing.status = "REGISTERED" # Re-register revoked device
            existing.device_name = device_name
            existing.device_type = device_type
            existing.firmware_version = firmware_version
            existing.patient_id = patient_id
            await self.repo.save(existing)
            return existing

        keys = self.security.generate_device_keys(serial_number)
        
        device = EdgeDevice(
            device_name=device_name,
            device_type=device_type,
            serial_number=serial_number,
            firmware_version=firmware_version,
            patient_id=patient_id,
            status="REGISTERED",
            hardware_security_token=keys["private_key"][:16], # Mock secure token
            public_key=keys["public_key"]
        )
        await self.repo.save(device)
        return device

    # =========================================================================
    # INFERENCE SCHEDULER & OFFLINE DECISION SUPPORT
    # =========================================================================

    def evaluate_offline_decision_rules(self, input_features: Dict[str, Any]) -> List[str]:
        """
        Offline Decision Support.
        Runs deterministic rule evaluation when models aren't sufficient or connectivity is down.
        """
        recommendations = []
        hr = input_features.get("heart_rate", 75.0)
        spo2 = input_features.get("oxygen_saturation", 98.0)
        sys_bp = input_features.get("systolic_bp", 120.0)

        if hr > 110.0:
            recommendations.append("Rule triggered: Elevated heart rate. Retake vitals in 15 mins.")
        if spo2 < 93.0:
            recommendations.append("Rule triggered: Low oxygen saturation. Rest and check device placement.")
        if sys_bp > 140.0:
            recommendations.append("Rule triggered: High systolic blood pressure. Take prescribed medication.")

        return recommendations

    def generate_explainability(
        self, input_features: Dict[str, Any], risk_score: float
    ) -> Dict[str, Any]:
        """
        Explainability Preservation.
        Simulates SHAP (Shapley Additive exPlanations) values locally for edge explainability.
        """
        shap_values = {}
        # Simple local attribution simulation
        hr = input_features.get("heart_rate", 75.0)
        if hr > 100.0:
            shap_values["heart_rate"] = 0.25
        else:
            shap_values["heart_rate"] = -0.05

        spo2 = input_features.get("oxygen_saturation", 98.0)
        if spo2 < 94.0:
            shap_values["oxygen_saturation"] = 0.3
        else:
            shap_values["oxygen_saturation"] = -0.1

        return {
            "explainability_method": "SHAP",
            "base_value": 0.15,
            "risk_score": risk_score,
            "attributions": shap_values
        }

    async def execute_local_inference(
        self,
        device_id: UUID,
        input_features: Dict[str, Any],
        framework: str = "tflite",
        offline_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Inference Scheduler.
        Runs model inference locally on the edge using the requested TinyML framework,
        applies local decision support, generates SHAP explainability, and registers telemetry.
        """
        device = await self.repo.get_by_id(device_id)
        if not device:
            raise ValueError(f"Device with ID {device_id} not found.")

        if device.status == "REVOKED":
            raise PermissionError("Access denied. Device has been revoked.")

        capabilities = self.get_device_capabilities(device.device_type)
        selected_framework = framework.lower()
        if selected_framework not in capabilities["supported_frameworks"]:
            # Fallback to the first supported framework
            selected_framework = capabilities["supported_frameworks"][0]

        # Ingest and execute TinyML engine
        start_time = time.time()
        engine = TinyMLRegistry.get_interface(selected_framework)
        engine.load_model("clinical_readmission_v2.tflite")
        inference_res = engine.run_inference(input_features)
        latency = (time.time() - start_time) * 1000.0

        risk_score = inference_res["risk_score"]

        # Run explainability locally if capability permits
        explanation = None
        if capabilities["can_run_explainability"]:
            explanation = self.generate_explainability(input_features, risk_score)

        # Run offline decision support rules
        decision_support = self.evaluate_offline_decision_rules(input_features)

        # Query local CKG (Clinical Knowledge Graph) Mock Helper if supported
        kg_context = []
        if capabilities["local_kg_query"]:
            kg_context.append({
                "concept": "Tachycardia",
                "relation": "LINKED_TO",
                "target": "ReadmissionRisk",
                "weight": 0.85
            })

        # Register offline events if in offline mode
        event_registered = False
        if offline_mode:
            severity = "INFO"
            if risk_score >= 0.8:
                severity = "CRITICAL"
            elif risk_score >= 0.5:
                severity = "HIGH"
            elif risk_score >= 0.2:
                severity = "WARNING"

            await self.repo.save_offline_event(
                device_id=device_id,
                patient_id=device.patient_id,
                event_type="LOCAL_INFERENCE_ALERT",
                payload={
                    "risk_score": risk_score,
                    "input_features": input_features,
                    "decisions": decision_support
                },
                severity=severity,
                local_timestamp=datetime.now(timezone.utc)
            )
            event_registered = True

        # Log power and energy telemetry
        await self.energy.log_energy_telemetry(
            device_id=device_id,
            battery_level_pct=78.0, # Simulated battery status
            battery_status="DISCHARGING",
            cpu_duration_ms=latency,
            sync_bytes=0, # No sync in local inference
            framework=selected_framework,
            temperature_c=38.2
        )

        # Synchronize Digital Twin locally
        if device.patient_id:
            self.twin.update_local_cache(device.patient_id, {
                "latest_risk": risk_score,
                "vitals_hr": input_features.get("heart_rate", 75.0),
                "vitals_spo2": input_features.get("oxygen_saturation", 98.0)
            })

        return {
            "device_id": str(device_id),
            "framework": selected_framework,
            "risk_score": risk_score,
            "explainability": explanation,
            "decision_support": decision_support,
            "knowledge_graph_context": kg_context,
            "offline_queued": event_registered,
            "latency_ms": latency,
            "generated_at": datetime.now(timezone.utc).isoformat()
        }
