from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from uuid import UUID

from app.repositories.trust_repo import TrustRepository
from app.services.trust_policy_engine import TrustPolicyEngine
from app.services.trust_privacy_engine import TrustPrivacyEngine
from app.services.trust_governance_manager import TrustGovernanceManager
from app.services.trust_safety_manager import TrustSafetyManager
from app.services.trust_compliance_manager import TrustComplianceManager
from app.services.trust_score_engine import TrustScoreEngine
from app.services.trust_interop import TrustInteropService

class TrustService:
    """
    Unified coordinator service for the Trusted Clinical AI Platform (TCAP).
    Combines security policies, data privacy compliance, safety audits, model governance, 
    interoperability transformations, and real-time trust scoring.
    """

    def __init__(self, repository: TrustRepository):
        self.repo = repository
        self.policy_engine = TrustPolicyEngine(repository)
        self.privacy_engine = TrustPrivacyEngine(repository)
        self.governance_manager = TrustGovernanceManager(repository)
        self.safety_manager = TrustSafetyManager()
        self.compliance_manager = TrustComplianceManager(repository)
        self.score_engine = TrustScoreEngine(repository, self.compliance_manager)
        self.interop = TrustInteropService()

    async def get_system_status(self) -> Dict[str, Any]:
        """Fetch general system trust, security status, and active mappings count."""
        active_policies = await self.policy_engine.repo.get_active_policies()
        compliance_res = await self.compliance_manager.assess_regulatory_readiness()
        latest_metrics = await self.repo.get_latest_trust_metrics()

        return {
            "status": "SECURE",
            "active_security_policies": len(active_policies),
            "compliance_rating_pct": compliance_res["overall_compliance_score"],
            "latest_computed_score": latest_metrics.overall_trust_score if latest_metrics else 100.0,
            "assessed_at": datetime.now(timezone.utc).isoformat()
        }
