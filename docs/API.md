# API — Hemoteravita

A especificação completa (OpenAPI 3.1) é gerada automaticamente pelo
FastAPI e está disponível em `/docs` (Swagger UI) e `/openapi.json` quando
a aplicação está a correr.

## Autenticação

Todos os endpoints protegidos esperam `Authorization: Bearer <access_token>`.

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/auth/login` | POST | — | Login único para os 4 perfis; MFA condicional por role |
| `/api/v1/auth/refresh` | POST | — | Renova o access token a partir de um refresh token válido |
| `/api/v1/auth/me` | GET | Bearer | Perfil do utilizador autenticado + `redirect_url` do dashboard |

## Doadores

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/doadores` | POST | Bearer (doador/admin/funcionario) | Regista um novo animal doador |
| `/api/v1/doadores/{id}/elegibilidade` | GET | Bearer | Score de elegibilidade (RF4) |
| `/api/v1/doadores/{id}/agendar-colheita` | POST | Bearer | Agenda colheita se elegível (409 se não) |

## Compradores

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/compradores/me/encomendas` | GET | Bearer | Histórico de encomendas do comprador autenticado |
| `/api/v1/compradores/me/encomendas/{id}/entrega-urgente` | POST | Bearer | Pede entrega urgente |

## Clínicas

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/clinicas/me/precos-especiais` | GET | Bearer (clinica) | Preços B2B (estrutura a implementar) |
| `/api/v1/clinicas/resultados-laboratoriais/{pedido_id}` | POST | Bearer (admin/funcionario) | Upload de resultado PDF |

## Produtos (público)

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/produtos` | GET | — | Catálogo filtrável (espécie, tipo sanguíneo, preço, disponibilidade) |

## Admin

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/admin/auditoria` | GET | Bearer (admin) | Lista eventos de auditoria recentes |

## Notificações

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/api/v1/notificacoes/lembrete-vacina` | POST | Bearer (admin/funcionario) | Dispara tarefa Celery de lembrete |

## Infra

| Endpoint | Método | Auth | Descrição |
|---|---|---|---|
| `/healthz` | GET | — | Health check (usado pelo `HEALTHCHECK` do Dockerfile) |

## Convenções

- Todos os IDs são UUID v4.
- Datas em ISO 8601.
- Erros seguem o formato padrão do FastAPI (`{"detail": ...}`), nunca
  incluem stack traces ou caminhos de ficheiro.
