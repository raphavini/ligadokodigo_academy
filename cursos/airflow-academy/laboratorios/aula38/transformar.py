import argparse
from pyspark.sql import SparkSession, functions as F, Window

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    spark = SparkSession.builder.appName("academy-silver").getOrCreate()
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    df = spark.read.schema("order_id string, amount double, updated_at timestamp, status string").json(args.input)
    bad = df.filter(F.col("order_id").isNull() | F.col("amount").isNull() |
                    F.isnan("amount") | (F.col("amount") < 0) | F.col("updated_at").isNull())
    if bad.limit(1).count():
        raise ValueError("Contrato invalido")
    payload = F.to_json(F.struct(*[F.col(c) for c in df.columns]))
    conflitos = df.groupBy("order_id", "updated_at").agg(F.countDistinct(payload).alias("versoes"))
    if conflitos.filter("versoes > 1").limit(1).count():
        raise ValueError("Atualizacoes conflitantes no mesmo instante")
    window = Window.partitionBy("order_id").orderBy(F.col("updated_at").desc())
    silver = df.withColumn("rn", F.row_number().over(window)).filter("rn = 1").drop("rn")
    silver.write.mode("overwrite").parquet(args.output)
    spark.stop()

if __name__ == "__main__":
    main()
