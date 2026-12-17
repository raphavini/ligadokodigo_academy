import pendulum
from airflow.sdk import dag, task

@dag(dag_id="m04_integracao_hook", schedule=None,
     start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False)
def integracao():
    @task
    def consultar():
        from airflow.providers.http.hooks.http import HttpHook
        response = HttpHook(method="GET", http_conn_id="vendas_api").run(
            endpoint="/orders", data={"page": 1}, extra_options={"timeout": 20})
        return {"total": response.json()["total"]}
    consultar()

integracao()
