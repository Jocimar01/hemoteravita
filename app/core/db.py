"""Engine e sessão SQLAlchemy 2.x (estilo declarativo moderno, async-ready).

Decisão: schema `shared` para dados globais (utilizadores, roles) e um
  schema por tenant (clínica parceira) para dados que fazem sentido
  isolar — ver alembic/env.py e docs/ARCHITECTURE.md § Multi-tenancy.
"""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, pool_pre_ping=True, pool_size=10, max_overflow=20)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def tenant_session(schema: str) -> Session:
    """Devolve uma sessão com `search_path` apontado para o schema do tenant.

    Usar apenas para operações explicitamente multi-tenant (ex.: stock de
    uma clínica parceira). Dados globais (utilizadores, roles) vivem sempre
    em `shared` e usam `get_db()`.
    """
    db = SessionLocal()
    db.execute(text(f'SET search_path TO "{schema}", shared, public'))  # noqa: S608 — schema validado antes de chegar aqui
    return db
