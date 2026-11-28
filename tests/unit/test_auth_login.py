"""Testes unitários do endpoint único de login e do /auth/me.

Usa duplos de teste (fakes) para `Session` e `Request` em vez de uma base
de dados real — o objetivo aqui é validar a lógica de autenticação
(RF2 "Regra de ouro") isoladamente, não o mapeamento ORM (coberto pelos
modelos + migração Alembic).
"""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.api.v1.auth import login, me, refresh_token
from app.core.security import Role, create_refresh_token, hash_password
from app.schemas.auth import LoginRequest, RefreshRequest


class _FakeQuery:
    def __init__(self, result):
        self._result = result

    def filter(self, *_args, **_kwargs):
        return self

    def first(self):
        return self._result


class _FakeDB:
    def __init__(self, user=None):
        self._user = user

    def query(self, _model):
        return _FakeQuery(self._user)

    def get(self, _model, _id):
        return self._user


def _fake_request(forwarded_for: str | None = None) -> SimpleNamespace:
    headers = {"user-agent": "pytest"}
    if forwarded_for:
        headers["x-forwarded-for"] = forwarded_for
    return SimpleNamespace(headers=headers, client=SimpleNamespace(host="127.0.0.1"))


def _make_user(*, role: Role, mfa_enabled: bool = False, password: str = "Senha123!"):
    return SimpleNamespace(
        id=uuid.uuid4(),
        email="user@hemoteravita.pt",
        password_hash=hash_password(password),
        role=role,
        full_name="Utilizador Teste",
        is_active=True,
        mfa_enabled=mfa_enabled,
        deleted_at=None,
    )


def test_login_sucesso_doador_sem_mfa():
    user = _make_user(role=Role.DOADOR)
    db = _FakeDB(user)
    payload = LoginRequest(email=user.email, password="Senha123!")

    result = login(payload, _fake_request(), db)  # type: ignore[arg-type]

    assert result.access_token
    assert result.refresh_token
    assert result.token_type == "bearer"


def test_login_password_errada_rejeitada():
    user = _make_user(role=Role.DOADOR)
    db = _FakeDB(user)
    payload = LoginRequest(email=user.email, password="password-errada")

    with pytest.raises(HTTPException) as exc_info:
        login(payload, _fake_request(), db)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 401


def test_login_utilizador_inexistente_rejeitado_com_mesmo_erro():
    """Não deve distinguir 'utilizador não existe' de 'password errada' —
    mitigação de user enumeration (OWASP ASVS V2.1.1)."""
    db = _FakeDB(None)
    payload = LoginRequest(email="ninguem@hemoteravita.pt", password="qualquer")

    with pytest.raises(HTTPException) as exc_info:
        login(payload, _fake_request("203.0.113.7"), db)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 401


def test_login_admin_sem_totp_exige_mfa():
    user = _make_user(role=Role.ADMIN)
    db = _FakeDB(user)
    payload = LoginRequest(email=user.email, password="Senha123!")

    with pytest.raises(HTTPException) as exc_info:
        login(payload, _fake_request(), db)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 401
    assert "MFA" in str(exc_info.value.detail)


def test_login_admin_com_totp_presente_passa_pela_verificacao_de_presenca():
    """Scaffold: a validação real do código TOTP é um TODO documentado
    (app/services/mfa.py); este teste cobre apenas que, com um código
    presente, o login não é bloqueado pela exigência de MFA."""
    user = _make_user(role=Role.ADMIN)
    db = _FakeDB(user)
    payload = LoginRequest(email=user.email, password="Senha123!", totp_code="123456")

    result = login(payload, _fake_request(), db)  # type: ignore[arg-type]
    assert result.access_token


def test_refresh_token_invalido_rejeitado():
    with pytest.raises(HTTPException) as exc_info:
        refresh_token(RefreshRequest(refresh_token="token.invalido.aqui"))
    assert exc_info.value.status_code == 401


def test_refresh_token_valido_emite_novo_par():
    refresh, _jti = create_refresh_token(subject="user-1", role=Role.DOADOR)
    result = refresh_token(RefreshRequest(refresh_token=refresh))
    assert result.access_token
    assert result.refresh_token


def test_me_devolve_redirect_url_calculado_pelo_backend():
    user = _make_user(role=Role.CLINICA)
    db = _FakeDB(user)
    current = SimpleNamespace(user_id=str(user.id), role=Role.CLINICA, jti="abc")

    result = me(current, db)  # type: ignore[arg-type]
    assert result.redirect_url == "/dashboard/clinica"


def test_me_utilizador_nao_encontrado_404():
    db = _FakeDB(None)
    current = SimpleNamespace(user_id=str(uuid.uuid4()), role=Role.DOADOR, jti="abc")

    with pytest.raises(HTTPException) as exc_info:
        me(current, db)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 404
