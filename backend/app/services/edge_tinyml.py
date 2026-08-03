import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Type

class TinyMLInterface(ABC):
    """
    Abstract Base Class for TinyML inference frameworks on distributed clinical edge nodes.
    """

    @abstractmethod
    def load_model(self, model_path: str) -> None:
        """Load clinical model weights/binary into memory."""
        pass

    @abstractmethod
    def run_inference(self, input_features: Dict[str, Any]) -> Dict[str, Any]:
        """Execute local model inference."""
        pass

    @abstractmethod
    def get_resource_footprint(self) -> Dict[str, float]:
        """Return memory footprint and startup time metrics."""
        pass


class TFLiteInterface(TinyMLInterface):
    """
    TensorFlow Lite inference wrapper for low-power microcontrollers and smartphones.
    """

    def __init__(self):
        self.model_loaded = False
        self.model_path = ""

    def load_model(self, model_path: str) -> None:
        self.model_path = model_path
        self.model_loaded = True

    def run_inference(self, input_features: Dict[str, Any]) -> Dict[str, Any]:
        if not self.model_loaded:
            raise RuntimeError("TFLite model not loaded.")
        # TFLite is fast, low energy. Simulating risk score calculation
        heart_rate = input_features.get("heart_rate", 75.0)
        risk = 0.1
        if heart_rate > 100.0:
            risk += 0.4
        if input_features.get("oxygen_saturation", 98.0) < 92.0:
            risk += 0.35

        return {
            "framework": "TensorFlow Lite",
            "risk_score": min(risk, 1.0),
            "latency_ms": 1.2,
            "energy_microjoules": 15.0
        }

    def get_resource_footprint(self) -> Dict[str, float]:
        return {
            "ram_mb": 4.5,
            "binary_size_mb": 1.8,
            "startup_latency_ms": 15.0
        }


class ONNXRuntimeInterface(TinyMLInterface):
    """
    ONNX Runtime inference wrapper for cross-platform edge models.
    """

    def __init__(self):
        self.model_loaded = False
        self.model_path = ""

    def load_model(self, model_path: str) -> None:
        self.model_path = model_path
        self.model_loaded = True

    def run_inference(self, input_features: Dict[str, Any]) -> Dict[str, Any]:
        if not self.model_loaded:
            raise RuntimeError("ONNX model not loaded.")
        # ONNX is robust, medium energy.
        heart_rate = input_features.get("heart_rate", 75.0)
        risk = 0.12
        if heart_rate > 100.0:
            risk += 0.38
        if input_features.get("systolic_bp", 120.0) > 140.0:
            risk += 0.2

        return {
            "framework": "ONNX Runtime",
            "risk_score": min(risk, 1.0),
            "latency_ms": 3.5,
            "energy_microjoules": 35.0
        }

    def get_resource_footprint(self) -> Dict[str, float]:
        return {
            "ram_mb": 12.0,
            "binary_size_mb": 8.5,
            "startup_latency_ms": 40.0
        }


class OpenVINOInterface(TinyMLInterface):
    """
    Intel OpenVINO inference wrapper optimized for bedside edge gateways and NPU/CPU.
    """

    def __init__(self):
        self.model_loaded = False
        self.model_path = ""

    def load_model(self, model_path: str) -> None:
        self.model_path = model_path
        self.model_loaded = True

    def run_inference(self, input_features: Dict[str, Any]) -> Dict[str, Any]:
        if not self.model_loaded:
            raise RuntimeError("OpenVINO model not loaded.")
        # OpenVINO is highly optimized on Intel, low latency but higher power
        heart_rate = input_features.get("heart_rate", 75.0)
        risk = 0.08
        if heart_rate > 100.0:
            risk += 0.42

        return {
            "framework": "OpenVINO",
            "risk_score": min(risk, 1.0),
            "latency_ms": 0.8,
            "energy_microjoules": 65.0
        }

    def get_resource_footprint(self) -> Dict[str, float]:
        return {
            "ram_mb": 35.0,
            "binary_size_mb": 22.0,
            "startup_latency_ms": 120.0
        }


class TinyMLRegistry:
    """Registry managing available TinyML engines."""
    _engines: Dict[str, Type[TinyMLInterface]] = {
        "tflite": TFLiteInterface,
        "onnx": ONNXRuntimeInterface,
        "openvino": OpenVINOInterface
    }

    @classmethod
    def get_interface(cls, name: str) -> TinyMLInterface:
        engine_cls = cls._engines.get(name.lower())
        if not engine_cls:
            raise ValueError(f"Unknown TinyML framework: {name}")
        return engine_cls()
