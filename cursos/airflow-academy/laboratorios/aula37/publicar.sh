#!/usr/bin/env bash
set -euo pipefail
: "${ACADEMY_PROJECT:?Informe o projeto}"
: "${ACADEMY_REGION:?Informe a regiao}"
: "${ACADEMY_ENV:?Informe o ambiente}"
gcloud composer environments storage dags import  --project="$ACADEMY_PROJECT" --location="$ACADEMY_REGION"  --environment="$ACADEMY_ENV" --source=dag_smoke.py
