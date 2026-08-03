import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from app.ai.models.base import BaseClinicalModel

class LogisticRegressionModel(BaseClinicalModel):
    """Logistic Regression Model wrapper for readmission prediction."""

    def __init__(self, **kwargs):
        self.model = LogisticRegression(max_iter=1000, random_state=42, **kwargs)

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        self.model.fit(X, y)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        # Logistic Regression predict_proba returns probabilities for both classes [p_0, p_1]
        probs = self.model.predict_proba(X)
        return probs[:, 1]

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)

    def save(self, path: str) -> None:
        joblib.dump(self.model, path)

    def load(self, path: str) -> None:
        self.model = joblib.load(path)
