import pytest
from uuid import uuid4

from app.services.cros_statistics import CrosStatistics
from app.services.cros_publication import CrosPublicationService
from app.services.cros_reproducibility import CrosReproducibilityService
from app.repositories.cros_repo import CrosRepository

def test_cros_statistics_calculations():
    stats = CrosStatistics()

    # Sample data (e.g. AUROC scores for 8 model evaluations)
    s1 = [0.85, 0.88, 0.90, 0.86, 0.87, 0.89, 0.84, 0.91]
    s2 = [0.78, 0.80, 0.82, 0.79, 0.81, 0.83, 0.77, 0.84]

    # 1. Independent T-test
    res = stats.run_t_test(s1, s2)
    assert res["t_statistic"] > 0.0
    assert res["p_value"] < 0.05 # Sig difference
    assert res["degrees_of_freedom"] == 14.0

    # 2. Cohen's d Effect Size
    d = stats.calculate_cohens_d(s1, s2)
    assert d > 1.5 # Large effect size

    # 3. Confidence Intervals
    lower, upper = stats.calculate_confidence_interval(s1, confidence=0.95)
    assert lower < upper
    assert 0.80 < lower < 0.95

    # 4. Bootstrap Confidence Intervals
    b_lower, b_upper = stats.bootstrap_confidence_interval(s1, confidence=0.95, resamples=100)
    assert b_lower < b_upper

    # 5. Power Analysis & Sample Size estimation
    req_n = stats.estimate_required_sample_size(effect_size=d, power=0.80)
    assert req_n > 0
    assert req_n < 50 # Because effect size is large, few samples are needed

    power = stats.calculate_achieved_power(sample_size=8, effect_size=d)
    assert power > 0.5


def test_cros_publication_exports():
    pub = CrosPublicationService()

    # 1. LaTeX table formatting
    models = [
        {"name": "Norse SNN", "auroc": 0.882, "auprc": 0.865, "f1": 0.841, "latency": 1.15},
        {"name": "XGBoost Baseline", "auroc": 0.845, "auprc": 0.812, "f1": 0.795, "latency": 0.82}
    ]
    latex = pub.generate_latex_table(models)
    assert "\\begin{table}" in latex
    assert "Norse SNN & 0.882 & 0.865 & 0.841 & 1.15" in latex

    # 2. BibTeX formatting
    bib = pub.generate_bibtex_citation("Readmission Spiking Neural Network Design", "Dr. Joan Watson", 2026)
    assert "@article{" in bib
    assert "author = {Dr. Joan Watson}" in bib
    assert "title = {Readmission Spiking Neural Network Design}" in bib

    # 3. ASCII Chart
    chart = pub.generate_markdown_text_chart("Val scores", [0.85, 0.88, 0.90, 0.86, 0.87, 0.89, 0.84, 0.91])
    assert "Histogram:" in chart
    assert "0.8-1.0 |" in chart


@pytest.mark.asyncio
async def test_cros_db_logging_and_reproducibility(db_session):
    repo = CrosRepository(db_session)
    repro = CrosReproducibilityService(repo)

    # 1. Capture platform details
    env = repro.capture_execution_environment()
    assert "python_version" in env
    assert "operating_system" in env

    # 2. Save snapshot log
    log = await repro.log_reproducible_experiment(
        experiment_id=None,
        run_id=None,
        random_seed=42,
        config_snapshot={"snn_threshold": 0.35}
    )
    assert log.git_commit == "9a74fc99be524cf92cb8691b01c34a2e5891bf42"
    assert log.random_seed == 42
    assert log.configuration_snapshot["snn_threshold"] == 0.35

    # Retrieve from DB
    logs_list = await repo.get_reproducibility_logs(limit=5)
    assert len(logs_list) >= 1
