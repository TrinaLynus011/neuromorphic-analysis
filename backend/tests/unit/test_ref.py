import pytest
import os
import numpy as np
from uuid import uuid4
from datetime import datetime, timezone

from app.database.models.research import Experiment, DatasetVersion, ModelVersion, ExperimentRun
from app.services.research_evaluation.dataset_generator import SyntheticDataGenerator
from app.services.research_evaluation.experiment_manager import ExperimentManager
from app.services.research_evaluation.benchmark_engine import BenchmarkEngine
from app.services.research_evaluation.statistical_validation import StatisticalValidator
from app.services.research_evaluation.explainability_evaluator import ExplainabilityEvaluator
from app.services.research_evaluation.intervention_evaluator import InterventionEvaluator
from app.services.research_evaluation.asset_generator import PaperAssetGenerator

@pytest.fixture
async def setup_research_context(db_session):
    """Sets up standard patient database content for test runs."""
    generator = SyntheticDataGenerator(db_session)
    dataset = await generator.generate_dataset(num_patients=10, version_str="v1.test.0")
    
    # Retrieve experiment
    from sqlalchemy.future import select
    exp_query = select(Experiment).filter(Experiment.id == dataset.experiment_id)
    exp_res = await db_session.execute(exp_query)
    exp = exp_res.scalars().one()
    
    model_ver = ModelVersion(
        id=uuid4(),
        experiment_id=exp.id,
        version_string="1.0.0",
        model_path="local://weights/lr.pkl",
        framework="scikit-learn"
    )
    db_session.add(model_ver)
    await db_session.flush()
    await db_session.commit()
    
    return exp, dataset, model_ver

@pytest.mark.asyncio
async def test_synthetic_data_generator(db_session):
    generator = SyntheticDataGenerator(db_session)
    dataset = await generator.generate_dataset(num_patients=5, version_str="v_generator")
    assert dataset.record_count == 5
    assert dataset.version_string == "v_generator"

@pytest.mark.asyncio
async def test_experiment_manager_reproducibility(db_session, setup_research_context):
    exp, dataset, model_ver = setup_research_context
    manager = ExperimentManager(db_session)

    # 1. Environment metadata
    env = manager.get_environment_metadata()
    assert "python_version" in env
    assert "installed_packages" in env

    # 2. Create Run
    run = await manager.create_run(
        experiment_id=exp.id,
        dataset_version_id=dataset.id,
        model_version_id=model_ver.id,
        hyperparameters={"max_depth": 5}
    )
    assert run.status == "running"
    
    # 3. Complete Run
    completed = await manager.complete_run(run.id)
    assert completed.status == "completed"
    assert completed.completed_at is not None

@pytest.mark.asyncio
async def test_benchmark_engine_runs(db_session, setup_research_context):
    exp, dataset, model_ver = setup_research_context
    benchmarker = BenchmarkEngine(db_session)
    
    benchmarks = await benchmarker.run_benchmark(exp.id)
    assert len(benchmarks) == 4
    architectures = [b.architecture_type for b in benchmarks]
    assert "logistic_regression" in architectures
    assert "xgboost" in architectures
    
    # Check metrics
    for b in benchmarks:
        assert "accuracy" in b.metrics
        assert "training_time_sec" in b.efficiency

def test_statistical_validation():
    # Construct mock predictions and labels
    y_true = np.array([0, 0, 1, 1, 0, 1, 0, 1, 1, 0])
    y_prob_a = np.array([0.1, 0.2, 0.8, 0.7, 0.3, 0.6, 0.2, 0.9, 0.8, 0.1])
    y_prob_b = np.array([0.2, 0.3, 0.7, 0.6, 0.4, 0.5, 0.3, 0.8, 0.7, 0.2])

    validator = StatisticalValidator(None)
    
    # 1. Bootstrap
    boot = validator.bootstrap_metrics(y_true, y_prob_a, n_bootstraps=50)
    assert "roc_auc" in boot
    assert len(boot["roc_auc"]) == 2

    # 2. McNemar
    y_pred_a = (y_prob_a >= 0.5).astype(int)
    y_pred_b = (y_prob_b >= 0.5).astype(int)
    p_val, stat = validator.compute_mcnemar(y_true, y_pred_a, y_pred_b)
    assert 0.0 <= p_val <= 1.0

    # 3. Wilcoxon
    p_w, stat_w = validator.compute_wilcoxon(y_prob_a, y_prob_b)
    assert 0.0 <= p_w <= 1.0

    # 4. Cohen's d
    d = validator.compute_cohens_d(y_prob_a, y_prob_b)
    assert isinstance(d, float)

@pytest.mark.asyncio
async def test_explainability_and_interventions(db_session, setup_research_context):
    exp, dataset, model_ver = setup_research_context
    explainer = ExplainabilityEvaluator(db_session)
    interventional = InterventionEvaluator(db_session)

    # 1. Explainability Evaluation
    eval_exp = await explainer.evaluate_explainability(exp.id, uuid4())
    assert eval_exp.shap_stability_score > 0.0
    assert eval_exp.clinical_fidelity_score > 0.0

    # 2. Intervention Evaluation
    eval_int = await interventional.evaluate_interventions(exp.id, uuid4())
    assert eval_int.intervention_success_rate > 0.0
    assert eval_int.time_to_stabilization_hours > 0.0

def test_paper_asset_generator(tmp_path):
    generator = PaperAssetGenerator(output_dir=str(tmp_path))
    
    y_true = np.array([0, 1, 0, 1, 0, 1])
    y_prob = np.array([0.2, 0.8, 0.3, 0.9, 0.1, 0.7])
    
    roc_path = generator.generate_roc_curve(y_true, y_prob)
    pr_path = generator.generate_pr_curve(y_true, y_prob)
    cm_path = generator.generate_confusion_matrix(y_true, (y_prob >= 0.5).astype(int))
    cal_path = generator.generate_calibration_plot(y_true, y_prob)
    
    assert os.path.exists(roc_path)
    assert os.path.exists(pr_path)
    assert os.path.exists(cm_path)
    assert os.path.exists(cal_path)

    # LaTeX & CSV
    dummy_metrics = {
        "xgboost": {"accuracy": 0.85, "precision": 0.82, "recall": 0.88, "f1_score": 0.85, "roc_auc": 0.91}
    }
    latex_code = generator.generate_latex_table(dummy_metrics)
    assert "begin{table}" in latex_code
    csv_path = generator.export_csv_results(dummy_metrics)
    assert os.path.exists(csv_path)
