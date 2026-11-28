"""Tarefas assíncronas de notificação (RF3).

Implementado: esqueleto idempotente (ETag-like via `evento_id`) pronto para
  a fase mobile (RF4 § Offline-First) — o cliente pode reenviar o mesmo
  `evento_id` sem duplicar notificações.
TODO: integração real SMTP/Firebase — ver .env.example para as variáveis
  já preparadas (SMTP_*, FIREBASE_SERVER_KEY).
"""

from __future__ import annotations

from typing import Any

from app.core.logging import get_logger
from app.tasks.celery_app import celery_app

logger = get_logger("tasks.notificacoes")

_enviados: set[str] = set()  # placeholder in-memory; produção usa Redis SETNX


@celery_app.task(name="notificacoes.enviar_lembrete_vacina", bind=True, max_retries=3)  # type: ignore[misc]
def enviar_lembrete_vacina(
    self: Any, evento_id: str, doador_id: str, email: str
) -> dict[str, str]:
    if evento_id in _enviados:
        logger.info("notificacao_ja_enviada", evento_id=evento_id)
        return {"status": "ja_enviado"}

    try:
        # TODO: enviar email real via SMTP (settings em app.core.config).
        logger.info("notificacao_enviada", evento_id=evento_id, doador_id=doador_id, canal="email")
        _enviados.add(evento_id)
        return {"status": "enviado"}
    except Exception as exc:  # pragma: no cover - placeholder de retry
        raise self.retry(exc=exc, countdown=60) from exc


@celery_app.task(name="notificacoes.notificar_mudanca_estado_encomenda")  # type: ignore[misc]
def notificar_mudanca_estado_encomenda(
    encomenda_id: str, novo_estado: str, email: str
) -> dict[str, str]:
    logger.info("notificacao_estado_encomenda", encomenda_id=encomenda_id, novo_estado=novo_estado)
    # TODO: enviar email/push real.
    return {"status": "enviado"}
