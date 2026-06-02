import hashlib
import base64
import bcrypt

def _prepare(plain_password: str) -> bytes:
    """SHA-256 hash → base64 → bytes. Always <72 bytes for bcrypt."""
    digest = hashlib.sha256(plain_password.encode()).digest()
    return base64.b64encode(digest)  # 44 bytes — safely under 72

def hash_password(plain_password: str) -> str:
    hashed = bcrypt.hashpw(_prepare(plain_password), bcrypt.gensalt())
    return hashed.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(_prepare(plain_password), hashed_password.encode("utf-8"))