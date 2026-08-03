from abc import ABC, abstractmethod
from typing import Any, Tuple
import numpy as np

class BaseClinicalModel(ABC):
    """Abstract Base Class for all machine learning models in the Clinical Intelligence Engine."""

    @abstractmethod
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        """Fit the model on clinical feature matrix X and target labels y."""
        pass

    @abstractmethod
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict probability scores for readmission (0.0 to 1.0) for features X."""
        pass

    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict binary classifications (0 or 1) for features X."""
        pass

    @abstractmethod
    def save(self, path: str) -> None:
        """Serialize and save model weights to a file path."""
        pass

    @abstractmethod
    def load(self, path: str) -> None:
        """Deserialize and load model weights from a file path."""
        pass
