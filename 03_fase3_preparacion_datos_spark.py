# 03_fase3_preparacion_datos_spark_small.py
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, lit, udf, concat_ws, expr, percentile_approx, abs
)
from pyspark.sql.types import DoubleType, IntegerType

# Parámetro de muestra
# SAMPLE_SIZE = 10000

# 1) Inicializa Spark
spark = SparkSession.builder \
    .appName("Prep vuelos (small)") \
    .getOrCreate()

# 2) Lee el CSV y toma solo SAMPLE_SIZE filas
df = (spark.read
   .option("header", True)              #Indica que el archivo CSV tiene una fila de encabezado (header).
   .option("inferSchema", False)        #Desactiva la inferencia automática de tipos de datos para las columnas.
   .csv("data/airline.csv.shuffle")     #Carga un archivo CSV que se encuentra en la ruta local data/airline.csv.shuffle.
)

# 2bis) Forzamos tipos numéricos
numeric_cols = ["Year","Month","DayofMonth","DayOfWeek",
                "Distance","AirTime","TaxiIn","TaxiOut",
                "DepDelay","ArrDelay","Cancelled"]
for c in numeric_cols:
    df = df.withColumn(c, col(c).cast(DoubleType()))            # Convierte las columnas especificadas a tipo DoubleType.
# algunas columnas (como DepDelay o Distance) pueden contener valores fraccionarios o null, y DoubleType maneja mejor esos casos.

for c in ["Year","Month","DayofMonth","DayOfWeek","Cancelled"]:
    df = df.withColumn(c, col(c).cast(IntegerType()))
# Convierte las columnas especificadas a tipo IntegerType, que es adecuado para valores enteros.

# 3) UDF HHMM → minutos
# Formato HHMM No es lineal ni proporcional
@udf(IntegerType())
def hhmm_to_minutes(x):
    if x is None: return None
    iv = int(x)
    return (iv // 100) * 60 + (iv % 100)

# Convierte un valor en formato HHMM a minutos totales.
for c in ["DepTime","CRSDepTime","ArrTime","CRSArrTime"]:
    df = df.withColumn(f"{c}Mins", hhmm_to_minutes(col(c)))

# 4) Retrasos parciales a 0
# Estas columnas indican los motivos específicos del retraso:
delay_cols = ["CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]

# Esta máscara lógica identifica los vuelos que:
# No llegaron con retraso (ArrDelay ≤ 0), o
# Fueron cancelados (Cancelled == 1).
mask_no_delay = (col("ArrDelay") <= 0) | (col("Cancelled") == 1)
for dc in delay_cols:
    df = df.withColumn(dc, when(mask_no_delay, 0).otherwise(col(dc)))

# 5) CancellationCode → 'N' si null
# por qué -> Para limpiar inconsistencias:
# Hay registros donde, por error, se indica que hubo WeatherDelay = 45 pero ArrDelay = -5
df = df.withColumn("CancellationCode",
                   when(col("CancellationCode").isNull(), lit("N"))
                   .otherwise(col("CancellationCode")))

# 6) Ruta y medianas globales
# Crea una nueva columna llamada Route uniendo las columnas Origin y Dest con un guion medio -.
df = df.withColumn("Route", concat_ws("-", col("Origin"), col("Dest")))

# Estás guardando la mediana de cada columna numérica en un diccionario llamado medianas. Luego, puedes usar ese valor para rellenar valores nulos (null) en el DataFrame.
medianas = {}
for c in ["Distance","AirTime","TaxiIn","TaxiOut"]:
    medianas[c] = df.approxQuantile(c, [0.5], 0.01)[0]

# 7) Mediana por ruta + fallback global
# Para las columnas que pueden tener valores nulos (AirTime, TaxiIn, TaxiOut), queremos rellenar así:
#     Si hay datos por ruta (Route), usamos la mediana de esa ruta.
#     Si no hay datos por ruta, usamos la mediana global (guardada antes en el diccionario medianas).
for c in ["AirTime","TaxiIn","TaxiOut"]:
    # calcular mediana por ruta
    med_ruta = df.groupBy("Route") \
                 .agg(percentile_approx(c, 0.5).alias(f"{c}_med_ruta"))
    # unir mediana por ruta al DataFrame original
 
    # (guardada en medianas[c]).
    df = (df.join(med_ruta, on="Route", how="left")
            .withColumn(c,
                #rellenar valores nulos con la mediana de esa ruta
                when(col(c).isNull(), col(f"{c}_med_ruta")).otherwise(col(c))
            )
            .drop(f"{c}_med_ruta")
            # Si la mediana por ruta es nula, usamos la mediana global
            .fillna({c: medianas[c]})
         )
df = df.fillna({ "Distance": medianas["Distance"] })

# 8) Filtrado outliers |z|<3
# Eliminar los vuelos cuyo retraso (ArrDelay) sea extremadamente raro, es decir, que esté a más de 3 desviaciones estándar de la media.

# Calcula la media (m) y la desviación estándar (s) de la columna ArrDelay.
stats = df.select(
    expr("avg(ArrDelay)").alias("m"),
    expr("stddev(ArrDelay)").alias("s")
).first()
m, s = stats["m"], stats["s"]
# "Quiero conservar solo las filas cuyo ArrDelay esté a menos de 3 desviaciones estándar de la media."
df = df.filter(
    abs(col("ArrDelay") - lit(m)) / lit(s) < 3
)

# 9) Features finales
df = (df
      # Hora de salida programada (CRSDepTime) → hora (0–23) 
      .withColumn("ScheduledHour", (col("CRSDepTimeMins")/60).cast("int"))
      
      # Crea una columna Delayed15 que indica si el vuelo llegó con un retraso mayor a 15 minutos.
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
   .parquet("data/vuelos_preparados.parquet")
)

spark.stop()
print("✅ Dataset completo procesado. Salida: data/vuelos_preparados.parquet")