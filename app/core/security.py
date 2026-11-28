"""Autenticação, hashing de passwords e rate limiting.

DECISÃO CRÍTICA DE SEGURANÇA — escolha de biblioteca JWT
=========================================================
Requisito: autenticação JWT assinada (RF2).
Risco: a biblioteca `python-jose` (<=3.5.0) permite "algorithm confusion"
  (CVE-2026-85394) — um atacante pode usar a chave pública de um par RS256
  como segredo HMAC e forjar tokens HS256 válidos, se o verificador não
  fixar explicitamente os algoritmos aceites.
Decisão: usamos `PyJWT` (não `python-jose`), e em TODAS as chamadas de
  decode fixamos `algorithms=[settings.jwt_algorithm]` explicitamente — a
  biblioteca PyJWT nunca infere o algoritmo a partir do header do token,
  mas documentamos a decisão aqui porque é o ponto mais fácil de regressão
  (um futuro refactor que remova o parâmetro reintroduz a vulnerabilidade).
Custo: nenhum — PyJWT é mais leve e tem menos dependências transitivas que
  python-jose.
Teste de regressão obrigatório: tests/security/test_jwt_algorithm_confusion.py
  garante que um token assinado com um algoritmo diferente do configurado
  é sempre rejeitado.
"""

from __future__ import annotations

import time
import uuid
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import Argon2Error

from app.core.config import get_settings

settings = get_settings()

_hasher = PasswordHasher(
    time_cost=settings.argon2_time_cost,
    memory_cost=settings.argon2_memory_cost_kb,
    parallelism=settings.argon2_parallelism,
)


class Role(StrEnum):
    DOADOR = "doador"
    COMPRADOR = "comprador"
    CLINICA = "clinica"
    ADMIN = "admin"
    FUNCIONARIO = "funcionario"


# Perfis para os quais MFA é obrigatório (RF2) — não opcional em runtime.
MFA_MANDATORY_ROLES = {Role.ADMIN, Role.FUNCIONARIO, Role.CLINICA}


# --------------------------------------------------------------------------
# Password hashing (Argon2id — vencedor da Password Hashing Competition,
# preferido a bcrypt para novos projetos: sem o limite de 72 bytes do bcrypt
# e parâmetros de custo em memória, não só em tempo, o que encarece ataques
# com GPU/ASIC).
# --------------------------------------------------------------------------
def hash_password(plain_password: str) -> str:
    return _hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Devolve sempre um bool — nunca propaga exceção.

    Além de `VerifyMismatchError` (hash válido, password errada), também
    apanha `VerificationError`/`InvalidHash` (hash mal formado, incluindo o
    hash "dummy" usado em app/api/v1/auth.py para timing-safety quando o
    utilizador não existe): um hash ilegível nunca deve ser tratado como um
    erro 500, apenas como "não corresponde".
    """
    try:
        return _hasher.verify(password_hash, plain_password)
    except Argon2Error:
        return False


# --------------------------------------------------------------------------
# JWT — access + refresh tokens
# --------------------------------------------------------------------------
def create_access_token(
    *, subject: str, role: Role, extra_claims: dict[str, Any] | None = None
) -> str:
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role.value,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_access_token_expire_minutes),
        "jti": str(uuid.uuid4()),
    }
    if extra_claims:
        payload.update(extra_claims)
    # ALGORITMO FIXADO NA CODIFICAÇÃO — nunca deixar o chamador escolher.
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(*, subject: str, role: Role) -> tuple[str, str]:
    now = datetime.now(UTC)
    jti = str(uuid.uuid4())
    payload = {
        "sub": subject,
        "role": role.value,
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=settings.jwt_refresh_token_expire_days),
        "jti": jti,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, jti


class InvalidTokenError(Exception):
    pass


def decode_token(token: str, *, expected_type: str | None = None) -> dict[str, Any]:
    """Decodifica e valida um token JWT.

    MITIGAÇÃO CVE-2026-85394 (obrigatória): `algorithms=` é passado
    explicitamente como lista fechada vinda da configuração do servidor —
    NUNCA a partir do header do próprio token (`jwt.get_unverified_header`
    não é usado para decidir o algoritmo em lado nenhum deste módulo).
    Qualquer alteração a esta função tem de preservar essa propriedade;
    ver tests/security/test_jwt_algorithm_confusion.py.
    """
    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],  # <-- lista fechada, nunca dinâmica
            options={"require": ["exp", "iat", "sub", "role", "type", "jti"]},
        )
    except jwt.InvalidTokenError as exc:
        raise InvalidTokenError(str(exc)) from exc

    if expected_type is not None and payload.get("type") != expected_type:
        raise InvalidTokenError(f"esperado token do tipo '{expected_type}'")

    return payload


# --------------------------------------------------------------------------
# Rate limiting de login — atraso aleatório deliberado em falhas (RF técnico)
# --------------------------------------------------------------------------
def login_failure_delay_seconds() -> float:
    import secrets as _secrets

    return 0.150 + _secrets.randbelow(151) / 1000  # 150–300 ms


def now_epoch() -> int:
    return int(time.time())
