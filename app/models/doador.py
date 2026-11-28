"""Doador + histórico de colheitas + score de elegibilidade (RF4)."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class Especie(str):
    CAO = "cao"
    GATO = "gato"


class Doador(Base):
    __tablename__ = "doadores"
    __table_args__ = {"schema": "shared"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.users.id"), nullable=False
    )

    nome_animal: Mapped[str] = mapped_column(String(120), nullable=False)
    especie: Mapped[str] = mapped_column(Enum("cao", "gato", name="especie_animal"), nullable=False)
    raca: Mapped[str | None] = mapped_column(String(80), nullable=True)
    data_nascimento: Mapped[date] = mapped_column(Date, nullable=False)
    peso_kg: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    tipo_sanguineo: Mapped[str | None] = mapped_column(String(20), nullable=True)

    ultima_colheita_em: Mapped[date | None] = mapped_column(Date, nullable=True)
    total_colheitas: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    colheitas: Mapped[list[Colheita]] = relationship(
        back_populates="doador", order_by="Colheita.data"
    )


class Colheita(Base):
    __tablename__ = "colheitas"
    __table_args__ = {"schema": "shared"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    doador_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.doadores.id"), nullable=False
    )
    data: Mapped[date] = mapped_column(Date, nullable=False)
    volume_ml: Mapped[int] = mapped_column(Integer, nullable=False)
    aprovado_em_testagem: Mapped[bool] = mapped_column(default=True, nullable=False)

    doador: Mapped[Doador] = relationship(back_populates="colheitas")
