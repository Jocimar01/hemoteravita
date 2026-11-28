# NIS2 — Diretiva (UE) 2022/2555

Mapeamento dos artigos relevantes para uma entidade do setor (a
Hemoteravita, enquanto prestadora de serviços relacionados com saúde
animal e dados de clientes, deve confirmar com um jurista se cai no
âmbito de "entidade essencial/importante" nos termos da transposição
nacional — este documento assume boa prática independentemente desse
enquadramento formal).

## Artigo 21 — Medidas de gestão de risco de cibersegurança

| Exigência do art. 21(2) | Controlo concreto neste projeto |
|---|---|
| (a) Políticas de análise de risco e segurança dos sistemas | `compliance/ISO27001.md` + revisão trimestral |
| (b) Tratamento de incidentes | `compliance/INCIDENT_RESPONSE.md` |
| (c) Continuidade de negócio, gestão de backups e recuperação de desastre | `docs/DEPLOY.md` § Backups (PostgreSQL WAL + backups diários, retenção 30 dias) |
| (d) Segurança da cadeia de aprovisionamento | SBOM gerado em cada release; Dependabot; `pip-audit` em CI |
| (e) Segurança na aquisição, desenvolvimento e manutenção de sistemas | Branch protection + CODEOWNERS + CI obrigatório (ver `compliance/ISO27001.md` A.8.25) |
| (f) Políticas de avaliação da eficácia das medidas | Cobertura de testes mínima 85% (`pyproject.toml`); revisão de `bandit`/`pip-audit` a cada PR |
| (g) Práticas de higiene cibersegurança básica e formação | `CONTRIBUTING.md` § Segurança para novos colaboradores |
| (h) Criptografia e cifragem | TLS 1.2+ em trânsito; Argon2id para passwords; `JWT_SECRET_KEY` nunca em repositório |
| (i) Segurança de recursos humanos, controlo de acesso e gestão de ativos | RBAC por `role` (JWT claim); `.github/CODEOWNERS`; MFA obrigatório para admin/funcionário/clínica |
| (j) Autenticação multifator ou contínua, comunicações seguras | MFA (TOTP) obrigatório; ver `app/core/security.py` `MFA_MANDATORY_ROLES` |

## Artigo 23 — Obrigações de notificação de incidentes

Prazos adotados (alinhados com a diretiva):

| Marco | Prazo |
|---|---|
| Alerta inicial (early warning) | 24 horas após ter conhecimento |
| Notificação de incidente (com avaliação inicial) | 72 horas |
| Relatório final | 1 mês após a notificação de incidente |

Ver o runbook operacional em `compliance/INCIDENT_RESPONSE.md`.

## Âmbito de aplicação assumido

Dados tratados por este sistema que justificam o nível de cuidado desta
secção: dados pessoais de doadores/compradores/clínicas (RGPD), dados de
saúde animal (não são "dados de saúde" na aceção do RGPD, que se aplica a
pessoas singulares, mas tratamos com o mesmo rigor por serem dados
sensíveis do ponto de vista comercial e de bem-estar animal).
