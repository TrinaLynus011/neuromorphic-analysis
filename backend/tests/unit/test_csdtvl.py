import pytest
from uuid import uuid4

from app.services.csdtvl_twin import CsdtvlTwinSimulator
from app.services.csdtvl_counterfactual import CsdtvlCounterfactualEngine
from app.services.csdtvl_causal import CsdtvlCausalEngine
from app.services.csdtvl_trial import CsdtvlVirtualTrialManager
from app.services.csdtvl_service import CsdtvlService
from app.repositories.csdtvl_repo import CsdtvlRepository

def test_csdtvl_twin_simulator():
    simulator = CsdtvlTwinSimulator()
    vitals = {"heart_rate": 85.0, "oxygen_saturation": 95.0, "temperature": 37.2}

    # 1. Normal recovery simulation
    trajectory = simulator.simulate_patient_trajectory(vitals, steps=5)
    assert len(trajectory) == 5
    # Ensure SpO2 recovers (increases towards healthy target)
    assert trajectory[-1]["vitals"]["oxygen_saturation"] > vitals["oxygen_saturation"]
    assert trajectory[-1]["risk_score"] < trajectory[0]["risk_score"]

    # 2. Poor adherence scenario override
    traj_poor = simulator.simulate_patient_trajectory(vitals, steps=5, intervention={"medication_adherence": 0.5})
    assert traj_poor[-1]["risk_score"] > trajectory[-1]["risk_score"]

    # 3. Synthetic cohort sizing
    cohort = simulator.generate_synthetic_cohort(size=20)
    assert len(cohort) == 20
    assert "comorbidity_index" in cohort[0]


def test_csdtvl_counterfactuals():
    sim = CsdtvlTwinSimulator()
    cf_engine = CsdtvlCounterfactualEngine(sim)
    vitals = {"heart_rate": 88.0, "oxygen_saturation": 94.0, "temperature": 37.3}

    # 1. Improved adherence check
    res_adh = cf_engine.project_improved_adherence(vitals, baseline_risk=0.60)
    assert "risk_reduction_absolute" in res_adh
    assert res_adh["counterfactual_final_risk"] < res_adh["baseline_final_risk"]

    # 2. Follow-up delay check
    res_delay = cf_engine.project_followup_delay(vitals, delay_days=5)
    assert res_delay["delayed_followup_risk"] > res_delay["prompt_followup_risk"]


def test_csdtvl_causal_inference():
    causal = CsdtvlCausalEngine()

    control_group = [0.45, 0.48, 0.52, 0.46, 0.50]
    treatment_group = [0.20, 0.22, 0.25, 0.21, 0.24]

    # 1. ATE estimation
    res = causal.estimate_average_treatment_effect(control_group, treatment_group)
    assert res["ate"] < -0.2
    assert res["ci_upper"] < 0.0 # significant reduction

    # 2. Sensitivity audit
    sens = causal.run_sensitivity_analysis(res["ate"], confounder_bias_factor=-0.05)
    assert sens["adjusted_ate"] < 0.0

    # 3. Causal graph construction
    graph = causal.construct_causal_graph()
    assert len(graph["nodes"]) == 5
    assert len(graph["edges"]) == 6


def test_csdtvl_virtual_trial():
    sim = CsdtvlTwinSimulator()
    causal = CsdtvlCausalEngine()
    manager = CsdtvlVirtualTrialManager(sim, causal)

    # Execute trial
    trial_res = manager.execute_virtual_trial("TRIAL-SNN-ADHERENCE", sample_size=15)
    assert trial_res["control_group_size"] == 15
    assert trial_res["treatment_group_size"] == 15
    assert trial_res["average_treatment_effect"] < 0.0
    assert trial_res["efficacy_status"] in ["SUCCESS", "INCONCLUSIVE"]


@pytest.mark.asyncio
async def test_csdtvl_database_runs(db_session):
    repo = CsdtvlRepository(db_session)
    service = CsdtvlService(repo)

    session_name = "SIM-SESSION-UNITTEST"
    config = {
        "patient_id": "PAT-UNITTEST",
        "vitals": {"heart_rate": 80.0, "oxygen_saturation": 96.0, "temperature": 37.0},
        "steps": 4
    }

    # 1. Execute and save simulation run
    sim_session = await service.execute_patient_simulation(session_name, config)
    assert sim_session.status == "COMPLETED"
    assert sim_session.patient_id == "PAT-UNITTEST"

    # Verify states logged
    states = await repo.get_states_by_session(sim_session.id)
    assert len(states) == 4
    assert states[0].risk_score > 0.0

    # 2. Execute and save virtual clinical trial
    trial = await service.execute_virtual_clinical_trial("TRIAL-UNITTEST", sample_size=10)
    assert trial.control_cohort_size == 10

    # Verify evidence reports
    reports = await repo.get_reports_by_trial(trial.id)
    assert len(reports) == 1
    assert "EVIDENCE-TRIAL-UNITTEST" in reports[0].report_name
