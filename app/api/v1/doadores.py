from __future__ import annotations

import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import CurrentUser, get_current_user, get_db, require_roles
from app.core.security import Role
from app.models.doador import Doador
from app.schemas.doador import DoadorCreate, DoadorOut, ElegibilidadeOut
from app.services.elegibilidade import DoadorElegibilidadeInput, calcular_elegibilidade

router = APIRouter(prefix="/doadores", tags=["doadores"])


@router.post("", response_model=DoadorOut, status_code=status.HTTP_201_CREATED)
def criar_doador(
    payload: DoadorCreate,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(require_roles(Role.DOADOR, Role.ADMIN, Role.FUNCIONARIO)),
) -> Doador:
    doador = Doador(
        user_id=uuid.UUID(current.user_id),
        nome_animal=payload.nome_animal,
        especie=payload.especie,
        raca=payload.raca,
        data_nascimento=payload.data_nascimento,
        peso_kg=payload.peso_kg,
        tipo_sanguineo=payload.tipo_sanguineo,
    )
    db.add(doador)
    db.commit()
    db.refresh(doador)
    return doador


@router.get("/{doador_id}/elegibilidade", response_model=ElegibilidadeOut)
def elegibilidade(
    doador_id: uuid.UUID,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
) -> ElegibilidadeOut:
    doador = db.get(Doador, doador_id)
    if doador is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Doador não encontrado")

    reprovacoes = sum(
        1
        for c in sorted(doador.colheitas, key=lambda c: c.data, reverse=True)[:2]
        if not c.aprovado_em_testagem
    )

    resultado = calcular_elegibilidade(
        DoadorElegibilidadeInput(
            especie=doador.especie,
            data_nascimento=doador.data_nascimento,
            peso_kg=float(doador.peso_kg),
            ultima_colheita_em=doador.ultima_colheita_em,
            reprovacoes_recentes=reprovacoes,
            hoje=date.today(),
        )
    )
    return ElegibilidadeOut(
        elegivel=resultado.elegivel,
        score=resultado.score,
        motivos=resultado.motivos,
        proxima_data_possivel=resultado.proxima_data_possivel,
    )


@router.post("/{doador_id}/agendar-colheita", status_code=status.HTTP_201_CREATED)
def agendar_colheita(
    doador_id: uuid.UUID,
    data_pretendida: date,
    db: Session = Depends(get_db),
    current: CurrentUser = Depends(get_current_user),
) -> dict[str, str]:
    doador = db.get(Doador, doador_id)
    if doador is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Doador não encontrado")

    reprovacoes = sum(1 for c in doador.colheitas[-2:] if not c.aprovado_em_testagem)
    resultado = calcular_elegibilidade(
        DoadorElegibilidadeInput(
            especie=doador.especie,
            data_nascimento=doador.data_nascimento,
            peso_kg=float(doador.peso_kg),
            ultima_colheita_em=doador.ultima_colheita_em,
            reprovacoes_recentes=reprovacoes,
            hoje=data_pretendida,
        )
    )
    if not resultado.elegivel:
        raise HTTPException(status.HTTP_409_CONFLICT, detail={"motivos": resultado.motivos})

    # TODO: criar registo de agendamento (tabela própria) + disparar tarefa
    # Celery de confirmação por email (app/tasks/notificacoes.py).
    return {"status": "agendado", "data": data_pretendida.isoformat()}
