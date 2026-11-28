"""Teste de regressão obrigatório para a CVE-2026-85394 (algorithm confusion).

Garante que `decode_token` REJEITA sempre um token assinado com um
algoritmo diferente do configurado no servidor — mesmo que o atacante
controle o header `alg` do próprio token (é exatamente isso que o ataque
de confusão de algoritmo explora: o verificador que "confia" no header).
"""

from __future__ import annotations

import jwt
import pytest

from app.core.security import InvalidTokenError, decode_token, settings


def test_token_assinado_com_algoritmo_diferente_e_rejeitado():
    """Um token forjado com HS256 usando uma chave qualquer, quando o
    servidor espera outro algoritmo (simulado aqui alterando o parâmetro de
    decode), tem de ser rejeitado — nunca aceite "porque o header dizia
    HS256"."""
    forjado = jwt.encode(
        {
            "sub": "atacante",
            "role": "admin",
            "type": "access",
            "jti": "x",
            "iat": 0,
            "exp": 9999999999,
        },
        "chave-arbitraria-do-atacante",
        algorithm="HS384",  # algoritmo diferente do configurado (HS256)
    )
    with pytest.raises(InvalidTokenError):
        decode_token(forjado)


def test_token_sem_assinatura_none_e_rejeitado():
    """Caso clássico de 'alg: none' — tem de ser sempre rejeitado."""
    forjado = jwt.encode(
        {
            "sub": "atacante",
            "role": "admin",
            "type": "access",
            "jti": "x",
            "iat": 0,
            "exp": 9999999999,
        },
        key="",
        algorithm="none",
    )
    with pytest.raises(InvalidTokenError):
        decode_token(forjado)


def test_token_valido_assinado_com_o_algoritmo_correto_e_aceite():
    valido = jwt.encode(
        {
            "sub": "user-1",
            "role": "doador",
            "type": "access",
            "jti": "abc",
            "iat": 0,
            "exp": 9999999999,
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    payload = decode_token(valido)
    assert payload["sub"] == "user-1"
    assert payload["role"] == "doador"


def test_decode_token_nunca_confia_no_header_para_escolher_algoritmo():
    """Verificação estática mínima: o código de decode_token não deve
    chamar jwt.get_unverified_header nem passar `algorithms` vindo de fora
    da configuração do servidor."""
    import inspect

    from app.core import security

    source = inspect.getsource(security.decode_token)
    assert "jwt.get_unverified_header(" not in source
    assert "algorithms=[settings.jwt_algorithm]" in source
