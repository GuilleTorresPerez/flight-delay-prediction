import pandas as pd
import zipfile
from pathlib import Path

# --- 1. Definir rutas ---
data_dir = Path("data")
zip_path = data_dir / "airline.csv.shuffle.zip"        # Cambia si tu ZIP tiene otro nombre
csv_filename = "airline.csv.shuffle"            # Nombre exacto dentro del ZIP
carriers_path = data_dir / "carriers.csv"

# --- 2. Leer el CSV desde el ZIP ---
with zipfile.ZipFile(zip_path) as z:
    with z.open(csv_filename) as f:
        # nrows = total_rows * frac
        df = pd.read_csv(f, encoding='latin-1', low_memory=False, nrows=500_000)
        df = df.sample(frac=0.1, random_state=42)  # toma el 10% de esas 500 k filas

# --- 3. Leer carriers.csv ---
carriers = pd.read_csv(carriers_path)

# --- 4. Exploración preliminar ---
print("📦 Tamaño del dataset:", df.shape)
print("\n🧱 Columnas:")
print(df.columns.tolist())

print("\n🔢 Tipos de datos:")
print(df.dtypes)

print("\n🚨 Valores nulos:")
print(df.isnull().sum())

print("\n📊 Estadísticas descriptivas:")
print(df.describe(include='all'))

print("\n✈️ Aerolíneas únicas:", df['UniqueCarrier'].nunique())
print("🔎 Ejemplo tabla carriers:")
print(carriers.head())
