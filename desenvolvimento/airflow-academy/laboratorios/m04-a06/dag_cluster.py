import hashlib
import pendulum
from airflow.sdk import dag, task, Param, get_current_context
from airflow.providers.google.cloud.operators.dataproc import (
    DataprocCreateClusterOperator, DataprocSubmitJobOperator, DataprocDeleteClusterOperator,
)

@dag(dag_id="m04_cluster_temporario", schedule=None, catchup=False,
     start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), max_active_runs=1,
     params={"project": Param("seu-projeto-gcp", type="string"),
             "region": Param("us-central1", type="string"),
             "subnet": Param("projects/PROJETO/regions/us-central1/subnetworks/SUBREDE", type="string"),
             "service_account": Param("job@seu-projeto-gcp.iam.gserviceaccount.com", type="string"),
             "script": Param("gs://SEU-BUCKET/jobs/job.py", type="string")})
def cluster_temporario():
    @task
    def nome():
        return "academy-" + hashlib.sha256(get_current_context()["run_id"].encode()).hexdigest()[:16]
    cluster = nome()
    criar = DataprocCreateClusterOperator(
        task_id="criar", project_id="{{ params.project }}", region="{{ params.region }}",
        cluster_name=cluster, cluster_config={
            "gce_cluster_config": {"subnetwork_uri": "{{ params.subnet }}",
                                   "internal_ip_only": True,
                                   "service_account": "{{ params.service_account }}"},
            "master_config": {"num_instances": 1, "machine_type_uri": "e2-standard-4"},
            "worker_config": {"num_instances": 2, "machine_type_uri": "e2-standard-4"},
            "lifecycle_config": {"auto_delete_ttl": {"seconds": 3600}},
        }, labels={"curso": "academy"},
    )
    job = DataprocSubmitJobOperator(
        task_id="processar", project_id="{{ params.project }}", region="{{ params.region }}",
        job={"placement": {"cluster_name": cluster},
             "pyspark_job": {"main_python_file_uri": "{{ params.script }}"}},
    )
    remover = DataprocDeleteClusterOperator(
        task_id="remover", project_id="{{ params.project }}", region="{{ params.region }}",
        cluster_name=cluster,
    )
    criar >> job >> remover.as_teardown(setups=criar, on_failure_fail_dagrun=True)

cluster_temporario()
