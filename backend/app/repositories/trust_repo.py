from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository
from app.database.models.trust import (
    TrustPolicy,
    ConsentRecord,
    ComplianceMapping,
    GovernanceHistory,
    TrustMetric
)
from app.database.models.auth import AuditLog

class TrustRepository(BaseRepository[TrustPolicy]):
    """
    Repository for all Trust and Governance database operations.
    Inherits BaseRepository and provides specific data access logic for TCAP.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(model=TrustPolicy, session=session)

    async def get_active_policies(self) -> List[TrustPolicy]:
        """Retrieve all active security and safety policies."""
        query = select(self.model).filter(self.model.is_active == True)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_policy_by_name(self, name: str) -> Optional[TrustPolicy]:
        """Retrieve a specific policy by its unique name."""
        query = select(self.model).filter(self.model.policy_name == name)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def save_consent_record(
        self,
        patient_id: UUID,
        consent_type: str,
        status: str,
        signature_proof: Optional[str] = None,
        ip_address: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ) -> ConsentRecord:
        """Create or update a patient data consent record."""
        # Query for existing matching consent type
        query = (
            select(ConsentRecord)
            .filter(ConsentRecord.patient_id == patient_id)
            .filter(ConsentRecord.consent_type == consent_type)
        )
        result = await self.session.execute(query)
        record = result.scalars().first()

        now = datetime.now(timezone.utc)
        if record:
            record.status = status
            record.signature_proof = signature_proof
            record.ip_address = ip_address
            record.expires_at = expires_at
            record.updated_at = now
        else:
            record = ConsentRecord(
                patient_id=patient_id,
                consent_type=consent_type,
                status=status,
                signature_proof=signature_proof,
                ip_address=ip_address,
                expires_at=expires_at,
                granted_at=now
            )
            self.session.add(record)
        
        await self.session.flush()
        return record

    async def get_patient_consent(self, patient_id: UUID, consent_type: str) -> Optional[ConsentRecord]:
        """Retrieve active consent parameters for a patient."""
        query = (
            select(ConsentRecord)
            .filter(ConsentRecord.patient_id == patient_id)
            .filter(ConsentRecord.consent_type == consent_type)
        )
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_compliance_mappings(self) -> List[ComplianceMapping]:
        """Retrieve all compliance alignment records."""
        query = select(ComplianceMapping).order_by(ComplianceMapping.standard_name.asc(), ComplianceMapping.requirement_id.asc())
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_compliance_mapping(
        self,
        standard_name: str,
        requirement_id: str,
        requirement_description: str,
        status: str,
        control_implementation: Optional[str] = None
    ) -> ComplianceMapping:
        """Add or update regulatory compliance control mappings."""
        query = (
            select(ComplianceMapping)
            .filter(ComplianceMapping.standard_name == standard_name)
            .filter(ComplianceMapping.requirement_id == requirement_id)
        )
        result = await self.session.execute(query)
        mapping = result.scalars().first()

        now = datetime.now(timezone.utc)
        if mapping:
            mapping.status = status
            mapping.control_implementation = control_implementation
            mapping.updated_at = now
        else:
            mapping = ComplianceMapping(
                standard_name=standard_name,
                requirement_id=requirement_id,
                requirement_description=requirement_description,
                status=status,
                control_implementation=control_implementation,
                last_assessed_at=now
            )
            self.session.add(mapping)
        
        await self.session.flush()
        return mapping

    async def save_governance_event(
        self,
        model_id: Optional[UUID],
        action: str,
        performed_by: str,
        status: str,
        details: Optional[dict] = None
    ) -> GovernanceHistory:
        """Log a model governance lifecycle update."""
        event = GovernanceHistory(
            model_id=model_id,
            action=action,
            performed_by=performed_by,
            status=status,
            details=details,
            timestamp=datetime.now(timezone.utc)
        )
        self.session.add(event)
        await self.session.flush()
        return event

    async def get_governance_history(self, model_id: Optional[UUID] = None) -> List[GovernanceHistory]:
        """Retrieve model lifecycle governance audit histories."""
        query = select(GovernanceHistory)
        if model_id:
            query = query.filter(GovernanceHistory.model_id == model_id)
        query = query.order_by(GovernanceHistory.timestamp.desc())
        
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def save_trust_metric(
        self,
        security_score: float,
        privacy_score: float,
        stability_score: float,
        explainability_score: float,
        audit_score: float,
        compliance_score: float,
        data_quality_score: float,
        reliability_score: float,
        overall_trust_score: float
    ) -> TrustMetric:
        """Store newly calculated aggregated clinical trust score telemetry."""
        metric = TrustMetric(
            security_score=security_score,
            privacy_score=privacy_score,
            stability_score=stability_score,
            explainability_score=explainability_score,
            audit_score=audit_score,
            compliance_score=compliance_score,
            data_quality_score=data_quality_score,
            reliability_score=reliability_score,
            overall_trust_score=overall_trust_score,
            computed_at=datetime.now(timezone.utc)
        )
        self.session.add(metric)
        await self.session.flush()
        return metric

    async def get_latest_trust_metrics(self) -> Optional[TrustMetric]:
        """Fetch the most recently calculated trust score metrics."""
        query = select(TrustMetric).order_by(TrustMetric.computed_at.desc())
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_audit_logs(self, limit: int = 100, offset: int = 0) -> List[AuditLog]:
        """Retrieve system access audit logs."""
        query = select(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).offset(offset)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def log_custom_audit_event(
        self,
        action: str,
        table_name: str,
        row_id: Optional[str],
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        user_id: Optional[UUID] = None
    ) -> AuditLog:
        """Create and write a new entry directly into the AuditLog registry."""
        log = AuditLog(
            user_id=user_id,
            action=action,
            table_name=table_name,
            row_id=row_id,
            old_values=old_values,
            new_values=new_values,
            timestamp=datetime.now(timezone.utc)
        )
        self.session.add(log)
        await self.session.flush()
        return log
