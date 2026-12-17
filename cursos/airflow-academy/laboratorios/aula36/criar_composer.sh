#!/usr/bin/env bash
set -euo pipefail
: "${ACADEMY_PROJECT:?Informe o projeto autorizado}"
: "${ACADEMY_REGION:?Informe a regiao}"
: "${ACADEMY_ENV:?Informe um nome academy-lab-...}"
: "${ACADEMY_IMAGE:?Selecione uma imagem suportada na regiao}"
: "${ACADEMY_RUNTIME_SA:?Informe a conta do ambiente}"
case "$ACADEMY_ENV" in academy-lab-*) ;; *) echo "Nome fora do escopo de laboratorio"; exit 1;; esac
gcloud composer environments create "$ACADEMY_ENV"   --project="$ACADEMY_PROJECT" --location="$ACADEMY_REGION"   --image-version="$ACADEMY_IMAGE" --service-account="$ACADEMY_RUNTIME_SA"   --environment-size=small
