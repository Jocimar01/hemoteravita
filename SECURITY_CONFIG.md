# Checklist de Configuração Segura (ISO 27001 A.8.9)

Usar antes de cada deploy em produção.

## Segredos

- [ ] `JWT_SECRET_KEY` gerado com `secrets.token_urlsafe(64)`, nunca o valor de exemplo
- [ ] `.env` de produção fora do repositório, injetado via gestor de segredos (não variáveis de ambiente em plaintext no orquestrador, se evitável)
- [ ] Rotação de `JWT_SECRET_KEY` documentada e testada (`scripts/rotate_secrets.sh`)
- [ ] Nenhum segredo nos logs (`app/core/logging.py` já redige chaves conhecidas — confirmar novas chaves sensíveis são adicionadas a `_SENSITIVE_KEYS`)

## Rede e transporte

- [ ] TLS 1.2+ obrigatório no ingress/reverse proxy
- [ ] `ALLOWED_ORIGINS` restrito aos domínios reais de produção (nunca `*`)
- [ ] Base de dados e Redis não expostos publicamente (apenas rede interna)

## Autenticação

- [ ] MFA obrigatório confirmado para `admin`, `funcionario`, `clinica` (`MFA_MANDATORY_ROLES`)
- [ ] `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` ≤ 30
- [ ] Rate limiting de login ativo e testado (`RATE_LIMIT_LOGIN`)

## Base de dados

- [ ] Encriptação em repouso ativa (TDE do provedor ou `pgcrypto`)
- [ ] Utilizador de runtime da aplicação **sem** permissão de `DROP`/`ALTER` em produção
- [ ] Permissões `UPDATE`/`DELETE` revogadas na tabela `shared.auditoria_eventos` para o role de runtime

## Observabilidade

- [ ] `LOG_LEVEL=INFO` em produção (nunca `DEBUG`)
- [ ] `APP_DEBUG=false` em produção (stack traces nunca expostos ao cliente)
- [ ] `SENTRY_DSN` (ou equivalente) configurado para alertas de erro em produção

## CI/CD

- [ ] Branch protection ativa em `main` (ver `docs/ARCHITECTURE.md` § Branch Protection)
- [ ] Secret scanning e dependency review obrigatórios antes de merge
- [ ] Imagem de release assinada (cosign) antes de deploy
