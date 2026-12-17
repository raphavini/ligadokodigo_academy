import pendulum
from airflow.sdk import Asset, dag, task
from airflow.providers.standard.operators.empty import EmptyOperator

produto = Asset("x-academy://vendas/lote-conferido")

@dag(schedule=None, start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
     catchup=False, max_active_runs=1)
def aula19_integrador():
    @task
    def descobrir():
        return [{"uri": f"gs://exemplo/parte-{i}.json", "registros": i}
                for i in range(1, 4)]

    @task.branch
    def decidir(itens):
        return "validar" if itens else "sem_trabalho"

    @task(max_active_tis_per_dag=2)
    def validar(item):
        if not item["uri"] or item["registros"] < 0:
            raise ValueError("Manifesto invalido")
        return item["registros"]

    @task(outlets=[produto])
    def publicar(contagens):
        total = sum(contagens)
        print({"total_validado": total, "modo": "simulado"})

    itens = descobrir()
    escolha = decidir(itens)
    resultados = validar.expand(item=itens)
    sem_trabalho = EmptyOperator(task_id="sem_trabalho")
    escolha >> [resultados, sem_trabalho]
    publicar(resultados)

aula19_integrador()
