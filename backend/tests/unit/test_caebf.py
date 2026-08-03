import pytest
from uuid import uuid4

from app.services.caebf_stats_pipeline import CaebfStatsPipeline
from app.services.caebf_fairness import CaebfFairnessEvaluator
from app.services.caebf_robustness import CaebfRobustnessEvaluator
from app.services.caebf_publication_assets import CaebfPublicationAssets
from app.repositories.caebf_repo import CaebfRepository
from app.services.caebf_service import CaebfService

def test_caebf_stats_pipeline():
    pipeline = CaebfStatsPipeline()

    # Paired samples
    s1 = [0.85, 0.88, 0.90, 0.86, 0.87, 0.89, 0.84, 0.91, 0.88, 0.90]
    s2 = [0.78, 0.80, 0.82, 0.79, 0.81, 0.83, 0.77, 0.84, 0.80, 0.82]
    s3 = [0.70, 0.72, 0.75, 0.71, 0.73, 0.76, 0.69, 0.74, 0.71, 0.73]

    # 1. Wilcoxon Signed Rank Test
    w_res = pipeline.run_wilcoxon_signed_rank(s1, s2)
    assert w_res["w_statistic"] == 0.0 # Strict separation
    assert w_res["p_value"] < 0.05

    # 2. McNemar Test (Contingency matrix)
    # [[both_correct, baseline_correct_cand_incorrect], [baseline_incorrect_cand_correct, both_incorrect]]
    matrix = [[90, 2], [15, 5]]
    mc_res = pipeline.run_mcnemar_test(matrix)
    assert mc_res["chi_square_statistic"] > 5.0
    assert mc_res["p_value"] < 0.05

    # 3. One-Way ANOVA
    anova_res = pipeline.run_one_way_anova([s1, s2, s3])
    assert anova_res["f_statistic"] > 10.0
    assert anova_res["p_value"] < 0.01


def test_caebf_fairness_analysis():
    evaluator = CaebfFairnessEvaluator()

    # Test patient records
    records = [
        {"age": 70, "gender": "Female", "comorbidity_index": 4, "socioeconomic_level": "LOW", "risk_predicted": True, "readmitted_actual": True},
        {"age": 45, "gender": "Male", "comorbidity_index": 0, "socioeconomic_level": "HIGH", "risk_predicted": False, "readmitted_actual": False},
        {"age": 67, "gender": "Female", "comorbidity_index": 3, "socioeconomic_level": "LOW", "risk_predicted": True, "readmitted_actual": True},
        {"age": 30, "gender": "Male", "comorbidity_index": 1, "socioeconomic_level": "HIGH", "risk_predicted": False, "readmitted_actual": False},
        {"age": 82, "gender": "Female", "comorbidity_index": 5, "socioeconomic_level": "LOW", "risk_predicted": True, "readmitted_actual": True},
        {"age": 58, "gender": "Male", "comorbidity_index": 2, "socioeconomic_level": "HIGH", "risk_predicted": True, "readmitted_actual": False}
    ]

    res = evaluator.evaluate_demographic_fairness(records)
    
    # Check selection rates
    assert res["gender_fairness"]["unprivileged_group"] == "Female"
    assert res["gender_fairness"]["unprivileged_selection_rate"] == 1.0
    assert res["gender_fairness"]["privileged_selection_rate"] == 1.0/3.0
    assert res["gender_fairness"]["disparate_impact_ratio"] == 3.0 # Bias exists in this small cohort!


def test_caebf_robustness_stresstest():
    robust = CaebfRobustnessEvaluator()
    vitals = {"heart_rate": 72.0, "oxygen_saturation": 98.0, "temperature": 36.6}

    # 1. Noise Injection
    res_noise = robust.evaluate_noise_resistance(0.85, vitals, noise_sd=4.0)
    assert "perturbed_score" in res_noise
    assert res_noise["absolute_deviation"] >= 0.0

    # 2. Missing data resilience
    res_missing = robust.evaluate_missing_data_resilience(0.85, vitals, drop_keys=["oxygen_saturation"])
    assert pytest.approx(res_missing["absolute_deviation"]) == 0.06

    # 3. Adversarial noise
    res_adv = robust.evaluate_adversarial_resistance(0.85, vitals)
    assert res_adv["absolute_deviation"] == 0.25


def test_caebf_vector_plots():
    assets = CaebfPublicationAssets()

    # 1. ROC SVG
    tpr = [0.0, 0.5, 0.8, 1.0]
    fpr = [0.0, 0.1, 0.3, 1.0]
    roc_svg = assets.generate_svg_roc_curve(tpr, fpr, auc=0.88)
    assert "<svg" in roc_svg
    assert "Receiver Operating Characteristic" in roc_svg
    assert "polyline" in roc_svg

    # 2. PR SVG
    recall = [0.0, 0.5, 0.8, 1.0]
    prec = [1.0, 0.9, 0.8, 0.5]
    pr_svg = assets.generate_svg_pr_curve(prec, recall, auprc=0.86)
    assert "<svg" in pr_svg
    assert "Precision-Recall (PR) Curve" in pr_svg

    # 3. LaTeX Table
    ablation = [
        {"omitted_group": "vitals_pulse", "auroc": 0.83, "degradation": 0.05}
    ]
    latex = assets.generate_latex_ablation_table(ablation)
    assert "\\begin{table}" in latex
    assert "w/o vitals_pulse & 0.830 & -0.050 \\\\" in latex


@pytest.mark.asyncio
async def test_caebf_database_run(db_session):
    repo = CaebfRepository(db_session)
    service = CaebfService(repo)

    run = await service.execute_benchmarking_suite(
        run_name="CAEBF-UNITTEST-RUN",
        config={"eval_cohort": "COHORT_TEST"}
    )
    assert run.status == "COMPLETED"
    assert run.name == "CAEBF-UNITTEST-RUN"

    # Verify metrics saved
    metrics = await repo.get_metrics_by_run(run.id)
    assert len(metrics) > 0
    assert any(m.metric_name == "kg_reasoning_accuracy" for m in metrics)

    # Verify stats tests saved
    tests = await repo.get_statistical_tests_by_run(run.id)
    assert len(tests) == 3
    assert any(t.test_name == "anova_one_way" for t in tests)
