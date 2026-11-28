"""Catálogo de bolsas disponíveis (RF1 — página pública «Produtos»).

Implementado: listagem filtrável (o que o enunciado pede explicitamente:
"filtro por espécie, tipo de bolsa, disponibilidade e preço"). Escrita
(criação de stock) é feita pelo backoffice — ver app/api/v1/admin.py.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.bolsa import Bolsa, EstadoBolsa

router = APIRouter(prefix="/produtos", tags=["produtos"])


class BolsaCatalogoOut(BaseModel):
    id: uuid.UUID
    especie: str
    tipo_sanguineo: str
    volume_ml: int
    preco: float
    disponivel: bool

    model_config = {"from_attributes": True}


@router.get("", response_model=list[BolsaCatalogoOut])
def listar_catalogo(
    db: Session = Depends(get_db),
    especie: str | None = Query(default=None, pattern="^(cao|gato)$"),
    tipo_sanguineo: str | None = None,
    preco_max: float | None = Query(default=None, gt=0),
    apenas_disponiveis: bool = True,
) -> list[BolsaCatalogoOut]:
    stmt = select(Bolsa)
    if especie:
        stmt = stmt.where(Bolsa.especie == especie)
    if tipo_sanguineo:
        stmt = stmt.where(Bolsa.tipo_sanguineo == tipo_sanguineo)
    if preco_max is not None:
        stmt = stmt.where(Bolsa.preco <= preco_max)
    if apenas_disponiveis:
        stmt = stmt.where(Bolsa.estado_atual == EstadoBolsa.ARMAZENAMENTO)

    bolsas = db.execute(stmt).scalars().all()
    return [
        BolsaCatalogoOut(
            id=b.id,
            especie=b.especie,
            tipo_sanguineo=b.tipo_sanguineo,
            volume_ml=b.volume_ml,
            preco=float(b.preco),
            disponivel=b.estado_atual == EstadoBolsa.ARMAZENAMENTO,
        )
        for b in bolsas
    ]
