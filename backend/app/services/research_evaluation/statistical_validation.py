import numpy as np
from uuid import uuid4, UUID
from typing import Dict, Any, List, Tuple
from scipy.stats import chi2, wilcoxon
from sklearn.metrics import roc_auc_score, f1_score, accuracy_score
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models.research import StatisticalValidation
from app.repositories.research_repo import ResearchRepository

class StatisticalValidator:
    """Subsystem conducting statistical significance testing, bootstrapping, and effect-size calculations."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResearchRepository(session)

    def bootstrap_metrics(
        self,
        y_true: np.ndarray,
        y_prob: np.ndarray,
        n_bootstraps: int = 200,
        random_seed: int = 42
    ) -> Dict[str, Tuple[float, float]]:
        """Compute 95% Confidence Intervals for Accuracy, F1, and ROC AUC using bootstrapping."""
        rng = np.random.default_rng(random_seed)
        boot_acc, boot_f1, boot_auc = [], [], []

        y_pred = (y_prob >= 0.5).astype(int)

        for _ in range(n_bootstraps):
            indices = rng.choice(len(y_true), size=len(y_true), replace=True)
            if len(np.unique(y_true[indices])) < 2:
                continue
            boot_acc.append(accuracy_score(y_true[indices], y_pred[indices]))
            boot_f1.append(f1_score(y_true[indices], y_pred[indices], zero_division=0))
            boot_auc.append(roc_auc_score(y_true[indices], y_prob[indices]))

        return {
            "accuracy": (float(np.percentile(boot_acc, 2.5)), float(np.percentile(boot_acc, 97.5))),
            "f1_score": (float(np.percentile(boot_f1, 2.5)), float(np.percentile(boot_f1, 97.5))),
            "roc_auc": (float(np.percentile(boot_auc, 2.5)), float(np.percentile(boot_auc, 97.5)))
        }

    def compute_mcnemar(self, y_true: np.ndarray, y_pred_a: np.ndarray, y_pred_b: np.ndarray) -> Tuple[float, float]:
        """Compute McNemar test chi-square statistic and p-value for classifier error profiling."""
        # Contingency cells:
        # b: Model A correct, Model B incorrect
        # c: Model A incorrect, Model B correct
        b = int(np.sum((y_pred_a == y_true) & (y_pred_b != y_true)))
        c = int(np.sum((y_pred_a != y_true) & (y_pred_b == y_true)))

        if b + c == 0:
            return 1.0, 0.0

        # continuity correction chi2
        chi2_stat = ((abs(b - c) - 1.0) ** 2) / (b + c)
        p_val = 1.0 - chi2.cdf(chi2_stat, df=1)
        return float(p_val), float(chi2_stat)

    def compute_wilcoxon(self, probs_a: np.ndarray, probs_b: np.ndarray) -> Tuple[float, float]:
        """Compute Wilcoxon signed-rank test on predicted risk distributions."""
        if np.array_equal(probs_a, probs_b):
            return 1.0, 0.0
        try:
            stat, p = wilcoxon(probs_a, probs_b)
            return float(p), float(stat)
        except Exception:
            return 1.0, 0.0

    def compute_cohens_d(self, x: np.ndarray, y: np.ndarray) -> float:
        """Compute Cohen's d effect size between two groups."""
        nx, ny = len(x), len(y)
        if nx < 2 or ny < 2:
            return 0.0
        dof = nx + ny - 2
        std_pool = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1)) / dof)
        if std_pool == 0:
            return 0.0
        return float((np.mean(x) - np.mean(y)) / std_pool)

    async def validate_experiment_runs(
        self,
        experiment_id: UUID,
        y_true: np.ndarray,
        model_predictions: Dict[str, np.ndarray],  # model_name -> predicted probability array
        cv_scores: List[float]
    ) -> StatisticalValidation:
        """Generate and save paired statistical validations and confidence intervals."""
        bootstrap_cis = {}
        for m_name, probs in model_predictions.items():
            bootstrap_cis[m_name] = self.bootstrap_metrics(y_true, probs)

        # Paired comparisons against base model (logistic_regression)
        paired = {}
        base_probs = model_predictions.get("logistic_regression")
        if base_probs is not None:
            base_preds = (base_probs >= 0.5).astype(int)
            y_true_int = y_true.astype(int)

            for m_name, probs in model_predictions.items():
                if m_name == "logistic_regression":
                    continue
                preds = (probs >= 0.5).astype(int)
                mcnemar_p, mcnemar_stat = self.compute_mcnemar(y_true_int, base_preds, preds)
                wilcox_p, wilcox_stat = self.compute_wilcoxon(base_probs, probs)
                effect = self.compute_cohens_d(base_probs, probs)

                paired[f"{m_name}_vs_baseline"] = {
                    "mcnemar_p_value": mcnemar_p,
                    "mcnemar_statistic": mcnemar_stat,
                    "wilcoxon_p_value": wilcox_p,
                    "wilcoxon_statistic": wilcox_stat,
                    "cohens_d_effect_size": effect
                }

        cv_variance = float(np.var(cv_scores)) if len(cv_scores) > 1 else 0.0
        cv_mean = float(np.mean(cv_scores)) if len(cv_scores) > 0 else 0.0

        stat_val = StatisticalValidation(
            id=uuid4(),
            experiment_id=experiment_id,
            paired_comparisons=paired,
            bootstrap_results=bootstrap_cis,
            cv_variance_summary={
                "mean_cv_accuracy": cv_mean,
                "variance_cv_accuracy": cv_variance,
                "cv_folds_count": len(cv_scores)
            }
        )
        await self.repo.save_statistical_validation(stat_val)
        return stat_val
