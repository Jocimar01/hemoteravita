# RGPD — Registo de Atividades de Tratamento e Avaliação de Impacto (DPIA)

## Registo de atividades de tratamento (art. 30 RGPD)

| Atividade | Dados tratados | Finalidade | Base legal | Retenção |
|---|---|---|---|---|
| Registo de doador | Nome do titular, email, telefone, dados do animal (nome, espécie, peso, histórico de colheitas) | Gestão do programa de doação | Consentimento (art. 6.1.a) | Enquanto a conta estiver ativa + 5 anos após última colheita (obrigação legal/clínica) |
| Compra de bolsa | Nome, email, morada de entrega, histórico de encomendas | Execução de contrato | Execução de contrato (art. 6.1.b) | 10 anos (obrigações fiscais/contabilísticas) |
| Conta de clínica parceira | Nome da clínica, NIF, contacto, histórico de pedidos, resultados laboratoriais | Relação comercial B2B | Execução de contrato | Duração do contrato + 10 anos |
| Logs de auditoria | IP, user-agent, ID de utilizador, timestamp, ação | Segurança, obrigação legal (Diretiva Cibercrime) | Obrigação legal (art. 6.1.c) + interesse legítimo (art. 6.1.f) | 12 meses |
| Notificações | Email, preferências de notificação | Comunicação de serviço | Execução de contrato / consentimento (push opcional) | Enquanto a conta estiver ativa |

## Princípio de minimização

- **Não recolhemos** dados de saúde do titular humano (apenas dados do
  animal, que não são dados pessoais na aceção do RGPD, mas são tratados
  com o mesmo rigor de acesso restrito).
- Campos opcionais (ex. raça do animal) são claramente marcados como não
  obrigatórios nos schemas Pydantic (`app/schemas/doador.py`).
- Dados de pagamento (quando implementados) nunca são armazenados
  diretamente — delegados a um PSP (Prestador de Serviços de Pagamento)
  certificado PCI-DSS (fora do âmbito deste scaffold).

## Direito ao esquecimento (art. 17)

Endpoint `DELETE /me` (a implementar seguindo o padrão já presente em
`app/models/user.py` — campo `deleted_at`):

1. Marca `deleted_at` no registo do utilizador (soft delete).
2. Anonimiza `full_name` e `email` (substituídos por um identificador
   opaco), mantendo o `id` para preservar a integridade referencial de
   registos clínicos agregados que têm de ser mantidos por obrigação
   legal (histórico de colheitas/testagem, para rastreabilidade de
   bolsas já entregues — `app/models/bolsa.py`).
3. Os registos clínicos agregados (ex. "esta bolsa passou em testagem")
   são mantidos sem associação direta a dados identificativos, cumprindo
   simultaneamente a obrigação de rastreabilidade sanitária e o direito ao
   esquecimento.

## Encriptação

- **Em trânsito:** TLS 1.2+ obrigatório (terminação no ingress/reverse
  proxy — fora deste repositório, documentado em `docs/DEPLOY.md`).
- **Em repouso:** encriptação ao nível do volume/disco do PostgreSQL
  (TDE do provedor cloud, ou `pgcrypto` para colunas específicas se o
  provedor não oferecer TDE) — ver `docs/DEPLOY.md`.

## Pseudonimização em relatórios e logs

Os relatórios de impacto para doadores (RF4) e os logs estruturados
(`app/core/logging.py`) nunca incluem o nome do animal nem dados de
contacto — apenas o `doador_id` (UUID), que só é resolvido para dados
identificativos dentro do dashboard autenticado do próprio doador.

## Avaliação de impacto (resumo)

- **Risco alto identificado:** combinação de dados de doador + histórico
  clínico do animal + morada de entrega permite inferir rotina e
  localização do titular.
- **Mitigação:** RBAC estrito (um comprador nunca vê dados de outro);
  logs de auditoria para todo o acesso a dados de doador por
  admin/funcionário; morada de entrega acedida apenas pela logística, não
  por toda a equipa de atendimento.
- **Conclusão:** DPIA completa (formal, com envolvimento do DPO) deve ser
  feita antes do lançamento em produção — este documento é o ponto de
  partida técnico, não substitui esse processo formal.
