import logging
import math
import random
from typing import Dict, Tuple
from app.database.models.federated import PrivacyBudget

logger = logging.getLogger(__name__)

class PrivacyEngine:
    """
    Implements differential privacy, secure aggregation steps,
    gradient clipping, noise injection, and spent budget tracking.
    """
    def __init__(self, sensitivity: float = 1.0):
        self.sensitivity = sensitivity

    def clip_gradients(self, weights: Dict[str, float], max_norm: float = 1.0) -> Dict[str, float]:
        """Clips local model parameters to bind contribution sensitivity."""
        # Calculate L2 norm of the parameter dictionary
        squared_sum = sum(w * w for w in weights.values())
        l2_norm = math.sqrt(squared_sum)
        
        if l2_norm <= 0:
            return dict(weights)

        # Scale down if norm exceeds threshold
        scale = min(1.0, max_norm / l2_norm)
        clipped = {k: v * scale for k, v in weights.items()}
        return clipped

    def inject_noise(
        self, 
        weights: Dict[str, float], 
        epsilon: float = 1.5, 
        delta: float = 1e-5
    ) -> Dict[str, float]:
        """Applies Gaussian Differential Privacy noise injection to model updates."""
        if epsilon <= 0:
            return dict(weights)

        # Gaussian noise stddev: sigma = (sensitivity / epsilon) * sqrt(2 * ln(1.25 / delta))
        ln_term = math.log(1.25 / delta) if delta > 0 else 1.0
        sigma = (self.sensitivity / epsilon) * math.sqrt(2.0 * ln_term)

        noisified = {}
        for k, v in weights.items():
            # Generate Gaussian noise using Box-Muller transform
            u1 = random.random()
            u2 = random.random()
            # Avoid log(0)
            u1 = max(1e-15, u1)
            noise = sigma * math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
            noisified[k] = v + noise

        return noisified

    def update_budget(
        self, 
        budget: PrivacyBudget, 
        epsilon_spent: float = 1.5, 
        delta_spent: float = 1e-5
    ) -> Tuple[PrivacyBudget, bool]:
        """
        Increments privacy consumption budgets and verifies if limits are exhausted.
        Returns the updated budget row along with a boolean indicating if limits were exceeded.
        """
        budget.spent_epsilon += epsilon_spent
        budget.spent_delta += delta_spent

        exhausted = (
            budget.spent_epsilon > budget.epsilon_limit or 
            budget.spent_delta > budget.delta_limit
        )
        if exhausted:
            logger.warning(
                f"Privacy budget exhausted for Node {budget.hospital_id}! "
                f"Spent: ({budget.spent_epsilon:.4f}/{budget.epsilon_limit:.2f})"
            )
        return budget, exhausted
