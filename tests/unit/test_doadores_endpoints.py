"""Testes unitários dos endpoints de doadores (criação, elegibilidade,
agendamento) usando um duplo de `Session` em vez de PostgreSQL real —
a lógica de elegibilidade em si já tem cobertura dedicada em
tests/unit/test_elegibilidade.py; aqui cobrimos a camada HTTP/roteamento."""

from __future__ import annotations

import uuid
from datetime import date, timedelta

import pytest
from fastapi import HTTPException

from app.api.deps import CurrentUser
from app.api.v1.doadores import agendar_colheita, criar_doador, elegibilidade
from app.core.security import Role
from app.schemas.doador import DoadorCreate


class _FakeDB:
    def __init__(self, doador=None):
        self._doador = doador
        self.added = []
        self.committed = False

    def add(self, obj):
        self.added.append(obj)

    def commit(self):
        self.committed = True

    def refresh(self, _obj):
        return None

    def get(self, _model, _id):
        return self._doador


def _fake_doador(*, especie="cao", peso_kg=28.0, ultima_colheita_em=None, colheitas=None):
    from types import SimpleNamespace

    return SimpleNamespace(
        id=uuid.uuid4(),
        especie=especie,
        data_nascimento=date(2022, 1, 1),
        peso_kg=peso_kg,
        ultima_colheita_em=ultima_colheita_em,
        colheitas=colheitas or [],
    )


def test_criar_doador_cria_e_devolve_registo():
    db = _FakeDB()
    current = CurrentUser(user_id=str(uuid.uuid4()), role=Role.DOADOR, jti="j1")
    payload = DoadorCreate(
        nome_animal="Bolinha",
        especie="cao",
        raca="Labrador",
        data_nascimento=date(2022, 3, 15),
        peso_kg=28.0,
        tipo_sanguineo="DEA 1.1 negativo",
    )

    doador = criar_doador(payload, db, current)  # type: ignore[arg-type]

    assert db.committed
    assert len(db.added) == 1
    assert doador.nome_animal == "Bolinha"


def test_elegibilidade_doador_nao_encontrado_404():
    db = _FakeDB(None)
    current = CurrentUser(user_id="u1", role=Role.DOADOR, jti="j1")
    with pytest.raises(HTTPException) as exc_info:
        elegibilidade(uuid.uuid4(), db, current)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 404


def test_elegibilidade_doador_elegivel():
    doador = _fake_doador(ultima_colheita_em=date.today() - timedelta(days=200))
    db = _FakeDB(doador)
    current = CurrentUser(user_id="u1", role=Role.DOADOR, jti="j1")

    resultado = elegibilidade(doador.id, db, current)  # type: ignore[arg-type]
    assert resultado.elegivel is True


def test_agendar_colheita_bloqueado_por_intervalo_devolve_409():
    doador = _fake_doador(ultima_colheita_em=date.today() - timedelta(days=5))
    db = _FakeDB(doador)
    current = CurrentUser(user_id="u1", role=Role.DOADOR, jti="j1")

    with pytest.raises(HTTPException) as exc_info:
        agendar_colheita(doador.id, date.today(), db, current)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 409


def test_agendar_colheita_elegivel_retorna_agendado():
    doador = _fake_doador(ultima_colheita_em=date.today() - timedelta(days=200))
    db = _FakeDB(doador)
    current = CurrentUser(user_id="u1", role=Role.DOADOR, jti="j1")

    resultado = agendar_colheita(doador.id, date.today(), db, current)  # type: ignore[arg-type]
    assert resultado["status"] == "agendado"
