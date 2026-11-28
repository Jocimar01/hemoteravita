"""Dashboard da clínica parceira (B2B) — preços especiais, stock reservado,
pedidos prioritários, resultados laboratoriais (RF2, RF4 § Portal de
Resultados). MFA obrigatório — reforçado em require_roles + verificação
no login (app/api/v1/auth.py).
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from pydantic import BaseModel

from app.api.deps import CurrentUser, require_roles
from app.core.security import Role

router = APIRouter(prefix="/clinicas", tags=["clinicas"])


class ResultadoLaboratorialOut(BaseModel):
    id: uuid.UUID
    pedido_id: uuid.UUID
    disponivel_em: str
    url_download_assinado: str


@router.get("/me/precos-especiais")
def precos_especiais(current: CurrentUser = Depends(require_roles(Role.CLINICA))) -> dict[str, str]:
    # TODO: tabela de preços B2B por clínica (contrato comercial) — fora do
    # âmbito deste scaffold. Estrutura de dados sugerida em docs/ARCHITECTURE.md.
    return {"status": "endpoint reservado a clínicas parceiras autenticadas com MFA"}


@router.post("/resultados-laboratoriais/{pedido_id}", status_code=status.HTTP_201_CREATED)
async def upload_resultado(
    pedido_id: uuid.UUID,
    ficheiro: UploadFile,
    current: CurrentUser = Depends(require_roles(Role.ADMIN, Role.FUNCIONARIO)),
) -> dict[str, str]:
    if ficheiro.content_type != "application/pdf":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Apenas PDF assinado é aceite")
    # TODO: validar assinatura digital do PDF, guardar em storage com acesso
    # restrito à clínica que fez o pedido (política de acesso em
    # docs/ARCHITECTURE.md § Portal de Resultados), e disparar notificação.
    return {"status": "recebido", "pedido_id": str(pedido_id)}
