# Contribuir para o Hemoteravita

## Fluxo

1. Cria uma branch a partir de `main`: `feat/<descrição>` ou `fix/<descrição>`.
2. Instala as dependências de desenvolvimento: `pip install -e ".[dev]"`.
3. Instala os hooks de pre-commit: `pre-commit install`.
4. Faz as alterações, com testes (cobertura mínima 85% — `pytest`).
5. Abre um Pull Request usando o template (`.github/PULL_REQUEST_TEMPLATE.md`).
6. Pelo menos um `CODEOWNER` tem de aprovar antes de merge (branch protection).

## Qualidade mínima para merge

- `ruff check .` e `ruff format --check .` sem erros
- `mypy app` sem erros
- `pytest` com cobertura ≥ 85%
- `bandit` e `pip-audit` sem findings novos de severidade alta/crítica

## Segurança — regras que nunca se quebram

- **Nunca** chamar `jwt.decode()` sem `algorithms=[...]` explícito vindo da
  configuração do servidor (ver `app/core/security.py` e
  `tests/security/test_jwt_algorithm_confusion.py` — este teste tem de
  continuar a passar sempre).
- **Nunca** commitar um `.env`, chave, token ou password real.
- **Nunca** usar `text()` do SQLAlchemy com interpolação de strings vinda
  de input do utilizador — usar sempre o ORM ou parâmetros vinculados.
- **Nunca** logar password, token ou outro segredo (o `_redact_processor`
  em `app/core/logging.py` cobre as chaves conhecidas; adiciona novas
  chaves sensíveis a `_SENSITIVE_KEYS` quando introduzires um novo campo).

## Estilo de código

- Python 3.12+, type hints em tudo (`mypy --strict`).
- `ruff` com as regras definidas em `pyproject.toml` (inclui um subconjunto
  de regras de segurança equivalentes ao bandit, `S`).
- Nomes de variáveis e comentários de domínio em português (como o resto
  do projeto); nomes de classes/tipos técnicos podem ficar em inglês onde
  for convenção da biblioteca (ex. `TokenResponse`).

## Mensagens de commit

Convenção livre, mas o PR deve explicar **requisito / risco / custo** de
qualquer decisão de arquitetura nova, seguindo a mesma regra de
identidade do projeto (ver `docs/ARCHITECTURE.md`).
