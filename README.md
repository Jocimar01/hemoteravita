# Hemoteravita

**Plataforma do banco de sangue animal Hemoteravita** — gestão de doadores,
venda de bolsas de sangue (cão/gato), clínicas parceiras e logística de
entrega, desenhada API-first para migrar para iOS/Android.

[![CI](https://github.com/jocimar01/hemoteravita/actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)
[![Security](https://github.com/jocimar01/hemoteravita/actions/workflows/security.yml/badge.svg)](../../actions/workflows/security.yml)
[![License](https://img.shields.io/badge/license-Proprietary-lightgrey)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](pyproject.toml)

> Repositório **privado**. Este README assume quem o lê já tem acesso.

## Índice

- [Quickstart](#quickstart)
- [Funcionalidades](#funcionalidades)
- [Arquitetura e stack](#arquitetura-e-stack)
- [Segurança](#segurança)
- [Conformidade](#conformidade)
- [Documentação](#documentação)

## Quickstart

```bash
git clone https://github.com/jocimar01/hemoteravita.git
cd hemoteravita
cp .env.example .env            # editar JWT_SECRET_KEY, passwords, etc.
docker compose up -d db redis
pip install -e ".[dev]"
ALEMBIC_SCOPE=shared alembic upgrade head
uvicorn app.main:app --reload
```

A API fica disponível em `http://localhost:8000`, documentação interativa
em `http://localhost:8000/docs`.

Para correr a stack completa (API + worker Celery) via Docker:

```bash
docker compose up --build
```

## Funcionalidades

- **Páginas públicas:** home, serviços (testagem de tipagem, consultorias),
  catálogo de bolsas, área de doadores e clínicas parceiras, contactos,
  política de privacidade, termos, cookies.
- **4 dashboards por perfil** (doador, comprador, clínica parceira,
  admin/funcionário), um único endpoint de login (`/api/v1/auth/login`),
  o backend decide o dashboard — nunca o frontend.
- **Score de elegibilidade do doador** — idade, peso, intervalo entre
  colheitas e histórico de testagem (`app/services/elegibilidade.py`).
- **Rastreabilidade da bolsa** por UUID, histórico de eventos append-only
  (colheita → testagem → armazenamento → reserva → entrega).
- **Notificações assíncronas** (Celery) para vacinas/vermífugos, estado de
  encomenda, stock e resultados laboratoriais.
- **Portal de resultados laboratoriais** para clínicas parceiras.

## Arquitetura e stack

FastAPI · SQLAlchemy 2.x · Alembic (multi-tenant por schema) · PostgreSQL 16
· Redis 7 · Celery · Pydantic v2 · PyJWT · Argon2id · slowapi.

Ver [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) para cada decisão de
arquitetura com o requisito que satisfaz, o risco que mitiga e o custo que
impõe.

## Segurança

- Autenticação JWT (HS256) com **algoritmo sempre fixado explicitamente**
  na verificação — mitigação deliberada da CVE-2026-85394 (python-jose).
  Ver [`app/core/security.py`](app/core/security.py) e
  [`tests/security/test_jwt_algorithm_confusion.py`](tests/security/test_jwt_algorithm_confusion.py).
- MFA (TOTP) obrigatório para admin, funcionário e clínica parceira.
- Rate limiting + atraso aleatório em falhas de login.
- Hashing de passwords com Argon2id.
- Headers de segurança (CSP, X-Frame-Options, HSTS em produção), CORS
  restrito a domínios explícitos.
- Logs estruturados com redação automática de segredos; auditoria
  imutável para ações sensíveis.

Para reportar uma vulnerabilidade, ver [`SECURITY.md`](SECURITY.md).

## Conformidade

| Norma/Lei | Documento |
|---|---|
| ISO/IEC 27001 (controlos de software) | [`compliance/ISO27001.md`](compliance/ISO27001.md) |
| ISO/IEC 29147 (divulgação de vulnerabilidades) | [`compliance/ISO29147.md`](compliance/ISO29147.md) + [`SECURITY.md`](SECURITY.md) |
| NIS2 | [`compliance/NIS2.md`](compliance/NIS2.md) + [`compliance/INCIDENT_RESPONSE.md`](compliance/INCIDENT_RESPONSE.md) |
| RGPD | [`compliance/GDPR_DPIA.md`](compliance/GDPR_DPIA.md) |
| Diretiva Cibercrime / Lei 109/2009 | [`compliance/CYBERCRIME.md`](compliance/CYBERCRIME.md) |

## Documentação

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — decisões de arquitetura
- [`docs/API.md`](docs/API.md) — referência de endpoints
- [`docs/DEPLOY.md`](docs/DEPLOY.md) — deploy, backups, rollback
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — como contribuir
- [`CHANGELOG.md`](CHANGELOG.md) — histórico de versões

## Estado do projeto

Este repositório é um **scaffold profissional completo**: estrutura,
segurança core (auth/JWT/MFA), modelo de dados, migrações, CI/CD e toda a
documentação de conformidade estão implementados e funcionais. Vários
endpoints de negócio (pagamento, campanhas de notificação completas,
sincronização offline mobile) estão marcados com `TODO` explícito no
código e em [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) § Roadmap —
honestidade sobre o que falta é parte do padrão de qualidade deste
projeto, não um defeito a esconder.

## Licença

Proprietária — ver [`LICENSE`](LICENSE). Substituir pelos termos reais da
Hemoteravita antes de qualquer distribuição.
