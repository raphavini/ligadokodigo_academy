from datetime import timedelta
import pendulum
from airflow.sdk import DAG
from airflow.providers.standard.sensors.time_delta import TimeDeltaSensor
from airflow.providers.standard.operators.empty import EmptyOperator

with DAG("aula17_sensor", schedule=None,
         start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False) as dag:
    aguardar = TimeDeltaSensor(
        task_id="aguardar", delta=timedelta(seconds=30),
        deferrable=True, execution_timeout=timedelta(minutes=3),
    )
    aguardar >> EmptyOperator(task_id="continuar")
