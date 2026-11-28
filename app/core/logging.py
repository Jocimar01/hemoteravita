"""Logging estruturado + registo de auditoria imutável.

Requisito: ISO 27001 A.8.26, NIS2 art. 21/23, Diretiva Cibercrime (registo
  de acesso retido 12 meses), RGPD (nunca logar dados pessoais em claro).
Risco mitigado: fuga de segredos/PII em logs; impossibilidade de
  investigar um incidente por falta de trilha de auditoria.
Custo: overhead marginal de serialização estruturada (JSON) vs. texto livre.
"""

from __future__ import annotations

import logging
import sys
from collections.abc import MutableMapping
from typing import Any, cast

import structlog

_SENSITIVE_KEYS = {"password", "senha", "token", "secret", "jwt", "authorization", "jwt_secret_key"}


def _redact_processor(
    _logger: Any, _method_name: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    for key in list(event_dict.keys()):
        if key.lower() in _SENSITIVE_KEYS:
            event_dict[key] = "***REDACTED***"
    return event_dict


def configure_logging(level: str = "INFO") -> None:
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=level)
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _redact_processor,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.getLevelName(level)),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    return cast("structlog.stdlib.BoundLogger", structlog.get_logger(name))


def audit_log(
    *,
    actor_id: str,
    action: str,
    resource: str,
    ip_address: str,
    user_agent: str,
    outcome: str = "success",
    **extra: Any,
) -> None:
    """Regista um evento de auditoria imutável (ação sensível).

    Em produção, estes eventos devem ser escritos também na tabela
    `auditoria` (app/models/auditoria.py) via trigger de serviço — o log
    estruturado é a cópia operacional de curto prazo; a tabela é a cópia
    de retenção (12 meses, Diretiva Cibercrime / Lei 109/2009).
    """
    logger = get_logger("audit")
    logger.info(
        "audit_event",
        actor_id=actor_id,
        action=action,
        resource=resource,
        ip_address=ip_address,
        user_agent=user_agent,
        outcome=outcome,
        **extra,
    )
