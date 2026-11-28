from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field

from app.core.security import Role


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=256)
    totp_code: str | None = Field(default=None, min_length=6, max_length=6)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class MeResponse(BaseModel):
    user_id: str
    email: EmailStr
    role: Role
    full_name: str
    redirect_url: str
    mfa_enabled: bool


class RefreshRequest(BaseModel):
    refresh_token: str
