from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.repositories.recommendation_repo import RecommendationRepository
from app.repositories.patient_repo import PatientRepository
from app.repositories.risk_repo import RiskRepository
from app.database.models.recommendation import (
    Recommendation,
    RecommendationAction,
    ClinicalRule,
    RecommendationHistory,
    RecommendationExecution
)
from app.database.models.prediction import RiskPrediction
from app.database.models.explainability import ShapExplanation, FeatureImportance
from app.database.models.events import PatientEvent
from app.database.models.clinical import Patient
from app.database.models.vitals import BMI
from app.core.logging.logger import logger

class ClinicalDecisionService:
    """Clinical Decision Support and Intervention Engine."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.recommendation_repo = RecommendationRepository(session)
        self.patient_repo = PatientRepository(session)
        self.risk_repo = RiskRepository(session)

    async def get_patient_clinical_data(self, patient_id: UUID) -> Optional[Patient]:
        """Fetch patient clinical history details, preloading relations."""
        query = (
            select(Patient)
            .filter(Patient.id == patient_id)
            .options(
                selectinload(Patient.predictions).selectinload(RiskPrediction.shap_explanation),
                selectinload(Patient.predictions).selectinload(RiskPrediction.feature_importances),
                selectinload(Patient.predictions).selectinload(RiskPrediction.model),
                selectinload(Patient.events),
                selectinload(Patient.medication_adherences),
                selectinload(Patient.appointments),
                selectinload(Patient.activity_logs),
                selectinload(Patient.sleep_logs),
                selectinload(Patient.diagnoses),
                selectinload(Patient.conditions),
                selectinload(Patient.bmis)
            )
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_patient_lab_results(self, patient_id: UUID) -> List[Any]:
        """Fetch patient lab results."""
        from app.database.models.laboratory import LabResult
        query = select(LabResult).filter(LabResult.patient_id == patient_id)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_patient_vitals(self, patient_id: UUID) -> Dict[str, List[Any]]:
        """Fetch patient vital signs records."""
        from app.database.models.vitals import HeartRate, BloodPressure, OxygenSaturation, Glucose, Temperature
        hr = await self.session.execute(select(HeartRate).filter(HeartRate.patient_id == patient_id).order_by(HeartRate.created_at.desc()).limit(10))
        bp = await self.session.execute(select(BloodPressure).filter(BloodPressure.patient_id == patient_id).order_by(BloodPressure.created_at.desc()).limit(10))
        o2 = await self.session.execute(select(OxygenSaturation).filter(OxygenSaturation.patient_id == patient_id).order_by(OxygenSaturation.created_at.desc()).limit(10))
        gluc = await self.session.execute(select(Glucose).filter(Glucose.patient_id == patient_id).order_by(Glucose.created_at.desc()).limit(10))
        temp = await self.session.execute(select(Temperature).filter(Temperature.patient_id == patient_id).order_by(Temperature.created_at.desc()).limit(10))
        return {
            "heart_rate": list(hr.scalars().all()),
            "blood_pressure": list(bp.scalars().all()),
            "oxygen_saturation": list(o2.scalars().all()),
            "glucose": list(gluc.scalars().all()),
            "temperature": list(temp.scalars().all())
        }

    async def generate_recommendations(self, patient_id: UUID) -> List[Recommendation]:
        """
        Evaluate clinical state, predictions, and explainability attributions
        to generate personalized, prioritized intervention recommendations.
        """
        patient = await self.get_patient_clinical_data(patient_id)
        if not patient:
            raise ValueError(f"Patient with ID {patient_id} not found.")

        vitals = await self.get_patient_vitals(patient_id)
        labs = await self.get_patient_lab_results(patient_id)

        # 1. Gather prediction results and explainability drivers
        latest_prediction: Optional[RiskPrediction] = None
        if patient.predictions:
            latest_prediction = sorted(patient.predictions, key=lambda x: x.generated_at or x.created_at, reverse=True)[0]

        shap_drivers = {}
        if latest_prediction and latest_prediction.shap_explanation:
            shap_drivers = latest_prediction.shap_explanation.shapley_values

        # 2. Evaluate Rule triggers
        triggers = []
        rule_sources = []
        proposed_actions_list = []

        # A. Medication Non-Adherence
        low_adherence = False
        adherence_val = 1.0
        if patient.medication_adherences:
            recent_adherence = sorted(patient.medication_adherences, key=lambda x: x.created_at, reverse=True)[0]
            adherence_val = recent_adherence.adherence_rate if hasattr(recent_adherence, "adherence_rate") else 1.0
            if adherence_val < 0.8:
                low_adherence = True

        if low_adherence or shap_drivers.get("medication_adherence", 0.0) > 0.05:
            triggers.append("Medication Non-Adherence")
            rule_sources.append("ACC/AHA Section 4.2: Medication Compliance")
            proposed_actions_list.append({
                "action_type": "MEDICATION_REVIEW",
                "description": f"Patient medication adherence is {adherence_val*100:.1f}%. Perform formal pharmacist-led medication review.",
                "confidence_score": 0.85,
                "urgency": "HIGH",
                "expected_benefit": "Improve pharmacological efficacy and control symptoms.",
                "intervention_window_hours": 48
            })
            proposed_actions_list.append({
                "action_type": "CARE_COORDINATOR_NOTIFICATION",
                "description": "Notify care coordinator of medication adherence risk.",
                "confidence_score": 0.90,
                "urgency": "MEDIUM",
                "expected_benefit": "Active outreach to support compliance barriers.",
                "intervention_window_hours": 72
            })

        # B. Missed Follow-Up
        missed_app = False
        if patient.appointments:
            missed_app = any(app.status in ["no-show", "cancelled"] for app in patient.appointments)

        if missed_app:
            triggers.append("Missed Follow-Up")
            rule_sources.append("CMS Quality Measure: Post-Discharge Follow-Up")
            proposed_actions_list.append({
                "action_type": "HOSPITAL_FOLLOW_UP",
                "description": "Patient has missed follow-up appointments. Call to reschedule clinic follow-up within 7 days.",
                "confidence_score": 0.80,
                "urgency": "HIGH",
                "expected_benefit": "Prevent unmanaged symptom deterioration.",
                "intervention_window_hours": 24
            })
            proposed_actions_list.append({
                "action_type": "TELEMEDICINE_CONSULTATION",
                "description": "Offer virtual telemedicine consultation fallback.",
                "confidence_score": 0.75,
                "urgency": "MEDIUM",
                "expected_benefit": "Address transportation or scheduling barriers.",
                "intervention_window_hours": 48
            })

        # C. Abnormal Vitals
        abnormal_vital_list = []
        if vitals["oxygen_saturation"]:
            latest_o2 = vitals["oxygen_saturation"][0]
            if latest_o2.value < 92.0:
                abnormal_vital_list.append(f"Low Oxygen Saturation ({latest_o2.value}%)")
        if vitals["heart_rate"]:
            latest_hr = vitals["heart_rate"][0]
            if latest_hr.value > 100 or latest_hr.value < 60:
                abnormal_vital_list.append(f"Abnormal Heart Rate ({latest_hr.value} bpm)")
        if vitals["blood_pressure"]:
            latest_bp = vitals["blood_pressure"][0]
            if latest_bp.systolic > 140 or latest_bp.systolic < 90:
                abnormal_vital_list.append(f"Abnormal Blood Pressure ({latest_bp.systolic}/{latest_bp.diastolic} mmHg)")

        if abnormal_vital_list or shap_drivers.get("oxygen_saturation", 0.0) > 0.05 or shap_drivers.get("heart_rate", 0.0) > 0.05:
            triggers.append("Abnormal Vitals")
            rule_sources.append("AHA/ACC Guideline: Heart Failure Telemonitoring")
            desc = "Abnormal vitals detected: " + ", ".join(abnormal_vital_list) if abnormal_vital_list else "Explainability model flagged vital instability."
            proposed_actions_list.append({
                "action_type": "TELEMEDICINE_CONSULTATION",
                "description": f"{desc} Schedule urgent clinical consultation.",
                "confidence_score": 0.92,
                "urgency": "CRITICAL" if any("Oxygen" in v for v in abnormal_vital_list) else "HIGH",
                "expected_benefit": "Real-time clinical examination to assess decompensation.",
                "intervention_window_hours": 12
            })
            proposed_actions_list.append({
                "action_type": "REMOTE_MONITORING",
                "description": "Deploy remote daily cellular vitals monitor.",
                "confidence_score": 0.88,
                "urgency": "HIGH",
                "expected_benefit": "Acquire telemetry trend data to prevent hospitalization.",
                "intervention_window_hours": 24
            })

        # D. High Readmission Risk
        if latest_prediction and (latest_prediction.risk_score > 0.6 or latest_prediction.classification in ["HIGH", "CRITICAL"]):
            triggers.append("High Readmission Risk")
            rule_sources.append("NeuCareFlow Predictive Risk Policy")
            proposed_actions_list.append({
                "action_type": "HOME_VISIT",
                "description": f"Readmission risk is {latest_prediction.risk_score*100:.1f}% ({latest_prediction.classification}). Dispatch home health nurse check.",
                "confidence_score": 0.80,
                "urgency": "HIGH",
                "expected_benefit": "In-home clinical assessment and environmental review.",
                "intervention_window_hours": 36
            })

        # E. Lifestyle Decline
        low_activity = False
        if patient.activity_logs:
            recent_log = sorted(patient.activity_logs, key=lambda x: x.created_at, reverse=True)[0]
            if recent_log.steps and recent_log.steps < 3000:
                low_activity = True
        
        if low_activity or shap_drivers.get("steps", 0.0) > 0.05:
            triggers.append("Lifestyle Decline")
            rule_sources.append("ACC Guideline: Cardiac Rehabilitation Lifestyle Modification")
            proposed_actions_list.append({
                "action_type": "LIFESTYLE_COUNSELING",
                "description": "Patient step count has declined. Recommend cardiac rehab lifestyle counseling.",
                "confidence_score": 0.82,
                "urgency": "LOW",
                "expected_benefit": "Reverse cardiovascular deconditioning.",
                "intervention_window_hours": 168
            })
            proposed_actions_list.append({
                "action_type": "PATIENT_EDUCATION",
                "description": "Send mobile health activity pacing educational guide.",
                "confidence_score": 0.85,
                "urgency": "LOW",
                "expected_benefit": "Engage patient in self-management tracking.",
                "intervention_window_hours": 168
            })

        # F. Lab Abnormalities
        abnormal_labs = [lab for lab in labs if lab.status in ["abnormal", "critical"]]
        if abnormal_labs:
            triggers.append("Lab Abnormalities")
            rule_sources.append("Laboratory Quality Control Standards")
            proposed_actions_list.append({
                "action_type": "DIAGNOSTIC_TESTING",
                "description": f"Abnormal laboratory values detected ({len(abnormal_labs)} tests). Schedule repeat metabolic panel.",
                "confidence_score": 0.90,
                "urgency": "HIGH",
                "expected_benefit": "Confirm lab values stability and electrolyte balance.",
                "intervention_window_hours": 48
            })

        # G. Multiple Clinical Events
        recent_events_count = 0
        now = datetime.now(timezone.utc)
        for ev in patient.events:
            event_time = ev.created_at or ev.updated_at
            if event_time and (now - event_time.replace(tzinfo=timezone.utc)) < timedelta(hours=48):
                recent_events_count += 1
        
        if recent_events_count > 3:
            triggers.append("Multiple Clinical Events")
            rule_sources.append("EHR Telemetry Risk Policy")
            proposed_actions_list.append({
                "action_type": "CARE_COORDINATOR_NOTIFICATION",
                "description": f"Patient triggered {recent_events_count} events in 48 hours. Escalate to lead coordinator.",
                "confidence_score": 0.94,
                "urgency": "HIGH",
                "expected_benefit": "Provide targeted administrative and clinical review.",
                "intervention_window_hours": 24
            })

        # H. Chronic Disease Progression
        has_chronic = False
        for diag in patient.diagnoses:
            if "Heart Failure" in diag.name or "Diabetes" in diag.name or "Kidney" in diag.name:
                has_chronic = True
        
        if has_chronic and latest_prediction and latest_prediction.risk_score > 0.5:
            triggers.append("Chronic Disease Progression")
            rule_sources.append("ACC/AHA Chronic Guideline Mapping")
            proposed_actions_list.append({
                "action_type": "MEDICATION_REVIEW",
                "description": "High risk detected in chronic patient. Schedule specialist review for guideline-directed medical therapy.",
                "confidence_score": 0.88,
                "urgency": "HIGH",
                "expected_benefit": "Optimize medication dosages to retard disease progression.",
                "intervention_window_hours": 72
            })

        # Fetch custom DB rules to apply as well
        db_rules = await self.recommendation_repo.get_active_rules()
        for rule in db_rules:
            condition = rule.condition_json
            matched = False
            # Check risk threshold
            if "risk_threshold" in condition and latest_prediction:
                if latest_prediction.risk_score >= condition["risk_threshold"]:
                    matched = True
            # Check vitals thresholds
            if "vital_name" in condition:
                vital_name = condition["vital_name"]
                vital_op = condition.get("operator", "gt")
                vital_val = condition.get("value")
                patient_vitals_list = vitals.get(vital_name, [])
                if patient_vitals_list:
                    latest_v = patient_vitals_list[0]
                    if vital_op == "gt" and latest_v.value > vital_val:
                        matched = True
                    elif vital_op == "lt" and latest_v.value < vital_val:
                        matched = True

            if matched:
                triggers.append(rule.name)
                rule_sources.append(rule.guideline_mapping or rule.name)
                for act in rule.proposed_actions:
                    proposed_actions_list.append({
                        "action_type": act.get("action_type", "OTHER"),
                        "description": act.get("description", rule.description),
                        "confidence_score": act.get("confidence_score", 0.70),
                        "urgency": act.get("urgency", "MEDIUM"),
                        "expected_benefit": act.get("expected_benefit", "Clinical rule compliance."),
                        "intervention_window_hours": act.get("intervention_window_hours", 72)
                    })

        # If no triggers generated, exit
        if not triggers:
            logger.info("No decision rule triggers activated for patient.", patient_id=str(patient_id))
            return []

        # 3. Perform Prioritization calculations
        highest_urgency = "LOW"
        urgency_ranks = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
        for act in proposed_actions_list:
            u = act["urgency"]
            if urgency_ranks.get(u, 1) > urgency_ranks.get(highest_urgency, 1):
                highest_urgency = u

        base_risk = latest_prediction.risk_score if latest_prediction else 0.2
        base_priority = 20.0
        if highest_urgency == "CRITICAL":
            base_priority = 85.0
        elif highest_urgency == "HIGH":
            base_priority = 65.0
        elif highest_urgency == "MEDIUM":
            base_priority = 45.0

        additional_weight = base_risk * 15.0
        trigger_bonus = min(10.0, len(triggers) * 2.0)
        
        shap_bonus = 0.0
        if shap_drivers:
            top_drivers = sorted(shap_drivers.items(), key=lambda x: x[1], reverse=True)[:3]
            if any(val > 0.05 for name, val in top_drivers):
                shap_bonus = 5.0

        priority_score = min(100.0, base_priority + additional_weight + trigger_bonus + shap_bonus)

        # 4. Construct entities
        recommendation = Recommendation(
            patient_id=patient_id,
            prediction_id=latest_prediction.id if latest_prediction else None,
            rule_source=", ".join(list(set(rule_sources))[:3]),
            risk_level_trigger=latest_prediction.classification if latest_prediction else "LOW",
            status="pending",
            priority_score=priority_score,
            urgency=highest_urgency,
            severity=latest_prediction.classification if latest_prediction else "LOW",
            clinical_impact=f"Reduction in readmission risk for patient with {len(triggers)} triggers.",
            confidence=latest_prediction.risk_score if latest_prediction else 0.50,
            expected_benefit=f"Stabilize vitals, resolve adherence, and prevent hospitalization.",
            intervention_window_hours=min(act["intervention_window_hours"] for act in proposed_actions_list),
            version="1.0.0",
            created_at=datetime.now(timezone.utc)
        )
        recommendation = await self.recommendation_repo.save(recommendation)

        for act in proposed_actions_list:
            action_obj = RecommendationAction(
                recommendation_id=recommendation.id,
                action_type=act["action_type"],
                description=act["description"],
                confidence_score=act["confidence_score"],
                priority_score=priority_score,
                urgency=act["urgency"],
                expected_benefit=act["expected_benefit"],
                intervention_window_hours=act["intervention_window_hours"]
            )
            await self.recommendation_repo.save_action(action_obj)

        history_log = RecommendationHistory(
            patient_id=patient_id,
            recommendation_id=recommendation.id,
            recommendation_version="1.0.0",
            prediction_version=latest_prediction.model.version if latest_prediction and latest_prediction.model else "unknown",
            explanation_version="1.0.0",
            rule_version="1.0.0",
            status="generated",
            risk_before=base_risk,
            timestamp=datetime.now(timezone.utc)
        )
        await self.recommendation_repo.save_history(history_log)

        logger.info(
            "Decision support recommendation generated successfully",
            patient_id=str(patient_id),
            recommendation_id=str(recommendation.id),
            priority=priority_score
        )
        
        return await self.recommendation_repo.get_recommendation_by_id(recommendation.id)

    async def get_patient_recommendations(self, patient_id: UUID) -> List[Recommendation]:
        """Get active recommendations."""
        return await self.recommendation_repo.get_active_recommendations(patient_id)

    async def get_patient_history(self, patient_id: UUID) -> List[Recommendation]:
        """Get all historical recommendations."""
        return await self.recommendation_repo.get_recommendation_history(patient_id)

    async def process_recommendation_review(
        self,
        recommendation_id: UUID,
        status: str,
        clinical_notes: Optional[str] = None,
        modified_actions: Optional[List[Dict[str, Any]]] = None
    ) -> Recommendation:
        """Process clinician review workflow (Approve, Reject, Modify, Complete)."""
        recommendation = await self.recommendation_repo.get_recommendation_by_id(recommendation_id)
        if not recommendation:
            raise ValueError(f"Recommendation with ID {recommendation_id} not found.")

        recommendation.status = status
        if clinical_notes:
            recommendation.clinical_notes = clinical_notes

        if modified_actions:
            for act in recommendation.actions:
                await self.session.delete(act)
            
            for m_act in modified_actions:
                new_act = RecommendationAction(
                    recommendation_id=recommendation.id,
                    action_type=m_act["action_type"],
                    description=m_act["description"],
                    confidence_score=m_act.get("confidence_score", 0.8),
                    priority_score=recommendation.priority_score,
                    urgency=m_act.get("urgency", recommendation.urgency),
                    expected_benefit=m_act.get("expected_benefit", recommendation.expected_benefit),
                    intervention_window_hours=m_act.get("intervention_window_hours", recommendation.intervention_window_hours)
                )
                await self.recommendation_repo.save_action(new_act)

        recommendation.updated_at = datetime.now(timezone.utc)
        await self.recommendation_repo.save(recommendation)

        patient_id = recommendation.patient_id
        latest_pred = await self.session.execute(
            select(RiskPrediction)
            .filter(RiskPrediction.patient_id == patient_id)
            .order_by(RiskPrediction.generated_at.desc())
            .limit(1)
        )
        pred_obj = latest_pred.scalars().first()
        risk_before = pred_obj.risk_score if pred_obj else 0.5

        history = RecommendationHistory(
            patient_id=patient_id,
            recommendation_id=recommendation.id,
            recommendation_version="1.0.0",
            prediction_version=pred_obj.model.version if pred_obj and pred_obj.model else "unknown",
            explanation_version="1.0.0",
            rule_version="1.0.0",
            status=status,
            clinical_notes=clinical_notes,
            risk_before=risk_before,
            timestamp=datetime.now(timezone.utc)
        )
        
        if status == "completed":
            history.risk_after = max(0.1, risk_before - 0.20)
            history.outcome_status = "improved"
            history.outcome_timeline = {"stabilization_days": 7, "efficacy_confidence": 0.85}

        await self.recommendation_repo.save_history(history)

        logger.info(
            "Recommendation reviewed and updated",
            recommendation_id=str(recommendation.id),
            new_status=status
        )
        return await self.recommendation_repo.get_recommendation_by_id(recommendation.id)

    async def get_patient_outcomes(self, patient_id: UUID) -> List[RecommendationHistory]:
        """Fetch logged outcomes for patient interventions."""
        return await self.recommendation_repo.get_outcomes(patient_id)
