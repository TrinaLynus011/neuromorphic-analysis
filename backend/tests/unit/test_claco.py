import pytest
from uuid import uuid4
from datetime import datetime

from app.database.models.clinical import Patient
from app.database.models.claco import (
    ClacoLearningPolicy,
    ClacoPolicyHistory,
    ClacoRewardHistory,
    ClacoFeedbackLog,
    ClacoOutcomeHistory
)
from app.services.reward_engine import RewardEngine
from app.services.claco_backends import (
    ContextualBanditsOptimizer,
    QLearningOptimizer
)
from app.services.continuous_learning_service import ContinuousLearningService

def test_reward_engine():
    engine = RewardEngine()
    patient_id = uuid4()

    # Case 1: Ideal outcome - risk reduction, clinician accept, no readmission, fast stabilization
    outcomes = {"prev_risk": 0.6, "current_risk": 0.2, "readmitted": False, "stabilization_time_days": 4.0, "adherence_rate": 1.0}
    feedbacks = [{"action": "ACCEPT_RECOMMENDATION"}]

    reward, comps = engine.calculate_composite_reward(patient_id, outcomes, feedbacks)
    # Accept: +5.0, Risk diff: 0.4 * 10 = +4.0, No readmit: +5.0, Stab: +4.0, Adherence: +5.0
    # Expected: 23.0
    assert reward == 23.0
    assert comps["clinician_acceptance"] == 5.0
    assert comps["risk_reduction"] == 4.0

    # Case 2: Poor outcome - readmitted, rejection, slow stabilization
    outcomes_bad = {"prev_risk": 0.3, "current_risk": 0.7, "readmitted": True, "stabilization_time_days": 15.0, "adherence_rate": 0.5}
    feedbacks_bad = [{"action": "REJECT_RECOMMENDATION"}]

    reward_bad, comps_bad = engine.calculate_composite_reward(patient_id, outcomes_bad, feedbacks_bad)
    # Reject: -3.0, Risk diff: -0.4 * 10 = -4.0, Readmitted: -15.0, Stab: -5.0, Adherence: 2.5
    # Expected: -24.5
    assert reward_bad == -24.5
    assert comps_bad["readmission_avoidance"] == -15.0


def test_contextual_bandits_updates():
    optimizer = ContextualBanditsOptimizer()
    current_weights = {"action_MEDICATION_ADJUST": {"intercept": 0.0, "w_age": 0.0, "w_risk": 0.0}}
    context = {"age": 50.0, "readmission_risk": 0.4}

    # High positive reward should increase weights
    updated = optimizer.update_policy_weights(
        current_weights,
        context,
        action="MEDICATION_ADJUST",
        reward=10.0,
        lr=0.1
    )

    coeff = updated["action_MEDICATION_ADJUST"]
    # Since error = 10.0 - 0.0 = 10.0:
    # intercept = 0.0 + 0.1 * 10.0 = 1.0
    assert coeff["intercept"] == 1.0
    # w_age = 0.0 + 0.1 * 10.0 * 0.5 = 0.5
    assert coeff["w_age"] == 0.5
    # w_risk = 0.0 + 0.1 * 10.0 * 0.4 = 0.4
    assert coeff["w_risk"] == 0.4


def test_q_learning_updates():
    optimizer = QLearningOptimizer()
    q_table = {"STABLE": {"ADJUST_MEDS": 0.5}}

    # Apply update: Q(s,a) = 0.5 + 0.1 * [10.0 + 0.9 * max(Q(next)) - 0.5]
    updated = optimizer.update_q_values(
        q_table,
        state="STABLE",
        action="ADJUST_MEDS",
        reward=10.0,
        next_state="DISCHARGED",
        learning_rate=0.1,
        discount_factor=0.9
    )

    assert updated["STABLE"]["ADJUST_MEDS"] == 1.45


@pytest.mark.asyncio
async def test_continuous_learning_service(db_session):
    # Setup Patient
    pat_id = uuid4()
    patient = Patient(
        id=pat_id,
        patient_id="PT-CLACO-TEST",
        name="John Watson",
        age=45,
        gender="Male",
        date_of_birth=datetime(1981, 1, 1).date()
    )
    db_session.add(patient)
    await db_session.flush()

    service = ContinuousLearningService(db_session)

    # 1. Record clinician acceptance and outcomes
    await service.record_clinician_feedback(pat_id, "CLINICIAN", "ACCEPT_RECOMMENDATION", {"rule_id": "R1"})
    await service.record_patient_outcome(pat_id, stabilization_time_days=3.0, readmitted=False)

    # 2. Run training cycle -> triggers bandit optimization
    new_policy, loss = await service.run_training_cycle("BANDITS", learning_rate=0.1)

    assert new_policy.version == "v1.0.1"
    assert new_policy.is_active is False
    assert loss == 0.012

    # 3. Deploy version v1.0.1 (Human Approval Gate)
    deployed = await service.approve_and_deploy_policy("v1.0.1")
    assert deployed.is_active is True

    # Check database persistence
    active_policy = await service.repo.get_active_policy()
    assert active_policy.version == "v1.0.1"
