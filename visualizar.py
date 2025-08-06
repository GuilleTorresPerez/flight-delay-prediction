import pyarrow.parquet as pq
import pandas as pd

# Ruta a tu carpeta Parquet
path = 'data/vuelos_preparados.parquet'

# Lee el dataset completo (Spark‐style) y saca el schema
dataset = pq.ParquetDataset(path)
print("=== ESQUEMA ===")
print(dataset.schema)

# Carga un muestreo en Pandas y muestra 5 filas en CSV
table = dataset.read().to_pandas()
print("\n=== 5 FILAS ===")
print(table.head(5).to_csv(index=False))
EOF
