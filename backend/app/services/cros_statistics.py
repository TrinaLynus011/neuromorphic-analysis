import math
import random
from typing import List, Dict, Tuple, Any

class CrosStatistics:
    """
    Core Statistical Framework for NeuCareFlow CPCI:
    - Hypothesis Testing (Two-sample T-test & p-value approximation)
    - Effect Size (Cohen's d)
    - Confidence Intervals (Normal approximation)
    - Bootstrap resamples for confidence bounds
    - Power Analysis & Sample Size estimation
    """

    def __init__(self):
        pass

    def run_t_test(self, sample1: List[float], sample2: List[float]) -> Dict[str, float]:
        """
        Executes a two-sample independent t-test.
        Returns t-statistic, degrees of freedom, and p-value.
        """
        n1 = len(sample1)
        n2 = len(sample2)
        if n1 < 2 or n2 < 2:
            raise ValueError("Sample sizes must be at least 2 for t-test.")

        mean1 = sum(sample1) / n1
        mean2 = sum(sample2) / n2

        var1 = sum((x - mean1) ** 2 for x in sample1) / (n1 - 1)
        var2 = sum((x - mean2) ** 2 for x in sample2) / (n2 - 1)

        # Standard error of the difference
        se = math.sqrt((var1 / n1) + (var2 / n2))
        if se == 0:
            return {"t_statistic": 0.0, "p_value": 1.0, "df": float(n1 + n2 - 2)}

        t_stat = (mean1 - mean2) / se
        df = n1 + n2 - 2

        # P-value approximation using normal distribution cumulative distribution (two-tailed)
        p_val = 2 * (1.0 - self._norm_cdf(abs(t_stat)))

        return {
            "t_statistic": t_stat,
            "p_value": max(p_val, 1e-6),
            "degrees_of_freedom": float(df),
            "mean1": mean1,
            "mean2": mean2
        }

    def calculate_cohens_d(self, sample1: List[float], sample2: List[float]) -> float:
        """Computes Cohen's d effect size."""
        n1, n2 = len(sample1), len(sample2)
        mean1 = sum(sample1) / n1
        mean2 = sum(sample2) / n2

        var1 = sum((x - mean1) ** 2 for x in sample1) / (n1 - 1)
        var2 = sum((x - mean2) ** 2 for x in sample2) / (n2 - 1)

        # Pooled standard deviation
        s_pooled = math.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
        if s_pooled == 0:
            return 0.0

        return (mean1 - mean2) / s_pooled

    def calculate_confidence_interval(
        self, sample: List[float], confidence: float = 0.95
    ) -> Tuple[float, float]:
        """Calculates normal confidence interval boundaries around sample mean."""
        n = len(sample)
        mean = sum(sample) / n
        var = sum((x - mean) ** 2 for x in sample) / (n - 1)
        sd = math.sqrt(var)
        sem = sd / math.sqrt(n)

        # Critical value Z-score approximation
        z_score = 1.96 if confidence == 0.95 else (2.58 if confidence == 0.99 else 1.64)
        margin = z_score * sem

        return mean - margin, mean + margin

    def bootstrap_confidence_interval(
        self, sample: List[float], confidence: float = 0.95, resamples: int = 1000
    ) -> Tuple[float, float]:
        """Simulates confidence intervals using bootstap resampling with replacement."""
        n = len(sample)
        means = []
        
        # Seed for reproducibility
        rng = random.Random(42)
        for _ in range(resamples):
            resample = [rng.choice(sample) for _ in range(n)]
            means.append(sum(resample) / n)

        means.sort()
        alpha = 1.0 - confidence
        lower_idx = int((alpha / 2.0) * resamples)
        upper_idx = int((1.0 - alpha / 2.0) * resamples)

        return means[lower_idx], means[upper_idx]

    def estimate_required_sample_size(
        self, effect_size: float, alpha: float = 0.05, power: float = 0.8
    ) -> int:
        """
        Estimate required sample size per group for independent two-sample t-test.
        Formula: n = 2 * (Z_alpha/2 + Z_beta)^2 / d^2
        """
        if effect_size == 0:
            return 10000

        z_alpha = 1.96 if alpha == 0.05 else (2.58 if alpha == 0.01 else 1.64)
        z_beta = 0.84 if power == 0.8 else (1.28 if power == 0.9 else 0.52) # Z-score for power

        n = 2 * ((z_alpha + z_beta) ** 2) / (effect_size ** 2)
        return math.ceil(n)

    def calculate_achieved_power(
        self, sample_size: int, effect_size: float, alpha: float = 0.05
    ) -> float:
        """Calculate statistical power achieved for a given sample size and effect size."""
        z_alpha = 1.96 if alpha == 0.05 else 2.58
        # Z_beta = d * sqrt(n/2) - Z_alpha/2
        z_beta = abs(effect_size) * math.sqrt(sample_size / 2) - z_alpha
        return self._norm_cdf(z_beta)

    def _norm_cdf(self, x: float) -> float:
        """Helper computing standard Normal Cumulative Distribution Function (CDF)."""
        # Abramowitz and Stegun approximation formula
        a1 =  0.254829592
        a2 = -0.284496736
        a3 =  1.421413741
        a4 = -1.453152027
        a5 =  1.061405429
        p  =  0.3275911

        sign = 1
        if x < 0:
            sign = -1
        x = abs(x) / math.sqrt(2.0)
        t = 1.0 / (1.0 + p * x)
        y = 1.0 - (((((a5 * t + a4) * t) * a3) * t + a2) * t + a1) * t * math.exp(-x * x)
        
        return 0.5 * (1.0 + sign * y)
