
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when

spark = (
    SparkSession.builder
    .appName("Spark-Distributed-Execution")
    .getOrCreate()
)

print("\n========== CLUSTER INFORMATION ==========")

sc = spark.sparkContext

print("Spark version:", spark.version)
print("Master:", sc.master)
print("Application ID:", sc.applicationId)

# Generate 10 million records across 12 partitions
df = spark.range(
    start=0,
    end=10_000_000,
    step=1,
    numPartitions=12
)

print("\n========== DATASET INFORMATION ==========")

print("Number of partitions:", df.rdd.getNumPartitions())
print("Number of records:", df.count())

# Create a business classification
df = df.withColumn(
    "category",
    when((col("id") % 3) == 0, "A")
    .when((col("id") % 3) == 1, "B")
    .otherwise("C")
)

print("\n========== BUSINESS AGGREGATION ==========")

result = (
    df.groupBy("category")
    .count()
    .orderBy("category")
)

result.show()

print("\n========== EXECUTION COMPLETED ==========")

spark.stop()

import time

print("Keeping Spark UI alive for 120 seconds...")
time.sleep(120)

spark.stop()