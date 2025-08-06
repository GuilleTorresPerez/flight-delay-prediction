import pandas as pd
import numpy as np
import chardet

# 1. Detectar codificación (solo necesitamos muestrear una vez)
with open("data/airline.csv.shuffle", "rb") as f:
    sample = f.read(50000)
enc = chardet.detect(sample)["encoding"]
print("Usando codificación detectada:", enc)

# 2. Carga de solo N filas para test
N = 5000
df = pd.read_csv(
    "data/airline.csv.shuffle",
    encoding=enc,
    nrows=N,              # <-- aquí limitamos a 5000 filas
    low_memory=False
)

# 3. Detección y eliminación de duplicados
df = df.drop_duplicates()

# 4. Conversión de tiempos a minutos desde medianoche
def hhmm_to_minutes(x):
    if pd.isna(x): return np.nan
    h = int(x) // 100
    m = int(x) % 100
    return h*60 + m

for col in ["DepTime","CRSDepTime","ArrTime","CRSArrTime"]:
    df[col + "Mins"] = df[col].apply(hhmm_to_minutes)

# 5. Imputación de faltantes en retrasos
delay_cols = ["CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]
mask = (df.ArrDelay <= 0) | (df.Cancelled == 1)
df.loc[mask, delay_cols] = 0

# 6. Rellenar CancellationCode
df["CancellationCode"] = df.CancellationCode.fillna("N")

# 7. Imputar AirTime, TaxiIn y TaxiOut por mediana de ruta
df["Route"] = df.Origin + "-" + df.Dest
for col in ["AirTime","TaxiIn","TaxiOut"]:
    df[col] = df[col].fillna(df.groupby("Route")[col].transform("median"))

for col in ["Distance","AirTime","TaxiIn","TaxiOut"]:
    median_global = df[col].median()
    df[col] = df[col].fillna(median_global)

# 8. Eliminar outliers en ArrDelay (z-score < 3)
z = np.abs((df.ArrDelay - df.ArrDelay.mean()) / df.ArrDelay.std())
df = df[z < 3]

# 9. Feature engineering básico
#   Usamos CRSDepTimeMins, que creamos arriba
df["ScheduledHour"] = (df["CRSDepTimeMins"] // 60).astype(int)
df["Delayed15"] = (df.ArrDelay > 15).astype(int)

# 10. Selección de columnas y guardado del subset limpio
keep = [
    "Year","Month","DayofMonth","DayOfWeek",
    "ScheduledHour","Distance","AirTime","TaxiIn","TaxiOut",
    "ArrDelay","DepDelay","Delayed15","UniqueCarrier","Route"
]
df_clean = df[keep].copy()
df_clean.to_parquet("data/vuelos_preparados_small.parquet", index=False)
df_clean.to_csv("data/vuelos_preparados_small.csv", index=False)

print(f"Proceso terminado sobre {len(df_clean)} filas. Archivo generado: vuelos_preparados_small.parquet")
