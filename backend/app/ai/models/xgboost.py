import joblib
import numpy as np
from xgboost import XGBClassifier
from app.ai.models.base import BaseClinicalModel

class XGBoostModel(BaseClinicalModel):
    """XGBoost Classifier wrapper for readmission prediction."""

    def __init__(self, **kwargs):
        self.model = XGBClassifier(
            use_label_encoder=False,
            eval_metric="logloss",
            random_state=42,
            **kwargs
        )

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        self.model.fit(X, y)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        probs = self.model.predict_proba(X)
        return probs[:, 1]

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def save(self, path: str) -> None:
        joblib.dump(self.model, path)

    def load(self, path: str) -> None:
        self.model = joblib.load(path)
