import pandas as pd
import numpy as np
import chardet

# Parámetros
INPUT_CSV   = "data/airline.csv.shuffle"
OUTPUT_CSV  = "data/vuelos_preparados.csv"
CHUNKSIZE   = 200_000   # filas por trozo
SAMPLE_SIZE = 50_000    # filas para calcular medianas globales

# 1) Detectar codificación (una sola vez)
with open(INPUT_CSV, "rb") as f:
    sample = f.read(50000)
enc = chardet.detect(sample)["encoding"]
print("Usando codificación detectada:", enc)

# 2) Calcular medianas globales de columnas que imputaremos al final
print(f"Calculando medianas globales con {SAMPLE_SIZE} filas de muestra…")
sample_df = pd.read_csv(INPUT_CSV, encoding=enc, nrows=SAMPLE_SIZE, low_memory=False)
global_medians = {
    col: sample_df[col].median()
    for col in ["Distance","AirTime","TaxiIn","TaxiOut"]
}
del sample_df  # liberamos memoria

# Función de pipeline sobre un trozo
def process_chunk(df):
    # 3) Eliminar duplicados dentro del chunk
    df = df.drop_duplicates()

    # 4) Conversión de tiempos HHMM → minutos desde medianoche
    def hhmm_to_minutes(x):
        if pd.isna(x): return np.nan
        ival = int(x)
        return (ival // 100) * 60 + (ival % 100)
    for col in ["DepTime","CRSDepTime","ArrTime","CRSArrTime"]:
        df[col + "Mins"] = df[col].apply(hhmm_to_minutes)

    # 5) Imputar retrasos parciales a 0 cuando no hay demora real
    delay_cols = ["CarrierDelay","WeatherDelay","NASDelay","SecurityDelay","LateAircraftDelay"]
    mask = (df.ArrDelay <= 0) | (df.Cancelled == 1)
    df.loc[mask, delay_cols] = 0

    # 6) CancellationCode a "N" si no hay cancelación
    df["CancellationCode"] = df.CancellationCode.fillna("N")

    # 7) Imputación por ruta
    df["Route"] = df.Origin + "-" + df.Dest
    for col in ["AirTime","TaxiIn","TaxiOut"]:
        df[col] = df[col].fillna(df.groupby("Route")[col].transform("median"))

    # 7bis) Si aún quedan nulos, imputar con mediana global
    for col, med in global_medians.items():
        df[col] = df[col].fillna(med)

    # 8) Eliminar outliers de ArrDelay (|z| < 3)
    z = np.abs((df.ArrDelay - df.ArrDelay.mean()) / df.ArrDelay.std())
    df = df[z < 3]

    # 9) Feature engineering
    df["ScheduledHour"] = (df["CRSDepTimeMins"] // 60).astype(int)
    df["Delayed15"]      = (df.ArrDelay > 15).astype(int)

    # 10) Selección de columnas finales
    keep = [
        "Year","Month","DayofMonth","DayOfWeek",
        "ScheduledHour","Distance","AirTime","TaxiIn","TaxiOut",
        "ArrDelay","DepDelay","Delayed15","UniqueCarrier","Route"
    ]
    return df[keep].copy()


# 3) Procesamiento por chunks y escritura incremental
first = True
for chunk in pd.read_csv(INPUT_CSV, encoding=enc,
                         low_memory=False,
                         chunksize=CHUNKSIZE):
    proc = process_chunk(chunk)
    proc.to_csv(
        OUTPUT_CSV,
        mode="w" if first else "a",
        index=False,
        header=first
    )
    print(f"  => Procesadas {len(chunk)} filas, resultado parcial: {len(proc)} filas")
    first = False

print(f"\n✅ Pipeline completo. Archivo generado: {OUTPUT_CSV}")
