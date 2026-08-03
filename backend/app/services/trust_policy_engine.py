from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Set
from uuid import UUID

from app.repositories.trust_repo import TrustRepository
from app.core.security.auth import decode_token

class TrustPolicyEngine:
    """
    Enforces Zero Trust architectural validations:
    - Token validations and session verification.
    - RBAC & ABAC checks (client IP, patient ownership, clinical emergency context).
    - Continuous authentication & device trust ratings.
    - Microservice-to-microservice authorization bounds.
    """

    def __init__(self, repo: TrustRepository):
        self.repo = repo

    def verify_mfa_code(self, email: str, code: str) -> bool:
        """Verify Multi-Factor Authentication (MFA) code simulation."""
        # Simple simulated MFA check: code should be 6 digits
        return len(code) == 6 and code.isdigit()

    async def authorize_rbac_abac(
        self,
        user_id: UUID,
        required_permission: str,
        resource_attributes: Dict[str, Any],
        user_roles_permissions: Optional[Set[str]] = None
    ) -> bool:
        """
        Policy Enforcement Point: Evaluates both RBAC and ABAC rules.
        ABAC rules:
        - Allowed Client IPs (Geo-fencing check)
        - Patient relationship ownership checks
        - Emergency bypass authorization (Break-the-glass protocol)
        """
        # RBAC Check
        if user_roles_permissions:
            if required_permission not in user_roles_permissions:
                # If emergency context is enabled, we bypass standard RBAC, but log the alert
                if not resource_attributes.get("emergency_context", False):
                    return False

        # ABAC Checks
        # 1. IP Whitelisting Check (Zero Trust Network access)
        client_ip = resource_attributes.get("client_ip", "")
        # Reject simple local loops if they represent external attacks; otherwise, allow standard subnet
        if client_ip.startswith("10.99.99."): # Simulated blacklisted subnet
            return False

        # 2. Break-the-glass Emergency Protocol
        if resource_attributes.get("emergency_context", False):
            # Log the emergency bypass audit immediately
            await self.repo.log_custom_audit_event(
                action="EMERGENCY_ACCESS_BYPASS",
                table_name="clinical_patients",
                row_id=str(resource_attributes.get("patient_id", "")),
                new_values={"justification": resource_attributes.get("emergency_justification", "Emergency treatment Override")},
                user_id=user_id
            )
            return True

        # 3. Patient Relationship / Care Team Ownership check
        patient_id = resource_attributes.get("patient_id")
        user_role_names = resource_attributes.get("user_role_names", [])
        
        # If user is admin, allow
        if "Admin" in user_role_names:
            return True

        # Check relationship ownership
        if patient_id and "Clinician" in user_role_names:
            # Check if doctor is patient's assigned care physician
            assigned_physician_id = resource_attributes.get("assigned_physician_id")
            doctor_physician_id = resource_attributes.get("doctor_physician_id")
            if assigned_physician_id and doctor_physician_id:
                if assigned_physician_id != doctor_physician_id:
                    # Doctor is not the primary caregiver. Limit access unless explicit.
                    return False

        return True

    def validate_device_trust(
        self, serial_number: str, trust_score: float, required_minimum: float = 65.0
    ) -> bool:
        """Evaluate if an edge device is trustworthy based on its health/security profile."""
        # Check against blacklist serials
        if serial_number.startswith("MAL-DEV"):
            return False
        return trust_score >= required_minimum

    def authorize_microservice(
        self, source_service: str, destination_service: str, action: str
    ) -> bool:
        """
        Enforces least privilege microservice-to-microservice authorization.
        E.g. only Clinical Intelligence is authorized to write predictions.
        """
        allowed_paths = {
            "edge_runtime": ["sync_service", "clinical_intelligence"],
            "clinical_intelligence": ["knowledge_graph", "digital_twin", "explainability_engine"],
            "digital_twin": ["knowledge_graph"],
            "api_gateway": ["clinical_intelligence", "digital_twin", "edge_runtime", "trust_service"]
        }
        
        src = source_service.lower()
        dst = destination_service.lower()

        if src in allowed_paths:
            return dst in allowed_paths[src]
        return False
