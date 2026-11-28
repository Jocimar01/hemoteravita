## O que muda e porquê

<!-- Requisito satisfeito, risco mitigado, custo imposto (ver README § Regra de identidade). -->

## Tipo de mudança

- [ ] Funcionalidade nova
- [ ] Correção de bug
- [ ] Segurança
- [ ] Documentação / conformidade
- [ ] Refactor sem mudança de comportamento

## Checklist de segurança

- [ ] Nenhum segredo foi commitado (`.env`, chaves, tokens)
- [ ] Toda a entrada nova é validada via Pydantic
- [ ] Queries novas usam o ORM (sem `text()` com interpolação de strings)
- [ ] Se tocou em `app/core/security.py`: os testes em `tests/security/` continuam a passar
- [ ] Logs novos não registam password, token ou outro segredo

## Como testar

<!-- Passos para reproduzir / validar localmente. -->

## Conformidade

- [ ] Não introduz novo tratamento de dados pessoais sem atualizar `compliance/GDPR_DPIA.md`
- [ ] Não adiciona nova ação sensível sem registo em auditoria
