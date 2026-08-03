import math
import random
from typing import List, Dict, Any

class SevfStatsEngine:
    """
    Statistical Validation Engine:
    - Calculates Paired t-tests, Wilcoxon signed-rank, McNemar tests, and ANOVA.
    - Computes bootstrap resampling confidence intervals and Cohen's d effect sizes.
    - Estimates power analysis and required sample sizes.
    - Estimates calibration metrics (Expected Calibration Error).
    """

    def __init__(self):
        pass

    def calculate_paired_t_test(
        self, before: List[float], after: List[float]
    ) -> Dict[str, Any]:
        """
        Calculates a paired t-test between baseline and post-treatment prediction differences.
        """
        n = len(before)
        if n != len(after) or n < 2:
            raise ValueError("Input arrays must have equal size and at least 2 observations.")

        diffs = [a - b for a, b in zip(after, before)]
        mean_diff = sum(diffs) / n
        variance = sum((d - mean_diff) ** 2 for d in diffs) / (n - 1)
        std_err = math.sqrt(variance / n)

        # t-statistic
        t_stat = mean_diff / std_err if std_err > 0 else 0.0
        
        # Approximate p-value using normal distribution (since degrees of freedom is large or simplified)
        # 2-tailed test approximation
        p_val = 2 * (1 - self._normal_cdf(abs(t_stat)))

        # Cohen's d effect size
        std_dev = math.sqrt(variance)
        cohen_d = mean_diff / std_dev if std_dev > 0 else 0.0

        return {
            "statistic_value": t_stat,
            "p_value": max(1e-12, min(1.0, p_val)),
            "mean_difference": mean_diff,
            "std_error": std_err,
            "effect_size": cohen_d,
            "is_significant": p_val < 0.05
        }

    def calculate_wilcoxon_signed_rank(
        self, before: List[float], after: List[float]
    ) -> Dict[str, Any]:
        """
        Calculates Wilcoxon Signed-Rank Test approximation.
        Useful for non-normal clinical prediction differentials.
        """
        n = len(before)
        diffs = [a - b for a, b in zip(after, before) if a - b != 0]
        n_nonzero = len(diffs)
        if n_nonzero < 2:
            return {"statistic_value": 0.0, "p_value": 1.0, "is_significant": False}

        # Rank absolute differences
        abs_diffs = [abs(d) for d in diffs]
        sorted_indices = sorted(range(n_nonzero), key=lambda k: abs_diffs[k])
        
        ranks = [0] * n_nonzero
        for rank, idx in enumerate(sorted_indices, 1):
            ranks[idx] = rank

        # Calculate positive and negative rank sums
        w_pos = sum(ranks[i] for i, d in enumerate(diffs) if d > 0)
        w_neg = sum(ranks[i] for i, d in enumerate(diffs) if d < 0)
        w_stat = min(w_pos, w_neg)

        # Standard approximation for large N
        mean_w = n_nonzero * (n_nonzero + 1) / 4
        var_w = n_nonzero * (n_nonzero + 1) * (2 * n_nonzero + 1) / 24
        z_stat = (w_stat - mean_w) / math.sqrt(var_w) if var_w > 0 else 0.0
        p_val = 2 * (1 - self._normal_cdf(abs(z_stat)))

        return {
            "statistic_value": float(w_stat),
            "p_value": max(1e-12, min(1.0, p_val)),
            "is_significant": p_val < 0.05
        }

    def calculate_mcnemar_test(
        self, table: List[List[int]]
    ) -> Dict[str, Any]:
        """
        Calculates McNemar Test on 2x2 contingency matrix [[a, b], [c, d]].
        Checks if model addition changes prediction outcomes significantly.
        """
        b = table[0][1]
        c = table[1][0]
        if (b + c) == 0:
            return {"statistic_value": 0.0, "p_value": 1.0, "is_significant": False}

        # Edwards continuity correction
        chi_stat = (abs(b - c) - 1) ** 2 / (b + c)
        
        # Approximate 1 DoF Chi-square p-value
        p_val = 1.0 - self._chi2_cdf_1dof(chi_stat)

        return {
            "statistic_value": chi_stat,
            "p_value": max(1e-12, min(1.0, p_val)),
            "is_significant": p_val < 0.05
        }

    def calculate_anova(
        self, groups: List[List[float]]
    ) -> Dict[str, Any]:
        """
        One-way Analysis of Variance (ANOVA) across multiple ablation levels.
        """
        k = len(groups)
        ns = [len(g) for g in groups]
        n_total = sum(ns)
        if n_total <= k or k < 2:
            raise ValueError("Invalid groups or observation sizes for ANOVA.")

        grand_mean = sum(sum(g) for g in groups) / n_total
        group_means = [sum(g) / len(g) for g in groups]

        # Sum of Squares Between (SSB)
        ssb = sum(len(g) * (m - grand_mean)**2 for g, m in zip(groups, group_means))
        # Sum of Squares Within (SSW)
        ssw = sum(sum((x - m)**2 for x in g) for g, m in zip(groups, group_means))

        df_between = k - 1
        df_within = n_total - k

        msb = ssb / df_between if df_between > 0 else 0.0
        msw = ssw / df_within if df_within > 0 else 0.0

        f_stat = msb / msw if msw > 0 else 0.0
        # Simplified p-value approximation
        p_val = 1.0 - self._f_distribution_cdf(f_stat, df_between, df_within)

        return {
            "statistic_value": f_stat,
            "p_value": max(1e-12, min(1.0, p_val)),
            "df_between": df_between,
            "df_within": df_within,
            "is_significant": p_val < 0.05
        }

    def perform_bootstrap_resampling(
        self, data: List[float], num_resamples: int = 100, alpha: float = 0.05
    ) -> Dict[str, Any]:
        """
        Generates bootstrap resampling confidence intervals for the mean metric value.
        """
        rng = random.Random(777)
        n = len(data)
        means = []

        for _ in range(num_resamples):
            sample = [rng.choice(data) for _ in range(n)]
            means.append(sum(sample) / n)

        means.sort()
        low_idx = int((alpha / 2) * num_resamples)
        high_idx = int((1 - alpha / 2) * num_resamples)

        return {
            "mean": sum(data) / n,
            "ci_lower": means[low_idx],
            "ci_upper": means[high_idx],
            "alpha": alpha
        }

    def calculate_power_analysis(
        self, effect_size: float, alpha: float = 0.05, sample_size: int = 100
    ) -> Dict[str, Any]:
        """
        Estimates statistical power and minimum sample sizes based on effect sizes.
        """
        # Simplified power approximation: Power = NormalCDF( EffectSize * sqrt(N) - Z_crit )
        z_crit = 1.96 # for alpha=0.05 2-tailed
        val = effect_size * math.sqrt(sample_size) - z_crit
        power = self._normal_cdf(val)

        # Estimate required sample size for 80% power (beta=0.20)
        z_beta = 0.84
        req_n = ((z_crit + z_beta) / effect_size) ** 2 if effect_size > 0 else 100
        
        return {
            "sample_size": sample_size,
            "effect_size": effect_size,
            "power": max(0.05, min(0.99, power)),
            "min_required_sample_size": int(math.ceil(req_n))
        }

    def calculate_calibration_error(
        self, predictions: List[float], labels: List[int], num_bins: int = 10
    ) -> Dict[str, Any]:
        """
        Expected Calibration Error (ECE) and Maximum Calibration Error (MCE).
        """
        n = len(predictions)
        if n == 0:
            return {"expected_calibration_error": 0.0, "max_calibration_error": 0.0}

        bin_boundaries = [i / num_bins for i in range(num_bins + 1)]
        ece = 0.0
        mce = 0.0

        for i in range(num_bins):
            bin_lower = bin_boundaries[i]
            bin_upper = bin_boundaries[i+1]
            
            # Find elements in this bin
            bin_indices = [
                idx for idx, p in enumerate(predictions)
                if bin_lower <= p < bin_upper or (i == num_bins - 1 and p == bin_upper)
            ]

            bin_size = len(bin_indices)
            if bin_size > 0:
                bin_preds = [predictions[idx] for idx in bin_indices]
                bin_labels = [labels[idx] for idx in bin_indices]
                
                avg_confidence = sum(bin_preds) / bin_size
                avg_accuracy = sum(bin_labels) / bin_size
                
                difference = abs(avg_confidence - avg_accuracy)
                ece += (bin_size / n) * difference
                mce = max(mce, difference)

        return {
            "expected_calibration_error": ece,
            "max_calibration_error": mce
        }

    # =========================================================================
    # HELPERS
    # =========================================================================
    def _normal_cdf(self, x: float) -> float:
        """Approximates standard normal cumulative distribution function."""
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def _chi2_cdf_1dof(self, x: float) -> float:
        """Approximates Chi-square CDF for 1 DoF using normal approximation."""
        if x <= 0:
            return 0.0
        # For 1 DoF, Chi-Square is equivalent to Z^2
        return self._normal_cdf(math.sqrt(x)) - self._normal_cdf(-math.sqrt(x))

    def _f_distribution_cdf(self, f: float, df1: int, df2: int) -> float:
        """Simplified F-distribution CDF approximation."""
        if f <= 0:
            return 0.0
        # Simplified Fisher-Snedecor approximation
        num = (2.0 / (9.0 * df1))
        den = (2.0 / (9.0 * df2))
        z = (f**(1.0/3.0) * (1.0 - den) - (1.0 - num)) / math.sqrt(num + den * f**(2.0/3.0))
        return self._normal_cdf(z)
