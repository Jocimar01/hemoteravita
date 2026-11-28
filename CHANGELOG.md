# Changelog

Este projeto segue [Semantic Versioning](https://semver.org/lang/pt-BR/) e o
formato de [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [0.1.0] — 2026-11-27

### Adicionado

- Scaffold inicial completo do repositório (estrutura, CI/CD, documentação
  de conformidade ISO 27001 / ISO 29147 / NIS2 / RGPD / Diretiva Cibercrime).
- Autenticação JWT (PyJWT, HS256 com algoritmo fixado explicitamente) com
  MFA obrigatório para admin/funcionário/clínica — mitigação deliberada da
  CVE-2026-85394.
- Modelo de dados inicial: utilizadores, doadores, colheitas, bolsas (com
  rastreabilidade por eventos), encomendas, auditoria.
- Serviço de elegibilidade do doador com regras documentadas e testadas.
- Migração Alembic inicial do schema `shared`, preparação multi-tenant
  (`ALEMBIC_SCOPE`).
- Workflows de CI (lint, mypy, pytest com cobertura ≥ 85%, bandit,
  pip-audit) e de segurança (secret scanning, SBOM, CodeQL, dependency
  review) e de release (build reprodutível + assinatura cosign).
- Docker Compose para ambiente de desenvolvimento (API, worker Celery,
  PostgreSQL, Redis).
