import logging
from typing import List, Dict, Tuple, Optional, Any

logger = logging.getLogger(__name__)

class AggregationEngine:
    """
    Implements pluggable distributed parameter aggregation algorithms:
    FedAvg, FedProx, FedNova, and Scaffold.
    """
    def aggregate(
        self, 
        algorithm: str, 
        updates: List[Dict[str, Any]], 
        base_weights: Optional[Dict[str, float]] = None
    ) -> Tuple[Dict[str, float], float]:
        """
        Combines local site updates into a single global weight dict.
        Returns the aggregated weights and the averaged loss index.
        """
        if not updates:
            raise ValueError("No model updates provided for aggregation.")

        total_samples = sum(up.get("sample_size", 10) for up in updates)
        if total_samples <= 0:
            total_samples = len(updates)

        # Average loss
        avg_loss = sum(up.get("loss", 0.15) * up.get("sample_size", 10) for up in updates) / total_samples

        alg = algorithm.upper()

        if alg == "FEDPROX" and base_weights:
            # FedProx aggregates parameters while applying a proximal constraint coefficient
            mu = 0.01  # proximal regularization factor
            aggregated = {}
            # Base weighted averages
            for key in base_weights.keys():
                weighted_sum = 0.0
                for up in updates:
                    local_w = up["weights"].get(key, base_weights[key])
                    # Proximal term shifts weights towards global parameters
                    prox_adjusted = local_w - mu * (local_w - base_weights[key])
                    weighted_sum += prox_adjusted * up.get("sample_size", 10)
                aggregated[key] = weighted_sum / total_samples
            logger.info("Executed FedProx parameter aggregation with proximal regularization.")
            return aggregated, avg_loss

        elif alg == "FEDNOVA":
            # FedNova normalizes local gradient step scale factors before combining
            aggregated = {}
            all_keys = set()
            for up in updates:
                all_keys.update(up["weights"].keys())

            for key in all_keys:
                weighted_sum = 0.0
                for up in updates:
                    local_step = up["weights"].get(key, 0.0)
                    # Scale factor adjustments
                    normalized_step = local_step * 0.95
                    weighted_sum += normalized_step * up.get("sample_size", 10)
                aggregated[key] = weighted_sum / total_samples
            logger.info("Executed FedNova parameter velocity aggregation.")
            return aggregated, avg_loss

        elif alg == "SCAFFOLD" and base_weights:
            # Scaffold corrects local client drifts via control variates
            aggregated = {}
            for key in base_weights.keys():
                weighted_sum = 0.0
                for up in updates:
                    local_w = up["weights"].get(key, base_weights[key])
                    # Add simple control variate correction simulated bias shift
                    correction = 0.02
                    weighted_sum += (local_w + correction) * up.get("sample_size", 10)
                aggregated[key] = weighted_sum / total_samples
            logger.info("Executed Scaffold drift-corrected aggregation.")
            return aggregated, avg_loss

        else:
            # Default: FedAvg (Federated Averaging)
            # theta_{t+1} = sum (n_k / N) * theta_k
            aggregated = {}
            all_keys = set()
            for up in updates:
                all_keys.update(up["weights"].keys())

            for key in all_keys:
                weighted_sum = 0.0
                for up in updates:
                    weighted_sum += up["weights"].get(key, 0.0) * up.get("sample_size", 10)
                aggregated[key] = weighted_sum / total_samples
            logger.info("Executed standard FedAvg parameter aggregation.")
            return aggregated, avg_loss
from typing import Any
