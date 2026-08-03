import hmac
import hashlib
import uuid
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional
from uuid import UUID

from app.database.models.edge import EdgeDevice
from app.repositories.edge_repo import EdgeRepository

class EdgeSecurityService:
    """
    Handles Distributed Edge security services:
    - Device Authentication (signature verification & HMAC validation)
    - Certificate / Key generation simulations
    - Secure storage simulation (encrypted read/write)
    - Remote device revocation
    """

    def __init__(self, repo: EdgeRepository):
        self.repo = repo
        self.secret_key = b"neucareflow-clinical-edge-secret-key-2026"

    def generate_device_keys(self, serial_number: str) -> Dict[str, str]:
        """Generate public/private keypair simulation for edge device."""
        private_key_seed = f"{serial_number}-private-{uuid.uuid4()}"
        public_key_seed = f"{serial_number}-public-{uuid.uuid4()}"
        
        priv_key = hashlib.sha256(private_key_seed.encode()).hexdigest()
        pub_key = hashlib.sha256(public_key_seed.encode()).hexdigest()
        
        return {
            "private_key": priv_key,
            "public_key": pub_key,
            "certificate": f"CERT-DCEI-{serial_number.upper()}-{uuid.uuid4().hex[:8]}"
        }

    def verify_device_signature(
        self, message: str, signature: str, public_key: str
    ) -> bool:
        """Verify message signature using HMAC signature simulation."""
        expected_sig = hmac.new(
            public_key.encode(), message.encode(), hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected_sig, signature)

    async def authenticate_device(
        self, serial_number: str, hardware_token: str, signature: Optional[str] = None, challenge: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Authenticate an edge device and return a new session token."""
        device = await self.repo.get_device_by_serial(serial_number)
        if not device:
            return None

        if device.status == "REVOKED":
            raise ValueError("Device has been revoked and cannot be authenticated.")

        # If challenge & signature are provided, verify using public key
        if signature and challenge and device.public_key:
            is_valid = self.verify_device_signature(challenge, signature, device.public_key)
            if not is_valid:
                return None
        else:
            # Fallback to simple hardware security token check
            if device.hardware_security_token != hardware_token:
                return None

        # Successful auth, generate session token
        session_token = uuid.uuid4().hex
        now = datetime.now(timezone.utc)
        session = await self.repo.create_session(device.id, session_token, now)

        # Update last seen
        device.last_seen_at = now
        await self.repo.save(device)

        return {
            "device_id": str(device.id),
            "session_id": str(session.id),
            "token": session_token,
            "authenticated_at": now.isoformat()
        }

    async def revoke_device(self, device_id: UUID) -> bool:
        """Revoke device permission, terminating any active sessions."""
        device = await self.repo.get_by_id(device_id)
        if not device:
            return False

        device.status = "REVOKED"
        await self.repo.save(device)

        # Invalidate active sessions
        active_sess = await self.repo.get_active_session(device_id)
        if active_sess:
            await self.repo.end_session(active_sess.id, datetime.now(timezone.utc))

        return True

    def encrypt_data(self, plaintext: str, key: str) -> str:
        """Encrypts data for secure local storage simulation (XOR + Base64 fallback)."""
        import base64
        key_bytes = key.encode()
        data_bytes = plaintext.encode()
        encrypted = bytearray()
        for i, b in enumerate(data_bytes):
            encrypted.append(b ^ key_bytes[i % len(key_bytes)])
        return base64.b64encode(encrypted).decode()

    def decrypt_data(self, ciphertext: str, key: str) -> str:
        """Decrypts data from secure local storage simulation."""
        import base64
        key_bytes = key.encode()
        encrypted_bytes = base64.b64decode(ciphertext.encode())
        decrypted = bytearray()
        for i, b in enumerate(encrypted_bytes):
            decrypted.append(b ^ key_bytes[i % len(key_bytes)])
        return decrypted.decode()
