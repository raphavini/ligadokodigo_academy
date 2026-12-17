import pendulum
from airflow.sdk import Asset, dag, task

bronze = Asset("x-academy://vendas/bronze-validada")

@dag(schedule=None, start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False)
def aula18_produtor():
    @task(outlets=[bronze])
    def publicar_contrato_simulado():
        quantidade = 3
        if quantidade <= 0:
            raise ValueError("Publicacao sem registros")
        print("Contrato didatico validado; nenhum storage foi alterado")
    publicar_contrato_simulado()

@dag(schedule=[bronze], start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False)
def aula18_consumidor():
    @task
    def consumir():
        print("Evento recebido; uma carga real resolveria o manifesto no storage")
    consumir()

aula18_produtor()
aula18_consumidor()
