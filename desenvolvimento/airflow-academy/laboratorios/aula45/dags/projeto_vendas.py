from datetime import timedelta
from pathlib import Path
import hashlib
import json
import pendulum
from airflow.sdk import Asset, DAG, Param, task, get_current_context
from airflow.exceptions import AirflowException, AirflowFailException, AirflowSkipException
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator
from airflow.providers.google.cloud.operators.bigquery import BigQueryInsertJobOperator
from academy_sales import instant, normalize_records, window_bounds

GOLD = Asset("x-academy://vendas/gold-validada")
MAX_BYTES = 5 * 1024 * 1024

with DAG(
    "academy_projeto_vendas", schedule=None, catchup=False, max_active_runs=1,
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    template_searchpath=[str(Path(__file__).parent / "sql")],
    default_args={"retries": 2, "retry_delay": timedelta(seconds=30),
                  "retry_exponential_backoff": True,
                  "execution_timeout": timedelta(minutes=10)},
    params={
        "project": Param("seu-projeto-gcp", type="string", pattern="^[a-z][a-z0-9-]{4,28}[a-z0-9]$"),
        "dataset": Param("academy_lab", type="string", pattern="^[A-Za-z_][A-Za-z0-9_]*$"),
        "bucket": Param("SEU-BUCKET-LAB", type="string"),
        "location": Param("US", type="string"),
        "inicio": Param("2026-01-01T00:00:00Z", type="string", format="date-time"),
        "fim": Param("2026-01-02T00:00:00Z", type="string", format="date-time"),
    }, tags=["academy", "projeto"],
) as dag:
    @task(multiple_outputs=True)
    def extrair():
        from airflow.providers.http.hooks.http import HttpHook
        from airflow.providers.google.cloud.hooks.gcs import GCSHook
        c = get_current_context()
        p = c["params"]
        try:
            start, end = window_bounds(p["inicio"], p["fim"])
        except ValueError as error:
            raise AirflowFailException(str(error)) from error
        hook = HttpHook(method="GET", http_conn_id="vendas_api")
        page, seen, records = 1, set(), []
        while page is not None:
            if type(page) is not int or page < 1 or page in seen or len(seen) >= 100:
                raise AirflowFailException("Paginacao invalida ou excessiva")
            seen.add(page)
            with hook.run("/orders", data={"page": page, "start": start.isoformat(), "end": end.isoformat()},
                          extra_options={"timeout": 20, "stream": True, "check_response": False}) as response:
                if response.status_code == 429 or response.status_code >= 500:
                    raise AirflowException(f"HTTP transitorio {response.status_code}")
                if not 200 <= response.status_code < 300:
                    raise AirflowFailException(f"HTTP permanente {response.status_code}")
                raw = bytearray()
                for chunk in response.iter_content(chunk_size=65536):
                    raw.extend(chunk)
                    if len(raw) > MAX_BYTES:
                        raise AirflowFailException("Pagina excede o limite didatico")
            try:
                payload = json.loads(raw)
            except ValueError as error:
                raise AirflowFailException("JSON invalido na origem") from error
            if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
                raise AirflowFailException("Contrato de pagina invalido")
            records.extend(payload["items"])
            if len(records) > 10000:
                raise AirflowFailException("Lote excede 10000 registros")
            page = payload.get("next_page")
        if not records:
            raise AirflowSkipException("Sem dados: nenhum produto foi publicado")
        data = "".join(json.dumps(row, sort_keys=True) + "\n" for row in records)
        if len(data.encode()) > MAX_BYTES:
            raise AirflowFailException("Lote excede o limite didatico em bytes")
        batch = hashlib.sha256(c["run_id"].encode()).hexdigest()[:20]
        name = f"bronze/vendas/dt={start.date()}/lote={batch}/orders.ndjson"
        GCSHook().upload(bucket_name=p["bucket"], object_name=name,
                         data=data, mime_type="application/x-ndjson")
        return {"bucket": p["bucket"], "object": name, "lote": batch,
                "registros": len(records), "inicio": start.isoformat(), "fim": end.isoformat(),
                "checksum": hashlib.sha256(data.encode()).hexdigest(),
                "staging": f"{p['project']}.{p['dataset']}.sales_staging_{batch}"}

    @task(multiple_outputs=True)
    def preparar_silver(manifest):
        from airflow.providers.google.cloud.hooks.gcs import GCSHook
        hook = GCSHook()
        data = hook.download(bucket_name=manifest["bucket"], object_name=manifest["object"])
        if len(data) > MAX_BYTES or hashlib.sha256(data).hexdigest() != manifest["checksum"]:
            raise AirflowFailException("Artefato Bronze diverge do manifesto")
        try:
            records = normalize_records([json.loads(line) for line in data.splitlines() if line])
            start, end = window_bounds(manifest["inicio"], manifest["fim"])
            if any(not start <= instant(row["updated_at"]) < end for row in records):
                raise ValueError("Origem devolveu registro fora da janela")
        except ValueError as error:
            raise AirflowFailException(str(error)) from error
        name = f"silver/vendas/lote={manifest['lote']}/orders.ndjson"
        payload = "".join(json.dumps(row, sort_keys=True) + "\n" for row in records)
        hook.upload(bucket_name=manifest["bucket"], object_name=name,
                    data=payload, mime_type="application/x-ndjson")
        return {**manifest, "object": name, "registros": len(records)}

    bronze = extrair()
    silver = preparar_silver(bronze)
    carregar = GCSToBigQueryOperator(
        task_id="carregar_staging", bucket=silver["bucket"], source_objects=[silver["object"]],
        destination_project_dataset_table=silver["staging"],
        schema_fields=[{"name": name, "type": kind, "mode": "REQUIRED"} for name, kind in
                       [("order_id", "STRING"), ("amount", "STRING"),
                        ("updated_at", "TIMESTAMP"), ("status", "STRING")]],
        source_format="NEWLINE_DELIMITED_JSON", write_disposition="WRITE_TRUNCATE",
        location="{{ params.location }}",
    )
    publicar = BigQueryInsertJobOperator(
        task_id="publicar_gold", location="{{ params.location }}",
        configuration={"query": {"query": "{% include 'publicar.sql' %}",
                                  "useLegacySql": False, "maximumBytesBilled": "1000000000"}},
    )
    validar = BigQueryInsertJobOperator(
        task_id="validar_gold", location="{{ params.location }}", outlets=[GOLD],
        configuration={"query": {"query": "{% include 'validar.sql' %}",
                                  "useLegacySql": False, "maximumBytesBilled": "1000000000"}},
    )
    carregar >> publicar >> validar
