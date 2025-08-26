import os
from pyspark.sql import SparkSession, functions as F

PG_URL  = os.environ.get("PG_JDBC_URL", "jdbc:postgresql://postgres:5432/edp")
PG_USER = os.environ.get("PG_USER", "postgres")
PG_PASS = os.environ.get("PG_PASS", "postgres")
CURATED = os.environ.get("CURATED_DIR", "./airflow_dags/curated")

def main():
    spark = (
        SparkSession.builder
        .appName("EDP Spark ETL")
        # keep this as a belt-and-suspenders in addition to --packages
        .config("spark.jars.packages", "org.postgresql:postgresql:42.7.3")
        .getOrCreate()
    )

    print(f"[ETL] CURATED_DIR={CURATED}")
    df = spark.read.option("header", True).csv(CURATED)

    cnt = df.count()
    print(f"[ETL] Input row count: {cnt}")
    if cnt == 0:
        print("[ETL] No rows found. Run dag_ingest_api and dag_transform_load.")
        spark.stop(); return

    by_cat = df.groupBy("category").agg(
        F.count("*").alias("cnt"),
        F.avg(F.col("price").cast("double")).alias("avg_price"),
        F.avg(F.col("rating").cast("double")).alias("avg_rating"),
    )
    print("[ETL] Preview of aggregates:")
    by_cat.show(20, truncate=False)

    print(f"[ETL] Writing to {PG_URL} -> agg_products_by_category")
    (by_cat.withColumn("ingest_ts", F.current_timestamp())
           .write.format("jdbc")
           .option("url", PG_URL)
           .option("dbtable", "agg_products_by_category")
           .option("user", PG_USER)
           .option("password", PG_PASS)
           .option("driver", "org.postgresql.Driver")      # <-- important
           .mode("append")
           .save())
    print("[ETL] Write complete. Verifying...")

    verify = (spark.read.format("jdbc")
              .option("url", PG_URL)
              .option("dbtable", "(SELECT COUNT(*) AS c FROM agg_products_by_category) t")
              .option("user", PG_USER)
              .option("password", PG_PASS)
              .option("driver", "org.postgresql.Driver")  # <-- important
              .load())
    verify.show()

    spark.stop()
    print("[ETL] Done.")

if __name__ == "__main__":
    main()
