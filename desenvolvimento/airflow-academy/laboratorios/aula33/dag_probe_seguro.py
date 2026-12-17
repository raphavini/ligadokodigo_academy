import hashlib
import pendulum
from airflow.sdk import DAG, Param, task, get_current_context

with DAG("aula33_probe_seguro", schedule=None,
         start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False,
         params={"permitido": Param("SEU-BUCKET-LAB", type="string"),
                 "proibido": Param("BUCKET-CONHECIDO-SEM-ACESSO", type="string")}) as dag:
    @task
    def escrever():
        from airflow.providers.google.cloud.hooks.gcs import GCSHook
        c = get_current_context()
        lote = hashlib.sha256(c["run_id"].encode()).hexdigest()[:12]
        bucket = c["params"]["permitido"]
        name = f"academy-probe/{lote}.json"
        GCSHook().upload(bucket_name=bucket, object_name=name,
                         data='{"resultado":"probe"}', mime_type="application/json")
        return {"uri": f"gs://{bucket}/{name}"}

    @task
    def verificar_negacao():
        from google.api_core.exceptions import Forbidden
        from airflow.providers.google.cloud.hooks.gcs import GCSHook
        bucket = get_current_context()["params"]["proibido"]
        try:
            list(GCSHook().get_conn().list_blobs(bucket, max_results=1))
        except Forbidden:
            return {"acesso": "negado"}
        raise RuntimeError("Acesso indevido: revisar IAM antes de continuar")

    escrever() >> verificar_negacao()
