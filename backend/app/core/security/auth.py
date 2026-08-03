import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Optional
import jwt # Standard PyJWT library

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "supersecureplatformsecretkey")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

# --- Secure Password Hashing (PBKDF2-HMAC-SHA256) ---
def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a unique salt."""
    salt = os.urandom(16)
    hash_name = 'sha256'
    iterations = 100000
    db_hash = hashlib.pbkdf2_hmac(hash_name, password.encode('utf-8'), salt, iterations)
    return f"pbkdf2:{hash_name}:{iterations}${salt.hex()}${db_hash.hex()}"

def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password match against its hashed variant."""
    try:
        parts = hashed_password.split('$')
        if len(parts) != 3:
            return False
        algo_iter, salt_hex, hash_hex = parts
        _, hash_name, iterations = algo_iter.split(':')
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)
        
        test_hash = hashlib.pbkdf2_hmac(
            hash_name, password.encode('utf-8'), salt, int(iterations)
        )
        return hmac.compare_digest(test_hash, expected_hash)
    except ValueError:
        return False

# --- JWT Access & Refresh Token Utilities ---
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Generate a signed JWT access token containing claims."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": int(expire.timestamp()), "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Generate a signed JWT refresh token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": int(expire.timestamp()), "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> Dict[str, Any]:
    """Decode a JWT token, verifying signatures and checking expiry timestamps."""
    # PyJWT automatically verifies signature and expiration timestamps
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
