from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# ── Request schemas ──────────────────────────────────────────
class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenRefreshRequest(BaseModel):
    refresh_token: str

# ── Response schemas ─────────────────────────────────────────
class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    is_verified: bool
    oauth_provider: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True  # Pydantic v2 (replaces orm_mode)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class MessageResponse(BaseModel):
    message: str
