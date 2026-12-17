#!/usr/bin/env bash
set -euo pipefail
: "${PGHOST:?Informe o host do PostgreSQL de laboratorio}"
: "${PGDATABASE:?Informe o banco de laboratorio}"
: "${PGUSER:?Informe o usuario autorizado}"
case "$PGDATABASE" in airflow_lab*) ;; *) echo "Use um banco descartavel airflow_lab..."; exit 1;; esac
# Configure PGPASSFILE protegido; nao grave senha neste script.
pg_dump --format=custom --no-owner --file=airflow-lab.dump
pg_restore --list airflow-lab.dump > airflow-lab-inventario.txt
echo "Backup criado; restauracao e validacao ainda precisam ser executadas."
