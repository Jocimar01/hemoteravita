#!/usr/bin/env python3
"""Popula a base de dados com dados de exemplo para desenvolvimento local.

NUNCA correr contra uma base de dados de produção.
"""

from __future__ import annotations

import sys
import uuid
from datetime import date

from app.core.config import get_settings
from app.core.db import SessionLocal
from app.core.security import Role, hash_password
from app.models.doador import Doador
from app.models.user import User


def main() -> None:
    settings = get_settings()
    if settings.app_env == "production":
        print(
            "Recusado: APP_ENV=production. Este script é só para desenvolvimento.", file=sys.stderr
        )
        sys.exit(1)

    db = SessionLocal()
    try:
        admin = User(
            id=uuid.uuid4(),
            email="admin@hemoteravita.pt",
            password_hash=hash_password("ChangeMe123!"),
            role=Role.ADMIN,
            full_name="Administrador Hemoteravita",
            mfa_enabled=False,  # ativar MFA real antes de usar fora do dev local
        )
        doador_user = User(
            id=uuid.uuid4(),
            email="doador.exemplo@hemoteravita.pt",
            password_hash=hash_password("ChangeMe123!"),
            role=Role.DOADOR,
            full_name="Dono do Doador Exemplo",
        )
        db.add_all([admin, doador_user])
        db.flush()

        doador = Doador(
            id=uuid.uuid4(),
            user_id=doador_user.id,
            nome_animal="Bolinha",
            especie="cao",
            raca="Labrador",
            data_nascimento=date(2022, 3, 15),
            peso_kg=28.0,
            tipo_sanguineo="DEA 1.1 negativo",
        )
        db.add(doador)
        db.commit()
        print(
            "Seed concluido: admin@hemoteravita.pt / doador.exemplo@hemoteravita.pt "
            "(password: ChangeMe123!)"
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
