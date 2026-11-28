"""Testes unitários das dependências de autenticação/autorização (app/api/deps.py)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import CurrentUser, client_ip, get_current_user, require_roles
from app.core.security import Role, create_access_token


def test_get_current_user_sem_credenciais_rejeitado():
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(None)
    assert exc_info.value.status_code == 401


def test_get_current_user_token_invalido_rejeitado():
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="lixo.nao.e.jwt")
    with pytest.raises(HTTPException) as exc_info:
        get_current_user(credentials)
    assert exc_info.value.status_code == 401


def test_get_current_user_token_valido_devolve_current_user():
    token = create_access_token(subject="user-1", role=Role.DOADOR)
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)

    current = get_current_user(credentials)
    assert current.user_id == "user-1"
    assert current.role == Role.DOADOR
    assert current.jti


def test_require_roles_permite_role_autorizada():
    checker = require_roles(Role.ADMIN, Role.FUNCIONARIO)
    user = CurrentUser(user_id="u1", role=Role.ADMIN, jti="j1")
    assert checker(user) is user


def test_require_roles_bloqueia_role_nao_autorizada():
    checker = require_roles(Role.ADMIN)
    user = CurrentUser(user_id="u1", role=Role.DOADOR, jti="j1")
    with pytest.raises(HTTPException) as exc_info:
        checker(user)
    assert exc_info.value.status_code == 403


def test_client_ip_usa_x_forwarded_for_quando_presente():
    request = SimpleNamespace(
        headers={"x-forwarded-for": "203.0.113.9, 10.0.0.1"},
        client=SimpleNamespace(host="10.0.0.1"),
    )
    assert client_ip(request) == "203.0.113.9"  # type: ignore[arg-type]


def test_client_ip_usa_client_host_sem_forwarded_for():
    request = SimpleNamespace(headers={}, client=SimpleNamespace(host="192.0.2.1"))
    assert client_ip(request) == "192.0.2.1"  # type: ignore[arg-type]


def test_client_ip_desconhecido_sem_client():
    request = SimpleNamespace(headers={}, client=None)
    assert client_ip(request) == "desconhecido"  # type: ignore[arg-type]
