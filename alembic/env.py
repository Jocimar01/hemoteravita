"""Alembic multi-tenant: escolhe o `target_metadata` e a pasta de versões
pela variável de ambiente ALEMBIC_SCOPE ("shared" ou "tenant").

Procedimento para migrar um novo tenant (clínica parceira):
  1. Criar o schema: `CREATE SCHEMA tenant_<slug>;`
  2. ALEMBIC_SCOPE=tenant ALEMBIC_TENANT_SCHEMA=tenant_<slug> alembic upgrade head
  3. Registar o schema em `users.tenant_schema` para a conta da clínica.

Decisão: schema-per-tenant (não database-per-tenant) — (a) requisito:
isolar dados de stock/preços por clínica sem duplicar infraestrutura;
(b) risco mitigado: fuga de dados entre clínicas via query mal filtrada
continua possível a nível de aplicação, mas fica impossível a nível de
JOIN acidental entre schemas sem `search_path` explícito; (c) custo: uma
migração por tenant em vez de uma só, mas sem o custo operacional de uma
instância Postgres por cliente.
"""

from __future__ import annotations

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.db import Base

# importar os modelos para popular Base.metadata
from app.models import auditoria, bolsa, doador, encomenda, user  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

scope = os.environ.get("ALEMBIC_SCOPE", "shared")
tenant_schema = os.environ.get("ALEMBIC_TENANT_SCHEMA", "tenant_exemplo")

database_url = os.environ.get("DATABASE_URL_SYNC") or os.environ.get("DATABASE_URL")
if not database_url:
    raise RuntimeError("DATABASE_URL (ou DATABASE_URL_SYNC) não definida no ambiente")
config.set_main_option("sqlalchemy.url", database_url)

if scope == "shared":
    target_metadata = Base.metadata
    version_table_schema = "shared"
    script_location_suffix = "shared"
elif scope == "tenant":
    # Modelos de tenant ainda não existem neste scaffold inicial — preparado
    # para quando o módulo de stock por clínica for implementado.
    target_metadata = Base.metadata
    version_table_schema = tenant_schema
    script_location_suffix = "tenant"
else:
    raise ValueError(f"ALEMBIC_SCOPE inválido: {scope!r} (use 'shared' ou 'tenant')")


def run_migrations_offline() -> None:
    context.configure(
        url=database_url,
        target_metadata=target_metadata,
        version_table_schema=version_table_schema,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        if scope == "tenant":
            connection.execute(f'SET search_path TO "{tenant_schema}", shared, public')  # noqa: S608
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            version_table_schema=version_table_schema,
            include_schemas=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
