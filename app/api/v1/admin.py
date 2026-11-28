"""Backoffice — gestão de doadores/compradores/clínicas, stock, encomendas,
notificações, relatórios e auditoria (RF2). MFA obrigatório.
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, get_db, require_roles
from app.core.security import Role
from app.models.auditoria import AuditoriaEvento

router = APIRouter(prefix="/admin", tags=["admin"])


class AuditoriaEventoOut(BaseModel):
    id: uuid.UUID
    actor_user_id: uuid.UUID | None
    action: str
    resource: str
    outcome: str

    model_config = {"from_attributes": True}


@router.get("/auditoria", response_model=list[AuditoriaEventoOut])
def listar_auditoria(
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(require_roles(Role.ADMIN)),
    limit: int = Query(default=50, le=500),
) -> list[AuditoriaEventoOut]:
    stmt = select(AuditoriaEvento).order_by(AuditoriaEvento.created_at.desc()).limit(limit)
    eventos = db.execute(stmt).scalars().all()
    return [AuditoriaEventoOut.model_validate(e) for e in eventos]


# TODO (fora do âmbito deste scaffold, estrutura preparada):
#   - CRUD completo de utilizadores (doadores/compradores/clínicas)
#   - gestão de stock de bolsas (ligado a app/models/bolsa.py)
#   - painel de campanhas de notificação (ligado a app/tasks/notificacoes.py)
#   - relatórios agregados (ligado a app/services/relatorios.py, a criar)
