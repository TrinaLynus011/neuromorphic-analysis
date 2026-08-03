import os
import joblib
from typing import Any
from app.core.logging.logger import logger
from app.ai.models.base import BaseClinicalModel
from app.ai.models.logistic_regression import LogisticRegressionModel
from app.ai.models.random_forest import RandomForestModel
from app.ai.models.xgboost import XGBoostModel
from app.ai.models.gradient_boosting import GradientBoostingModel

# Standard location to store model weight files on disk
WEIGHTS_DIR = os.path.join(os.path.dirname(__file__), "weights")

class ModelLoader:
    """Handles serialization and deserialization of model binary wrappers."""

    @staticmethod
    def get_model_wrapper(architecture_type: str, **kwargs) -> BaseClinicalModel:
        """Factory method returning the specific wrapper class for an architecture."""
        arch = architecture_type.lower().strip()
        if arch == "logistic_regression":
            return LogisticRegressionModel(**kwargs)
        elif arch == "random_forest":
            return RandomForestModel(**kwargs)
        elif arch in ("xgboost", "xgb"):
            return XGBoostModel(**kwargs)
        elif arch in ("gradient_boosting", "gbm"):
            return GradientBoostingModel(**kwargs)
        else:
            raise ValueError(f"Unsupported architecture type: {architecture_type}")

    @staticmethod
    def save_model(model: BaseClinicalModel, model_id: str) -> str:
        """Serializes and saves a BaseClinicalModel to the weights folder."""
        os.makedirs(WEIGHTS_DIR, exist_ok=True)
        file_path = os.path.join(WEIGHTS_DIR, f"{model_id}.pkl")
        
        logger.info("Saving model weights to disk", model_id=model_id, path=file_path)
        model.save(file_path)
        return file_path

    @staticmethod
    def load_model(architecture_type: str, file_path: str) -> BaseClinicalModel:
        """Loads and returns a deserialized BaseClinicalModel wrapper instance."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Model file not found at: {file_path}")

        logger.info("Loading model weights from disk", architecture=architecture_type, path=file_path)
        model_wrapper = ModelLoader.get_model_wrapper(architecture_type)
        model_wrapper.load(file_path)
        return model_wrapper
