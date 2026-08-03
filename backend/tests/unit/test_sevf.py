import pytest
from uuid import uuid4

from app.services.sevf_stats import SevfStatsEngine
from app.services.sevf_ablation import SevfAblationEngine
from app.services.sevf_service import SevfService
from app.repositories.sevf_repo import SevfRepository

def test_sevf_stats_paired_t_test():
    stats = SevfStatsEngine()
    
    before = [10.0, 12.0, 11.0, 9.0, 15.0]
    after = [14.0, 15.0, 16.0, 12.0, 18.0]
    
    res = stats.calculate_paired_t_test(before, after)
    assert res["mean_difference"] == 3.6
    assert res["is_significant"] is True
    assert res["effect_size"] > 1.0


def test_sevf_stats_wilcoxon():
    stats = SevfStatsEngine()
    
    before = [0.80, 0.70, 0.90, 0.60, 0.75, 0.85, 0.65, 0.72, 0.81, 0.68]
    after  = [0.90, 0.75, 0.95, 0.80, 0.88, 0.91, 0.78, 0.85, 0.90, 0.80]
    
    res = stats.calculate_wilcoxon_signed_rank(before, after)
    assert res["is_significant"] is True


def test_sevf_stats_mcnemar():
    stats = SevfStatsEngine()
    # Contingency: [[correct_correct, correct_incorrect], [incorrect_correct, incorrect_incorrect]]
    table = [[40, 2], [10, 8]]
    res = stats.calculate_mcnemar_test(table)
    assert res["statistic_value"] > 0.0
    assert res["p_value"] < 0.05
    assert res["is_significant"] is True


def test_sevf_stats_anova():
    stats = SevfStatsEngine()
    
    g1 = [0.72, 0.70, 0.74]
    g2 = [0.81, 0.79, 0.83]
    g3 = [0.91, 0.89, 0.93]
    
    res = stats.calculate_anova([g1, g2, g3])
    assert res["df_between"] == 2
    assert res["df_within"] == 6
    assert res["statistic_value"] > 10.0
    assert res["is_significant"] is True


def test_sevf_stats_bootstrap_and_power():
    stats = SevfStatsEngine()
    
    data = [0.82, 0.84, 0.80, 0.88, 0.85]
    boot = stats.perform_bootstrap_resampling(data, num_resamples=100)
    assert boot["ci_lower"] <= boot["mean"] <= boot["ci_upper"]
    
    power = stats.calculate_power_analysis(effect_size=0.8, sample_size=30)
    assert power["power"] > 0.50
    assert power["min_required_sample_size"] > 0


def test_sevf_stats_calibration():
    stats = SevfStatsEngine()
    
    preds = [0.95, 0.85, 0.75, 0.45, 0.20]
    labels = [1, 1, 1, 0, 0]
    ece = stats.calculate_calibration_error(preds, labels)
    assert 0.0 <= ece["expected_calibration_error"] <= 1.0


def test_sevf_ablation_engine():
    ab = SevfAblationEngine()
    res = ab.execute_ablation_evaluation()
    
    assert len(res) == 9
    assert res[0]["configuration_name"] == "Baseline ML"
    assert res[-1]["configuration_name"] == "+ Full NeuCareFlow"
    assert res[-1]["contribution_pct"] > 20.0


@pytest.mark.asyncio
async def test_sevf_database_runs(db_session):
    repo = SevfRepository(db_session)
    service = SevfService(repo)

    # Trigger complete validation pipeline
    run = await service.execute_validation_pipeline("NEUCAREFLOW_ABLAT_VALID")
    assert run.project_name == "NEUCAREFLOW_ABLAT_VALID"

    # Verify statistical results stored
    stats_list = await service.get_run_statistics(run.id)
    assert len(stats_list) == 3
    assert stats_list[0]["test_name"] == "Paired t-test"
    assert stats_list[0]["is_significant"] is True

    # Verify ablation results stored
    ab_list = await service.get_run_ablation_table(run.id)
    assert len(ab_list) == 9
    assert ab_list[-1]["configuration"] == "+ Full NeuCareFlow"

    # Verify reproducibility logs
    logs = await repo.get_reproducibility_logs(run.id)
    assert len(logs) == 1
    assert logs[0].random_seed == 42
    assert logs[0].repeatability_verified is True

    # Verify LaTeX assets stored
    assets = await repo.get_publication_assets(run.id)
    assert len(assets) == 2
    assert assets[0].asset_type == "LATEX_TABLE"
