from __future__ import annotations

import uuid
from datetime import date

from pydantic import BaseModel, Field


class DoadorCreate(BaseModel):
    nome_animal: str = Field(min_length=1, max_length=120)
    especie: str = Field(pattern="^(cao|gato)$")
    raca: str | None = None
    data_nascimento: date
    peso_kg: float = Field(gt=0, le=120)
    tipo_sanguineo: str | None = None


class DoadorOut(BaseModel):
    id: uuid.UUID
    nome_animal: str
    especie: str
    peso_kg: float
    total_colheitas: int
    ultima_colheita_em: date | None

    model_config = {"from_attributes": True}


class ElegibilidadeOut(BaseModel):
    elegivel: bool
    score: int = Field(ge=0, le=100)
    motivos: list[str]
    proxima_data_possivel: date | None
