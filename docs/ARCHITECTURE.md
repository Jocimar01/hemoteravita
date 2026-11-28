# Arquitetura — Hemoteravita

## Visão geral

```
                      ┌─────────────────────┐
   Browser / Mobile → │   FastAPI (app/)    │ → PostgreSQL 16 (schema shared + schema por tenant)
   (API-first)        │  - auth (JWT+MFA)   │
                      │  - RBAC por role    │ → Redis (sessão, rate limit, filas)
                      └──────────┬──────────┘
                                 │
                                 ▼
                      ┌─────────────────────┐
                      │ Celery workers      │ → SMTP / Firebase (notificações)
                      │ (app/tasks/)        │
                      └─────────────────────┘
```

## Decisões de arquitetura (requisito / risco / custo)

### 1. FastAPI + Pydantic v2 em vez de Django/DRF
- **Requisito:** API-first, OpenAPI 3.1 nativo para a futura app mobile.
- **Risco mitigado:** acoplamento entre a camada de apresentação web e a
  API (Django tende a confundir as duas sem disciplina extra).
- **Custo:** menos "baterias incluídas" que Django (admin, auth) — tido
  como aceitável porque o RBAC e o auth são requisitos específicos de
  negócio que seriam reescritos de qualquer forma.

### 2. PyJWT em vez de python-jose
- Ver `SECURITY.md` § CVE-2026-85394 e `app/core/security.py`.

### 3. Argon2id em vez de bcrypt
- **Requisito:** hashing de passwords resistente a ataques com hardware
  dedicado (GPU/ASIC).
- **Risco mitigado:** bcrypt tem um limite de 72 bytes de entrada (trunca
  silenciosamente passwords mais longas em algumas implementações) e um
  custo que escala apenas em tempo, não em memória.
- **Custo:** `argon2-cffi` depende de uma extensão C; mitigado por imagens
  base com toolchain de build no Dockerfile multi-stage (se necessário).

### 4. Schema-per-tenant (PostgreSQL) em vez de database-per-tenant
- **Requisito:** isolar dados de stock/preços por clínica parceira.
- **Risco mitigado:** fuga de dados entre clínicas via JOIN acidental —
  o `search_path` torna isto explícito e auditável.
- **Custo:** uma migração Alembic por tenant (`ALEMBIC_SCOPE=tenant`) em
  vez de uma só — ver `alembic/env.py`.
- **Risco residual aceite por agora:** isolamento lógico, não físico —
  um bug de aplicação que ignore o `search_path` ainda pode, em teoria,
  aceder a dados de outro schema com a mesma ligação de BD. Para clínicas
  com exigências contratuais de isolamento físico, a migração para
  database-per-tenant é possível sem reescrever o modelo de dados.

### 5. Celery + Redis para notificações (em vez de enviar email de forma síncrona no request)
- **Requisito:** RF3 (notificações) não deve bloquear o request HTTP nem
  falhar silenciosamente se o SMTP estiver em baixo.
- **Risco mitigado:** timeout do request do utilizador por lentidão do
  provedor de email; perda de notificação sem retry.
- **Custo:** mais um componente de infraestrutura (worker + broker).

### 6. Endpoint único `/auth/login` com claim `role` no JWT
- **Requisito explícito do prompt:** "cada perfil autentica-se no mesmo
  endpoint... o frontend nunca decide o dashboard".
- **Risco mitigado:** lógica de autorização duplicada/divergente entre
  quatro fluxos de login distintos; frontend capaz de "mentir" sobre que
  dashboard mostrar.
- **Custo:** o endpoint de login tem de tratar MFA condicional por role
  (ver `app/api/v1/auth.py`), um pouco mais de complexidade condicional
  num único lugar — considerado preferível a duplicar em 4 endpoints.

## Sessão e tokens

- Access token: 15–30 min (configurável, `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`).
- Refresh token: 7 dias, rotativo. **TODO antes de produção:** persistir
  o `jti` do refresh token em Redis como allowlist, para suportar
  revogação (logout, comprometimento de conta) — a estrutura já está
  preparada em `app/core/security.py` (`create_refresh_token` devolve o
  `jti`), falta o passo de persistência em `app/api/v1/auth.py`.

## Multi-tenancy — procedimento para novo tenant

Ver `alembic/env.py` (docstring) para o procedimento passo-a-passo.

## Roadmap explícito (fora do âmbito deste scaffold)

- Checkout/pagamento (integração com PSP certificado PCI-DSS).
- Validação TOTP real (`app/services/mfa.py` — estrutura preparada,
  implementação pendente).
- Push notifications (Firebase/APNs) para a fase mobile.
- Sincronização delta / modo offline-first (endpoints idempotentes já
  seguem o padrão em `app/tasks/notificacoes.py`, falta o protocolo de
  sincronização do lado do cliente mobile).
- Painel de campanhas de notificação completo (segmentação, agendamento,
  taxa de abertura).

## Portal de Resultados Laboratoriais

Upload de PDF assinado restrito a `admin`/`funcionario` (quem recebe o
resultado do laboratório), consulta restrita à clínica que fez o pedido
(verificação de `pedido.clinica_user_id == current.user_id`, a implementar
em conjunto com o modelo de `PedidoLaboratorial`, ainda não criado neste
scaffold inicial).
