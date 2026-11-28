# Diretiva Cibercrime (UE) / Lei n.º 109/2009 (Portugal)

## Registo de acesso

Toda a ação autenticada (login, alteração de dados de doador, criação de
encomenda, alteração de preço, upload de resultado laboratorial) gera uma
linha imutável na tabela `shared.auditoria_eventos`
(`app/models/auditoria.py`), com:

- `actor_user_id` — quem fez a ação (ou `null` para tentativas falhadas
  sem utilizador identificável)
- `ip_address`, `user_agent`
- `action`, `resource`, `outcome`
- `created_at`

**Retenção: 12 meses**, após os quais os registos são purgados por um job
agendado separado (nunca pela aplicação em runtime — ver
`compliance/NIS2.md` art. 21(c)).

## Distinção entre acesso legítimo e acesso ilegítimo

Este sistema distingue formalmente:

1. **Acesso autorizado por credenciais próprias** — um utilizador
   autenticado a aceder aos seus próprios dados, ou a dados que o seu
   `role` autoriza explicitamente (ver `app/api/deps.py:require_roles`).
2. **Teste de segurança autorizado** — testes de penetração ou auditorias
   de segurança só são legítimos quando existe autorização prévia por
   escrito (âmbito, datas, contactos de emergência, limites do teste).
   Os `Termos de Uso` da plataforma (a publicar) proíbem explicitamente
   qualquer teste de segurança sem essa autorização.
3. **Acesso não autorizado** — qualquer tentativa de aceder a dados ou
   funcionalidades fora do que o `role` do utilizador permite, incluindo
   tentativas de escalonamento de privilégio (ex. forjar a claim `role`
   de um JWT — mitigado estruturalmente, ver `app/core/security.py` e
   `SECURITY.md` § CVE-2026-85394), constitui acesso ilegítimo nos termos
   da Lei n.º 109/2009, art. 6.º (Acesso ilegítimo).

## Termos de uso (referência)

O documento `TERMS.md` (a publicar nas páginas públicas — RF1) deve
incluir uma cláusula explícita:

> "É proibido o acesso não autorizado a áreas restritas do sistema, a
> tentativa de contornar mecanismos de autenticação ou autorização, e
> qualquer teste de segurança sem autorização prévia por escrito da
> Hemoteravita. Testes de segurança autorizados seguem o processo descrito
> em SECURITY.md."

## Cooperação com autoridades

Em caso de incidente com indícios de crime informático, a Hemoteravita
coopera com as autoridades competentes (ex. Polícia Judiciária — Unidade
Nacional de Combate ao Cibercrime) preservando a cadeia de custódia dos
logs de auditoria (exportação assinada digitalmente, nunca editados após
exportação).
