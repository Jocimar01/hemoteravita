"""Configuração centralizada da aplicação.

Decisão de arquitetura: `pydantic-settings` em vez de `os.environ` espalhado
pelo código.
  (a) Requisito: RGPD art. 32 / ISO 27001 A.8.9 exigem configuração segura e
      auditável — uma única fonte de verdade para segredos facilita a
      auditoria e evita segredos "perdidos" em múltiplos ficheiros.
  (b) Risco mitigado: segredo hardcoded ou divergente entre módulos.
  (c) Custo: uma dependência extra (`pydantic-settings`), já trazida pelo
      FastAPI/Pydantic v2, custo marginal.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Aplicação ---
    app_env: Literal["development", "staging", "production"] = "development"
    app_debug: bool = False
    app_name: str = "Hemoteravita"
    app_host: str = "0.0.0.0"  # nosec B104 — intencional: bind interno do container
    app_port: int = 8000
    allowed_origins: str = ""

    # --- Base de dados ---
    database_url: str
    database_url_sync: str | None = None

    # --- Alembic ---
    alembic_scope: Literal["shared", "tenant"] = "shared"
    alembic_tenant_schema: str = "tenant_exemplo"

    # --- Redis / Celery ---
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # --- JWT ---
    jwt_secret_key: str = Field(..., min_length=32)
    jwt_algorithm: Literal["HS256", "RS256"] = "HS256"
    jwt_access_token_expire_minutes: int = 20
    jwt_refresh_token_expire_days: int = 7

    # --- Password hashing (Argon2id) ---
    argon2_time_cost: int = 3
    argon2_memory_cost_kb: int = 65536
    argon2_parallelism: int = 2

    # --- Rate limiting ---
    rate_limit_login: str = "5/15minutes"

    # --- MFA ---
    mfa_issuer_name: str = "Hemoteravita"

    # --- Observabilidade ---
    log_level: str = "INFO"
    sentry_dsn: str | None = None

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
