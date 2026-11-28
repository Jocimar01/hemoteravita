# Política de Segurança — Hemoteravita

Esta política segue a norma **ISO/IEC 29147:2018** (divulgação de vulnerabilidades).

## Versões suportadas

| Versão | Suportada |
|---|---|
| `main` (mais recente) | ✅ |
| Tags anteriores | ❌ — atualiza para a última release |

## Como reportar uma vulnerabilidade

**Não abras um issue público do GitHub para uma vulnerabilidade de segurança.**

1. Envia um email para **security@hemoteravita.pt** (chave PGP abaixo).
2. Inclui: descrição, passos para reproduzir, impacto estimado, versão/commit afetado.
3. Vais receber uma confirmação em até **72 horas**.

### Chave PGP (fingerprint de exemplo — substituir pela chave real antes de produção)

```
Fingerprint: 0000 1111 2222 3333 4444 5555 6666 7777 8888 9999
```

## Prazos de resposta

| Severidade (CVSS 3.1) | Confirmação | Correção |
|---|---|---|
| Crítica (9.0–10.0) | 24 h | 90 dias (ou antes) |
| Alta (7.0–8.9) | 72 h | 90 dias |
| Média (4.0–6.9) | 5 dias úteis | próxima release planeada |
| Baixa (0.1–3.9) | 10 dias úteis | backlog |

## Divulgação responsável

- Não divulgamos publicamente uma vulnerabilidade antes de existir uma correção
  disponível (ou 90 dias após o relatório, o que ocorrer primeiro, salvo acordo
  mútuo para prazo diferente).
- Publicamos um advisory (`.github/SECURITY_ADVISORY_TEMPLATE.md`) para cada
  vulnerabilidade corrigida com severidade Média ou superior.
- Agradecemos publicamente quem reporta (com o seu consentimento).

## Âmbito

Em âmbito: este repositório (API, workers Celery, migrações, infraestrutura
como código). Fora de âmbito: engenharia social contra colaboradores, ataques
de negação de serviço volumétricos contra infraestrutura de terceiros (ex.
provedor de cloud), testes contra dados reais de produção sem autorização
prévia por escrito (ver `compliance/CYBERCRIME.md`).

## Requisitos de segurança da aplicação (ISO 27001 A.8.26 / OWASP ASVS)

Ver `docs/ARCHITECTURE.md` § Segurança e `compliance/ISO27001.md` para o
mapeamento completo de controlos. Pontos-chave:

- Autenticação JWT com algoritmo **fixado explicitamente** em toda a
  verificação (`algorithms=["HS256"]`) — ver `app/core/security.py` e a nota
  sobre a CVE-2026-85394 (python-jose) abaixo.
- Hashing de passwords com Argon2id.
- MFA (TOTP) obrigatório para admin, funcionário e clínica parceira.
- Rate limiting e atraso aleatório em falhas de login.
- Logs de auditoria imutáveis para ações sensíveis.

## Nota sobre CVE-2026-85394 (python-jose, algorithm confusion)

Este projeto **não usa `python-jose`**; usa `PyJWT`, precisamente para evitar
esta classe de vulnerabilidade, e fixa explicitamente a lista de algoritmos
aceites em toda a verificação de token. Ver `app/core/security.py` e o teste
de regressão `tests/security/test_jwt_algorithm_confusion.py`.
