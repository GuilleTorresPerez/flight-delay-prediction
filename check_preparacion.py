import pandas as pd

# Carga
df = pd.read_parquet("data/vuelos_preparados.parquet")

# 1) Primeras filas
print("=== Head ===")
print(df.head(), end="\n\n")

# 2) Información general (shape, dtypes)
print("=== Info ===")
print(df.info(), end="\n\n")

# 3) Valores nulos por columna
print("=== Valores nulos ===")
print(df.isnull().sum(), end="\n\n")

# 4) Filas duplicadas
print("=== Duplicados ===")
print(f"Duplicados: {df.duplicated().sum()}", end="\n\n")

# 5) Estadísticas descriptivas
print("=== Descriptivas numéricas ===")
print(df.describe(), end="\n\n")

# 6) Distribución de la variable objetivo
print("=== Distribución Delayed15 ===")
print(df.Delayed15.value_counts(normalize=True), end="\n\n")

# 7) Rango de ScheduledHour
print("=== ScheduledHour rangos ===")
print(f"Min: {df.ScheduledHour.min()}, Max: {df.ScheduledHour.max()}", end="\n\n")

# 8) Número de rutas y aerolíneas
print("=== Número de aerolíneas y rutas únicas ===")
print(f"Aerolíneas únicas: {df.UniqueCarrier.nunique()}")
print(f"Rutas únicas: {df.Route.nunique()}", end="\n\n")

# # 9) Correlaciones con ArrDelay
# print("=== Correlación con ArrDelay ===")
# print(df.corr()["ArrDelay"].sort_values(ascending=False), end="\n\n")

# 10) Histograma rápido (si lo ejecutas en Jupyter)
# df.ArrDelay.hist(bins=30)
