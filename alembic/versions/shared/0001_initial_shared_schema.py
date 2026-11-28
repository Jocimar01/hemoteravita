"""initial shared schema — users, doadores, colheitas, bolsas, encomendas, auditoria

Revision ID: 0001_initial_shared
Revises:
Create Date: 2026-11-27

"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0001_initial_shared"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA IF NOT EXISTS shared")

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(320), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column(
            "role",
            postgresql.ENUM(
                "doador", "comprador", "clinica", "admin", "funcionario", name="user_role"
            ),
            nullable=False,
        ),
        sa.Column("full_name", sa.String(200), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column("mfa_enabled", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("mfa_secret", sa.String(64), nullable=True),
        sa.Column("tenant_schema", sa.String(63), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        schema="shared",
    )

    op.create_table(
        "doadores",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.users.id"),
            nullable=False,
        ),
        sa.Column("nome_animal", sa.String(120), nullable=False),
        sa.Column("especie", postgresql.ENUM("cao", "gato", name="especie_animal"), nullable=False),
        sa.Column("raca", sa.String(80), nullable=True),
        sa.Column("data_nascimento", sa.Date, nullable=False),
        sa.Column("peso_kg", sa.Numeric(5, 2), nullable=False),
        sa.Column("tipo_sanguineo", sa.String(20), nullable=True),
        sa.Column("ultima_colheita_em", sa.Date, nullable=True),
        sa.Column("total_colheitas", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        schema="shared",
    )

    op.create_table(
        "colheitas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "doador_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.doadores.id"),
            nullable=False,
        ),
        sa.Column("data", sa.Date, nullable=False),
        sa.Column("volume_ml", sa.Integer, nullable=False),
        sa.Column("aprovado_em_testagem", sa.Boolean, nullable=False, server_default=sa.true()),
        schema="shared",
    )

    op.create_table(
        "bolsas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "doador_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.doadores.id"),
            nullable=False,
        ),
        sa.Column("tipo_sanguineo", sa.String(20), nullable=False),
        sa.Column("especie", sa.String(10), nullable=False),
        sa.Column("volume_ml", sa.Integer, nullable=False),
        sa.Column("preco", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "estado_atual",
            postgresql.ENUM(
                "colheita",
                "testagem",
                "armazenamento",
                "reservada",
                "entregue",
                "descartada",
                name="estado_bolsa",
            ),
            nullable=False,
            server_default="colheita",
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        schema="shared",
    )

    op.create_table(
        "bolsa_eventos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "bolsa_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.bolsas.id"),
            nullable=False,
        ),
        sa.Column(
            "estado",
            postgresql.ENUM(
                "colheita",
                "testagem",
                "armazenamento",
                "reservada",
                "entregue",
                "descartada",
                name="estado_bolsa",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("descricao", sa.String(300), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column(
            "criado_por_user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.users.id"),
            nullable=True,
        ),
        schema="shared",
    )

    op.create_table(
        "encomendas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "comprador_user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.users.id"),
            nullable=False,
        ),
        sa.Column(
            "estado",
            postgresql.ENUM(
                "confirmado",
                "preparado",
                "em_transito",
                "entregue",
                "cancelado",
                name="estado_encomenda",
            ),
            nullable=False,
            server_default="confirmado",
        ),
        sa.Column("total", sa.Numeric(10, 2), nullable=False),
        sa.Column("entrega_urgente", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        schema="shared",
    )

    op.create_table(
        "encomenda_itens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "encomenda_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.encomendas.id"),
            nullable=False,
        ),
        sa.Column(
            "bolsa_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.bolsas.id"),
            nullable=False,
        ),
        sa.Column("preco_unitario", sa.Numeric(10, 2), nullable=False),
        schema="shared",
    )

    op.create_table(
        "auditoria_eventos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "actor_user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("shared.users.id"),
            nullable=True,
        ),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("resource", sa.String(200), nullable=False),
        sa.Column("ip_address", sa.String(45), nullable=False),
        sa.Column("user_agent", sa.String(500), nullable=False),
        sa.Column("outcome", sa.String(20), nullable=False, server_default="success"),
        sa.Column("details", postgresql.JSONB, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        schema="shared",
    )
    # Auditoria é append-only: revogar UPDATE/DELETE do role de runtime da
    # aplicação é feito fora do Alembic, no script de provisionamento de
    # permissões do Postgres (ver scripts/seed.py / docs/DEPLOY.md).


def downgrade() -> None:
    op.drop_table("auditoria_eventos", schema="shared")
    op.drop_table("encomenda_itens", schema="shared")
    op.drop_table("encomendas", schema="shared")
    op.drop_table("bolsa_eventos", schema="shared")
    op.drop_table("bolsas", schema="shared")
    op.drop_table("colheitas", schema="shared")
    op.drop_table("doadores", schema="shared")
    op.drop_table("users", schema="shared")
    op.execute("DROP TYPE IF EXISTS shared.estado_encomenda")
    op.execute("DROP TYPE IF EXISTS shared.estado_bolsa")
    op.execute("DROP TYPE IF EXISTS shared.especie_animal")
    op.execute("DROP TYPE IF EXISTS shared.user_role")
