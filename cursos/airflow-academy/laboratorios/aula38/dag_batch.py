import hashlib
import pendulum
from airflow.sdk import dag, task, Param, get_current_context
from airflow.providers.google.cloud.operators.dataproc import DataprocCreateBatchOperator

@dag(dag_id="aula38_batch", schedule=None, catchup=False, max_active_runs=1,
     start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
     params={name: Param(value, type="string") for name, value in {
         "project": "seu-projeto-gcp", "region": "us-central1",
         "service_account": "job@seu-projeto-gcp.iam.gserviceaccount.com",
         "subnet": "projects/PROJETO/regions/us-central1/subnetworks/SUBREDE",
         "script": "gs://SEU-BUCKET/jobs/transformar.py",
         "input": "gs://SEU-BUCKET/bronze/lote/*.ndjson",
         "output": "gs://SEU-BUCKET/silver/lote-exclusivo",
     }.items()})
def batch():
    @task
    def identificador():
        return "academy-" + hashlib.sha256(get_current_context()["run_id"].encode()).hexdigest()[:20]
    DataprocCreateBatchOperator(
        task_id="spark", project_id="{{ params.project }}", region="{{ params.region }}",
        batch_id=identificador(), deferrable=True,
        batch={"pyspark_batch": {"main_python_file_uri": "{{ params.script }}",
                                  "args": ["--input", "{{ params.input }}", "--output", "{{ params.output }}"]},
               "environment_config": {"execution_config": {
                   "service_account": "{{ params.service_account }}",
                   "subnetwork_uri": "{{ params.subnet }}"}}},
    )

batch()
