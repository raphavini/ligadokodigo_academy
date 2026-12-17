import pendulum
from airflow.sdk import DAG, Param
from airflow.providers.google.cloud.transfers.gcs_to_bigquery import GCSToBigQueryOperator
from airflow.providers.google.cloud.operators.bigquery import BigQueryInsertJobOperator

with DAG("m04_bigquery_merge", schedule=None,
         start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False,
         max_active_runs=1, params={
             "project": Param("seu-projeto-gcp", type="string", pattern="^[a-z][a-z0-9-]{4,28}[a-z0-9]$"),
             "dataset": Param("academy_lab", type="string", pattern="^[A-Za-z_][A-Za-z0-9_]*$"),
             "bucket": Param("troque-pelo-seu-bucket", type="string"),
             "object": Param("bronze/vendas/objeto.ndjson", type="string"),
             "location": Param("US", type="string"),
         }) as dag:
    carga = GCSToBigQueryOperator(
        task_id="carga", bucket="{{ params.bucket }}",
        source_objects=["{{ params.object }}"],
        destination_project_dataset_table="{{ params.project }}.{{ params.dataset }}.sales_staging",
        schema_fields=[{"name": "order_id", "type": "STRING", "mode": "NULLABLE"},
                       {"name": "amount", "type": "FLOAT", "mode": "NULLABLE"}],
        source_format="NEWLINE_DELIMITED_JSON", write_disposition="WRITE_TRUNCATE",
        location="{{ params.location }}", gcp_conn_id="google_cloud_default",
    )
    publicar = BigQueryInsertJobOperator(
        task_id="publicar", location="{{ params.location }}",
        configuration={"query": {"useLegacySql": False, "query": """
ASSERT (SELECT COUNTIF(order_id IS NULL OR amount IS NULL OR amount < 0)
 FROM `{{ params.project }}.{{ params.dataset }}.sales_staging`) = 0
 AS 'Contrato invalido';
ASSERT (SELECT COUNT(*) = COUNT(DISTINCT order_id)
 FROM `{{ params.project }}.{{ params.dataset }}.sales_staging`)
 AS 'Chaves duplicadas';
CREATE TABLE IF NOT EXISTS `{{ params.project }}.{{ params.dataset }}.sales`
(order_id STRING, amount FLOAT64);
MERGE `{{ params.project }}.{{ params.dataset }}.sales` T
USING `{{ params.project }}.{{ params.dataset }}.sales_staging` S
ON T.order_id = S.order_id
WHEN MATCHED THEN UPDATE SET amount = S.amount
WHEN NOT MATCHED THEN INSERT (order_id, amount) VALUES (S.order_id, S.amount);
"""}},
    )
    carga >> publicar
