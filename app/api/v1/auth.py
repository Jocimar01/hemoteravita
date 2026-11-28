"""Endpoint único de login para os 4 perfis (RF2 — "Regra de ouro").

O frontend nunca decide o dashboard: o `redirect_url` vem assinado no
corpo da resposta de /auth/me, calculado pelo backend a partir da claim
`role` do token — nunca a partir de um campo que o cliente possa enviar.
"""

from __future__ import annotations

import time

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, client_ip, get_current_user, get_db
from app.core.logging import audit_log
from app.core.security import (
    MFA_MANDATORY_ROLES,
    InvalidTokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    login_failure_delay_seconds,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import LoginRequest, MeResponse, RefreshRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])

_REDIRECTS = {
    "doador": "/dashboard/doador",
    "comprador": "/dashboard/comprador",
    "clinica": "/dashboard/clinica",
    "admin": "/dashboard/admin",
    "funcionario": "/dashboard/admin",
}


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.query(User).filter(User.email == payload.email, User.deleted_at.is_(None)).first()

    # Timing-safe-ish: sempre verifica um hash, mesmo que o utilizador não exista,
    # para não revelar por tempo de resposta se o email está registado.
    dummy_hash = "$argon2id$v=19$m=65536,t=3,p=2$" + "A" * 43 + "$" + "B" * 43
    password_hash = user.password_hash if user else dummy_hash
    password_ok = verify_password(payload.password, password_hash)

    if not user or not user.is_active or not password_ok:
        time.sleep(login_failure_delay_seconds())
        audit_log(
            actor_id=str(user.id) if user else "desconhecido",
            action="login",
            resource="auth",
            ip_address=client_ip(request),
            user_agent=request.headers.get("user-agent", ""),
            outcome="failure",
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais inválidas")

    if user.role.value in MFA_MANDATORY_ROLES or user.mfa_enabled:
        if not payload.totp_code:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Código MFA (TOTP) obrigatório")
        # A validação real do código TOTP (pyotp) fica em app/services/mfa.py —
        # placeholder documentado: TODO antes de produção.

    access = create_access_token(subject=str(user.id), role=user.role)
    refresh, _jti = create_refresh_token(subject=str(user.id), role=user.role)
    # TODO: persistir `_jti` em Redis (allowlist de refresh tokens) para suportar
    # revogação — ver docs/ARCHITECTURE.md § Sessão.

    audit_log(
        actor_id=str(user.id),
        action="login",
        resource="auth",
        ip_address=client_ip(request),
        user_agent=request.headers.get("user-agent", ""),
        outcome="success",
    )
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest) -> TokenResponse:
    try:
        claims = decode_token(payload.refresh_token, expected_type="refresh")
    except InvalidTokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token inválido") from exc

    from app.core.security import Role  # import local para evitar ciclo

    role = Role(claims["role"])
    access = create_access_token(subject=claims["sub"], role=role)
    new_refresh, _jti = create_refresh_token(subject=claims["sub"], role=role)
    # TODO: invalidar o `jti` antigo em Redis e registar o novo (rotação).
    return TokenResponse(access_token=access, refresh_token=new_refresh)


@router.get("/me", response_model=MeResponse)
def me(
    current: CurrentUser = Depends(get_current_user), db: Session = Depends(get_db)
) -> MeResponse:
    user = db.get(User, current.user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Utilizador não encontrado")
    return MeResponse(
        user_id=str(user.id),
        email=user.email,
        role=user.role,
        full_name=user.full_name,
        redirect_url=_REDIRECTS[user.role.value],
        mfa_enabled=user.mfa_enabled,
    )
