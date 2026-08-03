from datetime import datetime, timezone
from typing import Dict, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database.models.prediction import PredictionModel
from app.database.models.recommendation import ClinicalRule
from app.core.logging.logger import logger

class RecommendationVersionManager:
    """Manages system alignment between prediction models, explainer models, decision rules, and recommendations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_active_system_versions(self) -> Dict[str, str]:
        """Fetches active versions of prediction model, explainability module, and clinical rules."""
        # 1. Prediction model version
        pred_query = select(PredictionModel).filter(PredictionModel.is_active == True).limit(1)
        pred_result = await self.session.execute(pred_query)
        active_pred = pred_result.scalars().first()
        pred_version = active_pred.version if active_pred else "1.0.0"

        # 2. Rules version
        rules_query = select(ClinicalRule).filter(ClinicalRule.is_active == True).order_by(ClinicalRule.updated_at.desc()).limit(1)
        rules_result = await self.session.execute(rules_query)
        active_rule = rules_result.scalars().first()
        rule_version = active_rule.version if active_rule else "1.0.0"

        return {
            "recommendation_version": "1.0.0",
            "prediction_version": pred_version,
            "explanation_version": "1.0.0",
            "rule_version": rule_version
        }
