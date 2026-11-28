"""Painel de campanhas de notificação para o admin (RF3).

Implementado: disparo de uma tarefa Celery existente (lembrete de vacina)
para demonstrar a integração ponta-a-ponta. O painel completo de
segmentação/agendamento/taxa de abertura fica como TODO documentado.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr

from app.api.deps import CurrentUser, require_roles
from app.core.security import Role
from app.tasks.notificacoes import enviar_lembrete_vacina

router = APIRouter(prefix="/notificacoes", tags=["notificacoes"])


class DispararLembreteRequest(BaseModel):
    evento_id: str
    doador_id: str
    email: EmailStr


@router.post("/lembrete-vacina")
def disparar_lembrete_vacina(
    payload: DispararLembreteRequest,
    current: CurrentUser = Depends(require_roles(Role.ADMIN, Role.FUNCIONARIO)),
) -> dict[str, str]:
    enviar_lembrete_vacina.delay(payload.evento_id, payload.doador_id, payload.email)
    return {"status": "tarefa agendada"}


# TODO: endpoints de segmentação de campanha, agendamento e taxa de
# abertura (requer tabela de campanhas + tracking de aberturas de email).
