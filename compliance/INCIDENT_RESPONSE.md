# Runbook de Resposta a Incidentes (NIS2 art. 23)

## Classificação de severidade

| Nível | Critério | Exemplo |
|---|---|---|
| **SEV-1** | Dados pessoais expostos, ou serviço totalmente indisponível | Fuga de passwords; BD acedida por terceiro não autorizado |
| **SEV-2** | Funcionalidade crítica degradada, sem exposição de dados confirmada | API de login instável; falha de autenticação em massa |
| **SEV-3** | Impacto limitado, sem risco imediato | Bug funcional sem implicação de segurança |

## Linha temporal obrigatória (SEV-1 / SEV-2)

| Prazo | Ação |
|---|---|
| **T+0** | Deteção/confirmação do incidente; abrir registo interno com timestamp |
| **T+24h** | Notificação inicial (early warning) à autoridade competente, se aplicável (NIS2 art. 23) |
| **T+72h** | Notificação de incidente com avaliação inicial (gravidade, impacto, indicadores de compromisso) |
| **T+1 mês** | Relatório final com causa raiz, impacto confirmado e medidas corretivas |

## Passos operacionais

1. **Conter** — revogar tokens/sessões afetadas (Redis: apagar `jti` da
   allowlist de refresh tokens); rodar `JWT_SECRET_KEY` se o segredo foi
   comprometido (`scripts/rotate_secrets.sh`); isolar o componente afetado.
2. **Preservar evidência** — exportar logs estruturados e a tabela
   `auditoria_eventos` do período relevante antes de qualquer limpeza.
3. **Avaliar impacto** — que dados, quantos utilizadores, desde quando.
4. **Notificar** — conforme a tabela acima e, se dados pessoais estiverem
   envolvidos, também os titulares e a autoridade de proteção de dados
   (RGPD art. 33/34 — ver `compliance/GDPR_DPIA.md`).
5. **Corrigir** — PR com teste de regressão obrigatório (nunca merge de
   correção de segurança sem teste).
6. **Pós-mortem** — documento interno sem culpabilização individual,
   focado em causa raiz e prevenção estrutural.

## Contactos de escalonamento

Preencher antes de produção: responsável técnico, responsável legal/DPO,
contacto da autoridade de proteção de dados competente, contacto do
provedor de alojamento/cloud.
