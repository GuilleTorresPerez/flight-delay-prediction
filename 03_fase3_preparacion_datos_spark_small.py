# 03_fase3_preparacion_datos_spark_small.py
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, lit, udf, concat_ws, expr, percentile_approx, abs
)
from pyspark.sql.types import DoubleType, IntegerType

# Parámetro de muestra
SAMPLE_SIZE = 10000

# 1) Inicializa Spark
spark = SparkSession.builder \
    .appName("Prep vuelos (small)") \
    .getOrCreate()

# 2) Lee el CSV y toma solo SAMPLE_SIZE filas
raw_df = (spark.read
   .option("header", True)
   .option("inferSchema", False)
   .csv("data/airline.csv.shuffle")
)
df = raw_df.limit(SAMPLE_SIZE)

# 2bis) Forzamos tipos numéricos
numeric_cols = ["Year","Month","DayofMonth","DayOfWeek",
                "Distance","AirTime","TaxiIn","TaxiOut",
                "DepDelay","ArrDelay","Cancelled"]
for c in numeric_cols:
    df = df.withColumn(c, col(c).cast(DoubleType()))
for c in ["Year","Month","DayofMonth","DayOfWeek","Cancelled"]:
    df = df.withColumn(c, col(c).cast(IntegerType()))

# 3) UDF HHMM → minutos
@udf(IntegerType())
def hhmm_to_minutes(x):
    if x is None: return None
    iv = int(x)
    return (iv // 100) * 60 + (iv % 100)

for c in ["DepTime","CRSDepTime","ArrTime","CRSArrTime"]:
    df = df.withColumn(f"{c}Mins", hhmm_to_minutes(col(c)))

# 4) Retrasos parciales a 0
delay_cols = ["CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]
mask_no_delay = (col("ArrDelay") <= 0) | (col("Cancelled") == 1)
for dc in delay_cols:
    df = df.withColumn(dc, when(mask_no_delay, 0).otherwise(col(dc)))

# 5) CancellationCode → 'N' si null
df = df.withColumn("CancellationCode",
                   when(col("CancellationCode").isNull(), lit("N"))
                   .otherwise(col("CancellationCode")))

# 6) Ruta y medianas globales
df = df.withColumn("Route", concat_ws("-", col("Origin"), col("Dest")))
medianas = {}
for c in ["Distance","AirTime","TaxiIn","TaxiOut"]:
    medianas[c] = df.approxQuantile(c, [0.5], 0.01)[0]

# 7) Mediana por ruta + fallback global
for c in ["AirTime","TaxiIn","TaxiOut"]:
    med_ruta = df.groupBy("Route") \
                 .agg(percentile_approx(c, 0.5).alias(f"{c}_med_ruta"))
    df = (df.join(med_ruta, on="Route", how="left")
            .withColumn(c,
                when(col(c).isNull(), col(f"{c}_med_ruta")).otherwise(col(c))
            )
            .drop(f"{c}_med_ruta")
            .fillna({c: medianas[c]})
         )
df = df.fillna({ "Distance": medianas["Distance"] })

# 8) Filtrado outliers |z|<3
stats = df.select(
    expr("avg(ArrDelay)").alias("m"),
    expr("stddev(ArrDelay)").alias("s")
).first()
m, s = stats["m"], stats["s"]
df = df.filter(
    abs(col("ArrDelay") - lit(m)) / lit(s) < 3
)

# 9) Features finales
df = (df
      .withColumn("ScheduledHour", (col("CRSDepTimeMins")/60).cast("int"))
      .withColumn("Delayed15", (col("ArrDelay")>15).cast("int"))
)

df_prepared = df.select(
    "Year","Month","DayofMonth","DayOfWeek",
    "ScheduledHour","Distance","AirTime","TaxiIn","TaxiOut",
    "ArrDelay","DepDelay","Delayed15","UniqueCarrier","Route"
)
(df_prepared
   .write
   .mode("overwrite")
   .parquet("data/vuelos_preparados_small.parquet")
)

spark.stop()
print(f"✅ Muestra ({SAMPLE_SIZE}) procesada. Salida: data/vuelos_preparados_small.parquet")