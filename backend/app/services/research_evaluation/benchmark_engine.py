import time
import os
import psutil
import numpy as np
import pandas as pd
from uuid import uuid4, UUID
from typing import Dict, Any, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
import xgboost as xgb

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, precision_recall_curve, auc, brier_score_loss
)
from app.database.models.research import ModelBenchmark, Experiment
from app.repositories.research_repo import ResearchRepository
from app.ai.pipeline.training import TrainingEngine
from app.ai.pipeline.preprocessing import ClinicalPreprocessor

class BenchmarkEngine:
    """Subsystem responsible for baseline model benchmarking and comparative resource profiling."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResearchRepository(session)
        self.training_engine = TrainingEngine(session)

    def _get_cpu_and_mem(self) -> Tuple[float, float]:
        """Utility to get current process CPU percent and RSS memory in MB."""
        process = psutil.Process(os.getpid())
        mem_mb = process.memory_info().rss / (1024.0 * 1024.0)
        cpu_pct = process.cpu_percent(interval=None)
        return cpu_pct, mem_mb

    async def run_benchmark(
        self,
        experiment_id: UUID,
        test_size: float = 0.25,
        random_seed: int = 42
    ) -> List[ModelBenchmark]:
        """Train and profile LR, RF, Gradient Boosting, and XGBoost on cohort data."""
        # 1. Fetch data
        X, y = await self.training_engine.build_dataset_from_db()
        
        # 2. Preprocess data
        preprocessor = ClinicalPreprocessor()
        X_processed = preprocessor.fit_transform(X)

        # 3. Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X_processed, y, test_size=test_size, random_state=random_seed, stratify=y if len(np.unique(y)) > 1 else None
        )

        benchmarks = []

        # Define model setups
        models_setup = {
            "logistic_regression": LogisticRegression(max_iter=1000, random_state=random_seed),
            "random_forest": RandomForestClassifier(n_estimators=100, random_state=random_seed),
            "gradient_boosting": GradientBoostingClassifier(random_state=random_seed),
            "xgboost": xgb.XGBClassifier(use_label_encoder=False, eval_metric="logloss", random_state=random_seed)
        }

        for arch_name, clf in models_setup.items():
            # Profiling start
            cpu_start, mem_start = self._get_cpu_and_mem()
            t_start = time.perf_counter()

            # Train
            clf.fit(X_train, y_train)
            
            t_train = time.perf_counter() - t_start
            cpu_end, mem_end = self._get_cpu_and_mem()

            # Profile inference latency
            t_inf_start = time.perf_counter()
            probs = clf.predict_proba(X_test)[:, 1]
            preds = clf.predict(X_test)
            t_inf = (time.perf_counter() - t_inf_start) / len(X_test) * 1000.0  # ms per sample

            # Metrics
            acc = float(accuracy_score(y_test, preds))
            prec = float(precision_score(y_test, preds, zero_division=0))
            rec = float(recall_score(y_test, preds, zero_division=0))
            f1 = float(f1_score(y_test, preds, zero_division=0))
            
            try:
                roc_auc = float(roc_auc_score(y_test, probs))
            except Exception:
                roc_auc = 0.5

            # PR-AUC
            p_curve, r_curve, _ = precision_recall_curve(y_test, probs)
            pr_auc = float(auc(r_curve, p_curve))
            brier = float(brier_score_loss(y_test, probs))

            metrics_payload = {
                "accuracy": acc,
                "precision": prec,
                "recall": rec,
                "f1_score": f1,
                "roc_auc": roc_auc,
                "pr_auc": pr_auc,
                "brier_score": brier
            }

            efficiency_payload = {
                "training_time_sec": float(t_train),
                "inference_latency_ms": float(t_inf),
                "peak_memory_mb": float(max(0.1, mem_end - mem_start)),
                "cpu_utilization_pct": float(max(1.0, abs(cpu_end - cpu_start)))
            }

            benchmark = ModelBenchmark(
                id=uuid4(),
                experiment_id=experiment_id,
                architecture_type=arch_name,
                metrics=metrics_payload,
                efficiency=efficiency_payload
            )
            await self.repo.save_benchmark(benchmark)
            benchmarks.append(benchmark)

        return benchmarks
