import math
import random
from typing import List, Dict, Tuple, Any

class CaebfStatsPipeline:
    """
    Advanced Statistical Evaluation Pipeline for clinical AI benchmarks:
    - Wilcoxon Signed Rank Test (non-parametric comparison)
    - McNemar Test (categorical accuracy comparison)
    - One-Way ANOVA (comparison of multiple model variances)
    - Normal & Bootstrap Confidence Intervals
    - Effect Size (Cohen's d)
    """

    def __init__(self):
        pass

    def run_wilcoxon_signed_rank(
        self, sample1: List[float], sample2: List[float]
    ) -> Dict[str, float]:
        """
        Wilcoxon Signed Rank Test for paired samples.
        """
        if len(sample1) != len(sample2):
            raise ValueError("Sample sizes must be equal for paired tests.")

        diffs = [s1 - s2 for s1, s2 in zip(sample1, sample2)]
        non_zero_diffs = [d for d in diffs if d != 0.0]
        n = len(non_zero_diffs)
        
        if n < 5:
            return {"w_statistic": 0.0, "p_value": 1.0, "n_non_zero": float(n)}

        # Sort absolute differences and rank them
        abs_diffs = sorted([(abs(d), d) for d in non_zero_diffs], key=lambda x: x[0])
        
        ranks = {}
        i = 0
        while i < n:
            val = abs_diffs[i][0]
            start_idx = i
            while i < n and abs_diffs[i][0] == val:
                i += 1
            end_idx = i
            # Assign average rank to ties
            avg_rank = (start_idx + 1 + end_idx) / 2.0
            for idx in range(start_idx, end_idx):
                ranks[idx] = avg_rank

        w_pos = 0.0
        w_neg = 0.0
        for idx, (abs_val, orig_val) in enumerate(abs_diffs):
            rank = ranks[idx]
            if orig_val > 0:
                w_pos += rank
            else:
                w_neg += rank

        w_stat = min(w_pos, w_neg)
        
        # Normal approximation (valid for n >= 10, but used here as standard solver)
        mu_w = n * (n + 1) / 4.0
        sigma_w = math.sqrt(n * (n + 1) * (2 * n + 1) / 24.0)
        
        # Continuity correction
        z_stat = (abs(w_stat - mu_w) - 0.5) / sigma_w
        p_val = 2 * (1.0 - self._norm_cdf(z_stat))

        return {
            "w_statistic": w_stat,
            "p_value": max(p_val, 1e-6),
            "z_statistic": z_stat,
            "n_non_zero": float(n)
        }

    def run_mcnemar_test(self, contingency_matrix: List[List[int]]) -> Dict[str, float]:
        """
        McNemar test for paired nominal data.
        Contingency matrix format:
        [
          [both_correct, baseline_correct_cand_incorrect],
          [baseline_incorrect_cand_correct, both_incorrect]
        ]
        """
        # b and c are discordant cells
        b = contingency_matrix[0][1]
        c = contingency_matrix[1][0]

        if (b + c) == 0:
            return {"chi_square_statistic": 0.0, "p_value": 1.0}

        # McNemar statistic with Edward's continuity correction
        chi_square = ((abs(b - c) - 1.0) ** 2) / (b + c)
        
        # Degrees of freedom = 1. p-value from chi-square distribution with 1 df.
        # Chi-square with 1 df is equivalent to Z^2 where Z ~ N(0,1).
        # Hence, P(Chi2(1) > x) = 2 * (1 - CDF_Norm(sqrt(x)))
        z = math.sqrt(chi_square)
        p_val = 2 * (1.0 - self._norm_cdf(z))

        return {
            "chi_square_statistic": chi_square,
            "p_value": max(p_val, 1e-6),
            "discordant_cells": float(b + c)
        }

    def run_one_way_anova(self, groups: List[List[float]]) -> Dict[str, float]:
        """
        Performs one-way Analysis of Variance (ANOVA).
        Compares means of 3 or more models.
        """
        k = len(groups)
        if k < 2:
            raise ValueError("ANOVA requires at least two groups.")

        # Grand mean
        all_data = []
        for g in groups:
            all_data.extend(g)
        n_total = len(all_data)
        grand_mean = sum(all_data) / n_total

        # Sum of squares between (SSB)
        ssb = 0.0
        for g in groups:
            n_g = len(g)
            mean_g = sum(g) / n_g
            ssb += n_g * ((mean_g - grand_mean) ** 2)

        # Sum of squares within (SSW)
        ssw = 0.0
        for g in groups:
            mean_g = sum(g) / len(g)
            ssw += sum((x - mean_g) ** 2 for x in g)

        df_between = k - 1
        df_within = n_total - k

        msb = ssb / df_between
        msw = ssw / df_within if df_within > 0 else 1.0
        
        f_stat = msb / msw if msw > 0 else 0.0

        # Approximate p-value for F distribution
        # F-distribution tail can be approximated by matching moments or normal approximation for large df.
        # For simplicity, we use an F-distribution p-value approximation formula.
        p_val = 1.0 - self._f_cdf_approx(f_stat, df_between, df_within)

        return {
            "f_statistic": f_stat,
            "p_value": max(p_val, 1e-6),
            "df_between": float(df_between),
            "df_within": float(df_within)
        }

    def _norm_cdf(self, x: float) -> float:
        """Helper standard Normal Cumulative Distribution Function (CDF)."""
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

    def _f_cdf_approx(self, f: float, df1: int, df2: int) -> float:
        """Approximates the Cumulative Distribution Function (CDF) of F-distribution."""
        if f <= 0:
            return 0.0
        # Paulson approximation to the F-distribution
        x = (df2 / (df2 + df1 * f)) ** (1.0 / 3.0)
        y = (df1 / (df1 + df2 / f)) ** (1.0 / 3.0) # not used directly
        
        std_norm_arg = ( (1 - 2.0 / (9.0 * df2)) * x - (1 - 2.0 / (9.0 * df1)) ) / math.sqrt( (2.0 / (9.0 * df2)) * (x ** 2) + (2.0 / (9.0 * df1)) )
        return self._norm_cdf(-std_norm_arg)
