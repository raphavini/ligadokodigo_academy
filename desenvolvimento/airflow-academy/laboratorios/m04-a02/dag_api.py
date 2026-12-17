from datetime import timedelta
import pendulum
from airflow.sdk import dag, task
from airflow.exceptions import AirflowException, AirflowFailException
from m04_cliente import coletar

@dag(dag_id="m04_api_paginada", schedule=None,
     start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False)
def api_paginada():
    @task(retries=2, retry_delay=timedelta(seconds=30), retry_exponential_backoff=True)
    def conferir():
        from airflow.providers.http.hooks.http import HttpHook
        hook = HttpHook(method="GET", http_conn_id="vendas_api")
        def buscar(pagina):
            r = hook.run("/orders", data={"page": pagina},
                         extra_options={"timeout": 20, "check_response": False})
            if r.status_code == 429 or r.status_code >= 500:
                raise AirflowException(f"Falha transitoria HTTP {r.status_code}")
            if not 200 <= r.status_code < 300:
                raise AirflowFailException(f"Falha permanente HTTP {r.status_code}")
            return r.json()
        try:
            return {"registros": len(coletar(buscar))}
        except ValueError as error:
            raise AirflowFailException("Contrato da API invalido") from error
    conferir()

api_paginada()
