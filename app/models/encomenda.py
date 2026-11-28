"""Encomenda de bolsas (comprador particular ou clínica parceira)."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class EstadoEncomenda(StrEnum):
    CONFIRMADO = "confirmado"
    PREPARADO = "preparado"
    EM_TRANSITO = "em_transito"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"


class Encomenda(Base):
    __tablename__ = "encomendas"
    __table_args__ = {"schema": "shared"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    comprador_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.users.id"), nullable=False
    )
    estado: Mapped[EstadoEncomenda] = mapped_column(
        Enum(EstadoEncomenda, name="estado_encomenda"),
        default=EstadoEncomenda.CONFIRMADO,
        nullable=False,
    )
    total: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    entrega_urgente: Mapped[bool] = mapped_column(default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    itens: Mapped[list[EncomendaItem]] = relationship(back_populates="encomenda")


class EncomendaItem(Base):
    __tablename__ = "encomenda_itens"
    __table_args__ = {"schema": "shared"}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    encomenda_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.encomendas.id"), nullable=False
    )
    bolsa_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("shared.bolsas.id"), nullable=False
    )
    preco_unitario: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)

    encomenda: Mapped[Encomenda] = relationship(back_populates="itens")
