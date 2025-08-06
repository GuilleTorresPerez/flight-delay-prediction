from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, count, lit
from pyspark.sql.functions import min as spark_min, max as spark_max

# Parámetro de muestra
# SAMPLE_SIZE = 5000

spark = SparkSession.builder.appName("CheckPrepSmall").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# Lee el Parquet de la muestra
df = spark.read.parquet("data/vuelos_preparados_small.parquet")

# Shape aproximado
total = df.count()
print(f"Total filas: {total}")
print(f"Total columnas: {len(df.columns)}")

# Primeras filas
print("=== Head ===")
df.show(5, truncate=False)

# Schema
print("=== Schema ===")
df.printSchema()

# Nulos por columna
print("=== Nulos por columna ===")
nulls = df.select([
    count(when(col(c).isNull(), c)).alias(c)
    for c in df.columns
])
nulls.show(truncate=False)

# Descriptivas numéricas
print("=== Descriptivas numéricas ===")
df.describe().show(truncate=False)

# Distribución Delayed15
print("=== Distribución Delayed15 ===")
(df.groupBy("Delayed15")
   .count()
   .withColumn("proportion", col("count")/lit(total))
   .show(truncate=False)
)

# Rango ScheduledHour
print("=== Rango ScheduledHour ===")
rng = df.select(
    spark_min("ScheduledHour").alias("minSH"),
    spark_max("ScheduledHour").alias("maxSH")
).first()
print(f"Min: {rng.minSH}, Max: {rng.maxSH}")

# Distintos UniqueCarrier y Route
print("=== Distintos UniqueCarrier y Route ===")
print("Aerolíneas únicas:", df.select("UniqueCarrier").distinct().count())
print("Rutas únicas:",     df.select("Route").distinct().count())

spark.stop()