import hashlib
import json
import pendulum
from airflow.sdk import dag, task, Param, get_current_context

@dag(dag_id="m04_gcs_bronze", schedule=None,
     start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False,
     params={"bucket": Param("troque-pelo-seu-bucket", type="string")})
def gcs_bronze():
    @task
    def gravar():
        from airflow.providers.google.cloud.hooks.gcs import GCSHook
        context = get_current_context()
        bucket = context["params"]["bucket"]
        lote = hashlib.sha256(context["run_id"].encode()).hexdigest()[:16]
        name = f"bronze/vendas/lote={lote}/orders.ndjson"
        records = [{"order_id": "P001", "amount": 10},
                   {"order_id": "P002", "amount": 20}]
        payload = "".join(json.dumps(row) + "\n" for row in records)
        GCSHook(gcp_conn_id="google_cloud_default").upload(
            bucket_name=bucket, object_name=name, data=payload,
            mime_type="application/x-ndjson",
        )
        return {"uri": f"gs://{bucket}/{name}", "registros": len(records),
                "checksum": hashlib.sha256(payload.encode()).hexdigest()}
    gravar()

gcs_bronze()
