import pendulum
from airflow.sdk import dag, task

RELEASE = "substitua-pelo-commit-validado"

@dag(dag_id="aula37_smoke", schedule=None, catchup=False,
     start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), tags=["academy", RELEASE])
def smoke():
    @task
    def conferir():
        print({"release": RELEASE, "resultado": "smoke_sem_acesso_a_dados"})
    conferir()

smoke()
