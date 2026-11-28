"""Bolsa de sangue animal — rastreabilidade completa por UUID (RF4).

Cada mudança de estado gera um `BolsaEvento` imutável (append-only); nunca
se edita um evento existente, só se insere um novo. Isto é o que permite
dar, a qualquer momento, a história completa da bolsa via QR code.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class EstadoBolsa(StrEnum):
    COLHEITA = "colheita"
    TESTAGEM = "testagem"
    ARMAZENAMENTO = "armazenamento"
    RESERVADA = "reservada"
    ENTREGUE = "entregue"
    DESCARTADA = "descartada"


class Bolsa(Base):
    __tablename__ = "bolsas"
    __table_args__ = {"schema": "shared"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    doador_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.doadores.id"), nullable=False
    )
    tipo_sanguineo: Mapped[str] = mapped_column(String(20), nullable=False)
    especie: Mapped[str] = mapped_column(String(10), nullable=False)
    volume_ml: Mapped[int] = mapped_column(nullable=False)
    preco: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)

    estado_atual: Mapped[EstadoBolsa] = mapped_column(
        Enum(EstadoBolsa, name="estado_bolsa"), default=EstadoBolsa.COLHEITA, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    eventos: Mapped[list[BolsaEvento]] = relationship(
        back_populates="bolsa", order_by="BolsaEvento.criado_em"
    )


class BolsaEvento(Base):
    """Evento imutável no histórico da bolsa (append-only)."""

    __tablename__ = "bolsa_eventos"
    __table_args__ = {"schema": "shared"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    bolsa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.bolsas.id"), nullable=False
    )
    estado: Mapped[EstadoBolsa] = mapped_column(
        Enum(EstadoBolsa, name="estado_bolsa"), nullable=False
    )
    descricao: Mapped[str | None] = mapped_column(String(300), nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    criado_por_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.users.id"), nullable=True
    )

    bolsa: Mapped[Bolsa] = relationship(back_populates="eventos")
