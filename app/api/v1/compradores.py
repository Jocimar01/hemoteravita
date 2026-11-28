"""Dashboard do comprador (particular ou clínica sem contrato B2B) — RF2.

Implementado: histórico de encomendas + tracking de estado.
TODO (fora do âmbito deste scaffold): checkout/pagamento, carrinho
persistente — ver docs/ARCHITECTURE.md § Roadmap.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, get_current_user, get_db
from app.models.encomenda import Encomenda, EstadoEncomenda

router = APIRouter(prefix="/compradores", tags=["compradores"])


class EncomendaOut(BaseModel):
    id: uuid.UUID
    estado: EstadoEncomenda
    total: float
    entrega_urgente: bool

    model_config = {"from_attributes": True}


@router.get("/me/encomendas", response_model=list[EncomendaOut])
def minhas_encomendas(
    db: Session = Depends(get_db), current: CurrentUser = Depends(get_current_user)
) -> list[EncomendaOut]:
    stmt = select(Encomenda).where(Encomenda.comprador_user_id == uuid.UUID(current.user_id))
    encomendas = db.execute(stmt).scalars().all()
    return [EncomendaOut.model_validate(e) for e in encomendas]


@router.post("/me/encomendas/{encomenda_id}/entrega-urgente", status_code=status.HTTP_200_OK)
def pedir_entrega_urgente(
    encomenda_id: uuid.UUID,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
) -> dict[str, str]:
    encomenda = db.get(Encomenda, encomenda_id)
    if encomenda is None or str(encomenda.comprador_user_id) != current.user_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Encomenda não encontrada")
    if encomenda.estado in (EstadoEncomenda.ENTREGUE, EstadoEncomenda.CANCELADO):
        raise HTTPException(status.HTTP_409_CONFLICT, "Encomenda já fechada")

    encomenda.entrega_urgente = True
    db.commit()
    # TODO: disparar tarefa Celery de notificação à logística (app/tasks/notificacoes.py).
    return {"status": "pedido registado"}
