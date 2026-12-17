import pendulum
from airflow.sdk import DAG, Param, task, get_current_context

with DAG("aula34_adc", schedule=None, catchup=False,
         start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
         params={"project": Param("seu-projeto-gcp", type="string"),
                 "bucket": Param("SEU-BUCKET-LAB", type="string"),
                 "location": Param("US", type="string")}) as dag:
    @task
    def verificar():
        from airflow.providers.google.cloud.hooks.gcs import GCSHook
        from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook
        from google.cloud import bigquery
        p = get_current_context()["params"]
        objetos = list(GCSHook().get_conn().list_blobs(p["bucket"], max_results=1))
        client = BigQueryHook().get_client(project_id=p["project"], location=p["location"])
        job = client.query("SELECT 1 AS ok", job_config=bigquery.QueryJobConfig(
            maximum_bytes_billed=10_000_000))
        assert next(iter(job.result())).ok == 1
        return {"objetos_amostrados": len(objetos), "job_id": job.job_id}
    verificar()
