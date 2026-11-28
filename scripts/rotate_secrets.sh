#!/usr/bin/env bash
# Procedimento de rotação do JWT_SECRET_KEY.
#
# IMPORTANTE: rodar este segredo invalida TODOS os tokens (access e
# refresh) emitidos com o segredo anterior — todos os utilizadores são
# forçados a autenticar-se de novo. Usar em caso de suspeita de
# comprometimento (ver compliance/INCIDENT_RESPONSE.md).
set -euo pipefail

echo "Novo JWT_SECRET_KEY gerado (copia para o gestor de segredos de produção):"
python3 -c "import secrets; print(secrets.token_urlsafe(64))"

echo ""
echo "Próximos passos manuais:"
echo "  1. Atualizar o segredo no gestor de segredos de produção."
echo "  2. Reiniciar todas as instâncias da API e dos workers Celery."
echo "  3. Confirmar em compliance/INCIDENT_RESPONSE.md se esta rotação"
echo "     está associada a um incidente — se sim, registar a linha"
echo "     temporal conforme o runbook."
