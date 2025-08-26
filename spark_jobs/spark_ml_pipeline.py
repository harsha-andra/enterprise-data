from pyspark.sql import SparkSession, functions as F
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import LogisticRegression
from pyspark.ml import Pipeline

def main():
    spark = SparkSession.builder.appName("EDP Spark ML").getOrCreate()

    # synthetic user-engagement dataset
    data = (
        spark.range(0, 100000)
        .withColumn("views", (F.rand()*10).cast("int"))
        .withColumn("carts", (F.rand()*5).cast("int"))
        .withColumn("purchases", (F.rand()*3).cast("int"))
        .withColumn("amount", (F.rand()*500))
        .withColumn("churned", (F.rand() > 0.7).cast("int"))
    )

    feats = ["views", "carts", "purchases", "amount"]
    assembler = VectorAssembler(inputCols=feats, outputCol="features")
    lr = LogisticRegression(featuresCol="features", labelCol="churned", maxIter=10)
    model = Pipeline(stages=[assembler, lr]).fit(data)

    print("✅ Spark ML pipeline trained.")
    spark.stop()

if __name__ == "__main__":
    main()
