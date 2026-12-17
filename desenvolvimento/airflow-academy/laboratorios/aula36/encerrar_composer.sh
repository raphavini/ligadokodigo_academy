#!/usr/bin/env bash
set -euo pipefail
: "${ACADEMY_PROJECT:?Informe o projeto autorizado}"
: "${ACADEMY_REGION:?Informe a regiao}"
: "${ACADEMY_ENV:?Informe o ambiente do laboratorio}"
case "$ACADEMY_ENV" in academy-lab-*) ;; *) echo "Nome fora do escopo de laboratorio"; exit 1;; esac
echo "Registre o prefixo retornado antes de continuar:"
gcloud composer environments describe "$ACADEMY_ENV"  --project="$ACADEMY_PROJECT" --location="$ACADEMY_REGION"  --format='value(config.dagGcsPrefix)'
gcloud composer environments delete "$ACADEMY_ENV"  --project="$ACADEMY_PROJECT" --location="$ACADEMY_REGION"
echo "Confira bucket, logs, snapshots e alertas remanescentes no inventario."
