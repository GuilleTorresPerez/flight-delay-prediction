import sys
from pyspark.ml.feature import FeatureHasher

print("Python executable:", sys.executable)
print("Python version:", sys.version)


from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.tuning import ParamGridBuilder, CrossValidator

# 1. Inicializar Spark
spark = SparkSession.builder \
    .appName("LogisticRegression_FlightDelay") \
    .getOrCreate()

# 1. Define la ruta real donde está tu fichero
data_path = "/home/guillermo/Documentos/Universidad/ERASMUS/Big-Data-Technologies/prediccion-retrasos-vuelos/data/vuelos_preparados.parquet"

# 2. Cárgalo y muestrea el 10 %
df = spark.read.parquet(data_path).sample(fraction=0.01, seed=42)


# 3. Split train/test
df_train, df_test = df.randomSplit([0.8, 0.2], seed=42)



from pyspark.sql.functions import col, when
# 1. Cuenta frecuencia de rutas
top_routes = (df_train
  .groupBy("Route")
  .count()
  .orderBy(col("count").desc())
  .limit(1000)
  .select("Route")
  .rdd.flatMap(lambda r: r).collect())

# 2. Crea columna RouteMod
df_train = df_train.withColumn(
    "RouteMod",
    when(col("Route").isin(top_routes), col("Route")).otherwise("Other")
)
# Repite en df_test
df_test = df_test.withColumn(
    "RouteMod",
    when(col("Route").isin(top_routes), col("Route")).otherwise("Other")
)















# Crea un vector hasheado de dimensión fija para todas las categorías
hasher = FeatureHasher(
    inputCols=["UniqueCarrier", "RouteMod"],   # también puedes añadir los numéricos aquí
    outputCol="hashedFeatures",
    numFeatures=1024                            # o 2048, elige un tamaño razonable
)

# Si quieres juntar numéricos aparte:
assembler = VectorAssembler(
    inputCols=["Month","DayOfWeek","ScheduledHour","Distance","hashedFeatures"],
    outputCol="features"
)

# 6. Definir regresión logística
lr = LogisticRegression(
    featuresCol="features",
    labelCol="Delayed15",
    maxIter=20,
    regParam=0.1,
    elasticNetParam=0.0
)

# 7. Pipeline completo
pipeline = Pipeline(stages=[
    hasher,
    assembler,
    lr
])

# 8. Entrenamiento
model = pipeline.fit(df_train)

# 9. Predicción
predictions = model.transform(df_test)

# 10. Evaluación AUC-ROC
evaluator = BinaryClassificationEvaluator(
    labelCol="Delayed15",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)
auc = evaluator.evaluate(predictions)
print(f"AUC-ROC: {auc:.4f}")

# 11. (Opcional) Cross-Validation para tuning
paramGrid = (ParamGridBuilder()
    .addGrid(lr.regParam, [0.01, 0.1, 1.0])
    .addGrid(lr.elasticNetParam, [0.0, 0.5, 1.0])
    .build())

cv = CrossValidator(
    estimator=pipeline,
    evaluator=evaluator,
    estimatorParamMaps=paramGrid,
    numFolds=3
)
cvModel = cv.fit(df_train)
best_auc = evaluator.evaluate(cvModel.transform(df_test))
print(f"Best AUC tras CV: {best_auc:.4f}")

# Finalizar Spark
spark.stop()
