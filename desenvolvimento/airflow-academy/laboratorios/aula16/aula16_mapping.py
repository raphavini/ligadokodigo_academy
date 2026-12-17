import pendulum
from airflow.sdk import dag, task

@dag(schedule=None, start_date=pendulum.datetime(2026, 1, 1, tz="UTC"), catchup=False)
def aula16_mapping():
    @task
    def descobrir():
        return [{"uri": f"gs://exemplo/arquivo-{i}.json", "bytes": i * 100}
                for i in range(1, 4)]

    @task(max_active_tis_per_dag=2)
    def verificar(item):
        if item["bytes"] <= 0:
            raise ValueError("Objeto vazio")
        return {"arquivos": 1, "bytes": item["bytes"]}

    @task
    def resumir(resultados):
        quantidade = total = 0
        for item in resultados:
            quantidade += item["arquivos"]
            total += item["bytes"]
        print({"arquivos": quantidade, "bytes": total})

    resumir(verificar.expand(item=descobrir()))

aula16_mapping()
