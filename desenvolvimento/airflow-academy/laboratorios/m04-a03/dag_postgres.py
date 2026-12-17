import pendulum
from airflow.sdk import DAG, Param
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator

def primeira_contagem(cursor):
    return int(cursor.fetchone()[0])

with DAG("m04_postgres_janela", schedule=None,
         start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False,
         params={"inicio": Param("2026-01-01T00:00:00Z", type="string"),
                 "fim": Param("2026-01-02T00:00:00Z", type="string")}) as dag:
    contar = SQLExecuteQueryOperator(
        task_id="contar", conn_id="origem_vendas",
        sql="""SELECT count(*) FROM orders
               WHERE updated_at >= %(inicio)s::timestamptz
                 AND updated_at < %(fim)s::timestamptz""",
        parameters={"inicio": "{{ params.inicio }}", "fim": "{{ params.fim }}"},
        handler=primeira_contagem,
    )
