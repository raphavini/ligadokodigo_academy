import pendulum
from airflow.sdk import DAG, Param, TaskGroup, task, get_current_context
from airflow.providers.standard.operators.empty import EmptyOperator

with DAG(
    dag_id="aula15_branching", schedule=None,
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False,
    params={"quantidade": Param(10, type="integer", minimum=0)},
) as dag:
    @task.branch
    def decidir():
        quantidade = get_current_context()["params"]["quantidade"]
        return "carga.validar" if quantidade else "sem_dados"

    with TaskGroup("carga") as carga:
        validar = EmptyOperator(task_id="validar")
        publicar = EmptyOperator(task_id="publicar")
        validar >> publicar

    sem_dados = EmptyOperator(task_id="sem_dados")
    concluir = EmptyOperator(
        task_id="concluir", trigger_rule="none_failed_min_one_success"
    )
    decidir() >> [carga, sem_dados]
    [carga, sem_dados] >> concluir
