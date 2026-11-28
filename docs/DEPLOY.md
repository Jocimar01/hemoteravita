# Deploy — Hemoteravita

## Desenvolvimento local

```bash
cp .env.example .env
# preencher JWT_SECRET_KEY: python -c "import secrets; print(secrets.token_urlsafe(64))"
docker compose up -d db redis
pip install -e ".[dev]"
ALEMBIC_SCOPE=shared alembic upgrade head
uvicorn app.main:app --reload
```

## Produção — requisitos mínimos de infraestrutura

- **PostgreSQL 16+** com backups diários automáticos (retenção ≥ 30 dias)
  e encriptação em repouso (TDE do provedor, ou `pgcrypto` para colunas
  sensíveis se o provedor não oferecer TDE nativamente).
- **Redis 7+** com persistência (AOF) se usado também para filas Celery
  críticas, para não perder tarefas em caso de reinício.
- **TLS 1.2+** terminado no ingress/reverse proxy (nunca em plaintext,
  nem internamente, idealmente).
- **Isolamento de rede:** PostgreSQL e Redis não expostos publicamente.
- **Gestor de segredos** (ex. Vault, AWS Secrets Manager, variáveis de
  ambiente protegidas do orquestrador) — nunca `.env` em produção.

## Build reprodutível

```bash
docker buildx build --platform linux/amd64 -t hemoteravita:$(git rev-parse --short HEAD) .
```

A imagem é construída a partir de `python:3.12-slim-bookworm` com
dependências fixadas em `pyproject.toml` — ver `.github/workflows/release.yml`
para o processo de assinatura (cosign, keyless via OIDC do GitHub Actions)
e geração de SBOM.

## Migrações em produção

```bash
# Schema global
ALEMBIC_SCOPE=shared alembic upgrade head

# Por cada tenant (clínica parceira) já existente
ALEMBIC_SCOPE=tenant ALEMBIC_TENANT_SCHEMA=tenant_<slug> alembic upgrade head
```

Nunca correr `alembic downgrade` em produção sem um backup verificado
imediatamente anterior.

## Observabilidade

- Logs estruturados (JSON) em `stdout` — compatíveis com qualquer
  agregador de logs (ex. Loki, CloudWatch, Datadog).
- `SENTRY_DSN` (opcional) para alertas de erro em tempo real.
- `/healthz` para health checks do orquestrador (Kubernetes liveness/
  readiness probe, ou equivalente).

## Rollback

1. Reverter a imagem Docker para a tag anterior.
2. Se a release incluiu migração de BD com `downgrade()` seguro, reverter
   a migração; caso contrário, restaurar a partir do backup mais recente
   anterior ao deploy (preferível — `downgrade()` destrutivo é um risco
   maior do que indisponibilidade temporária).
