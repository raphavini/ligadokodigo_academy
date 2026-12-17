from datetime import timedelta
import time
import pendulum
from airflow.sdk import DAG, DeadlineAlert, DeadlineReference, SyncCallback, task
from academy_deadline import registrar_atraso

with DAG("aula43_deadline", schedule=None, catchup=False,
         start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
         deadline=DeadlineAlert(
             reference=DeadlineReference.DAGRUN_QUEUED_AT,
             interval=timedelta(seconds=30),
             callback=SyncCallback(registrar_atraso),
         )) as dag:
    @task(execution_timeout=timedelta(minutes=3))
    def atraso_controlado():
        time.sleep(90)  # Apenas para provocar atraso no laboratorio.
    atraso_controlado()
