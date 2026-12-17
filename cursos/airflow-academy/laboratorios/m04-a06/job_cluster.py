from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("academy-cluster-smoke").getOrCreate()
total = spark.range(10).agg(F.sum("id").alias("total")).first().total
if total != 45:
    raise ValueError("Resultado inesperado")
print({"total": total, "modo": "laboratorio_sem_dados_reais"})
spark.stop()
