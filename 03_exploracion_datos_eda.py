import pandas as pd
import zipfile
from pathlib import Path
import matplotlib
# Usa Agg para poder generar archivos sin necesidad de GUI
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# --- 1. Cargar datos desde ZIP ---
data_dir = Path("data")                         # Define la carpeta donde esta el ZIP
zip_path = data_dir / "airline.csv.shuffle.zip" # Construye la ruta al ZIP
csv_name = "airline.csv.shuffle"                # Nombre del CSV dentro del ZIP
with zipfile.ZipFile(zip_path) as z:            # Abre el ZIP
    with z.open(csv_name) as f:                 # Abre el CSV dentro del ZIP
        df = pd.read_csv(f, encoding='latin-1', low_memory=False, nrows=500_000)    # Lee el CSV, limitando a 500k filas
        df = df.sample(frac=0.1, random_state=42)                                   # Toma una muestra del 10% de las filas

# Crea carpeta para las gráficas
output_dir = Path("plots")
output_dir.mkdir(exist_ok=True)

# --- 2. Distribución de ArrDelay ---
plt.figure()                                                            # Crea una figura nueva

# dropna() → elimina valores nulos (necesario para graficar)
# bins=50 → divide el eje X en 50 rangos (más bins = más detalle)
# range=(-50, 200) → muestra solo retrasos entre –50 y 200 minutos
df['ArrDelay'].dropna().hist(bins=50, range=(-50, 200))
plt.title('Distribución de ArrDelay (–50 a 200 min)')
plt.xlabel('Retraso llegada (min)')
plt.ylabel('Frecuencia')
plt.savefig(output_dir / "hist_arrdelay.png", bbox_inches='tight')
plt.close()

# --- 3. Retraso medio por mes ---
# df.groupby('Month')
# Agrupas todos los vuelos por mes (1 = enero, 12 = diciembre)
# ['ArrDelay'].mean()
# Calculas el retraso medio de llegada para cada mes
# .sort_index()
# Aseguras que los meses estén en orden (1 a 12) en lugar de desordenados por valor de retraso
avg_month = df.groupby('Month')['ArrDelay'].mean().sort_index()
plt.figure()
avg_month.plot(kind='bar')
plt.title('Retraso medio de llegada por mes')
plt.xlabel('Mes')
plt.ylabel('ArrDelay medio (min)')
plt.savefig(output_dir / "bar_avg_by_month.png", bbox_inches='tight')
plt.close()

# Igual que antes pero para días de la semana
# --- 4. Retraso medio por día de la semana ---
avg_dow = df.groupby('DayOfWeek')['ArrDelay'].mean().sort_index()
plt.figure()
avg_dow.plot(kind='bar')
plt.title('Retraso medio de llegada por día de la semana')
plt.xlabel('Día (1=Lu, 7=Do)')
plt.ylabel('ArrDelay medio (min)')
plt.savefig(output_dir / "bar_avg_by_dow.png", bbox_inches='tight')
plt.close()


# --- 5. Top 10 aerolíneas por tasa de cancelación ---
# df.groupby('UniqueCarrier')
# Agrupa el DataFrame por aerolínea (UniqueCarrier), por ejemplo:
# ['Cancelled'].mean()
# Calcula el promedio de la columna Cancelled por aerolínea.
# .sort_values(ascending=False)
# Ordena los resultados de mayor a menor
# .head(10)
cancel_rate = df.groupby('UniqueCarrier')['Cancelled'].mean()\
                .sort_values(ascending=False).head(10)
plt.figure()
cancel_rate.plot(kind='bar')
plt.title('Top 10 aerolíneas por tasa de cancelación')
plt.xlabel('Código aerolínea')
plt.ylabel('Proporción cancelados')
plt.savefig(output_dir / "bar_cancel_rate.png", bbox_inches='tight')
plt.close()

# --- 6. Columnas con más valores nulos (top 10) ---
#  df.isnull()
# → Devuelve un DataFrame de booleanos (True donde hay nulos)
#  .sum()
# → Cuenta cuántos True hay en cada columna = cuántos nulos tiene
#  .sort_values(ascending=False)
# → Ordena de mayor a menor cantidad de nulos
#  .head(10)
# → Se queda con las 10 columnas con más valores nulos
missing = df.isnull().sum().sort_values(ascending=False).head(10)
plt.figure()
missing.plot(kind='bar')
plt.title('Top 10 columnas con más valores nulos')
plt.ylabel('Cantidad de nulos')
plt.savefig(output_dir / "bar_missing_values.png", bbox_inches='tight')
plt.close()

# --- 7. Distancia vs ArrDelay (scatter) ---
plt.figure()
# Crea un gráfico de dispersión:
# s=5 → tamaño de los puntos (más pequeño = menos ruido)
# alpha=0.2 → transparencia (para que se vean mejor las zonas densas)
plt.scatter(df['Distance'], df['ArrDelay'], s=5, alpha=0.2)
# sirve para recortar valores extremos que distorsionarían la visualización
max_dist = df['Distance'].quantile(0.95)
plt.title('Distancia vs Retraso de llegada')
plt.xlabel('Distance (millas)')
plt.ylabel('ArrDelay (min)')
plt.xlim(0, max_dist)
plt.savefig(output_dir / "scatter_distance_vs_arrdelay.png", bbox_inches='tight')
plt.close()


# --- 8. Razones de cancelación (sólo vuelos cancelados) ---
# df[df['Cancelled']==1]
# → Filtra solo los vuelos cancelados (Cancelled == 1)
# ['CancellationCode']
# → Selecciona la columna que indica el motivo de la cancelación
# .value_counts()
# → Cuenta cuántas veces aparece cada código (A, B, C, D)
cancel_counts = df[df['Cancelled']==1]['CancellationCode'].value_counts()

plt.figure(figsize=(6,4))
cancel_counts.plot(kind='bar')
plt.title('Razones de cancelación (sólo vuelos cancelados)')
plt.xlabel('Código de cancelación')
plt.ylabel('Número de vuelos')
plt.savefig("plots/bar_cancellation_reasons.png", bbox_inches='tight')
plt.close()


# Extraer hora programada de salida (0–23)
# // 100 → de 1430 saca 14
# .astype(int) → convierte a entero
# .clip(0, 23) → limita el valor entre 0 y 23 (por si hay errores raros)
df['Hour'] = (df['CRSDepTime'] // 100).astype(int).clip(0,23)

# Pivot table: retraso medio
pivot = df.pivot_table(index='DayOfWeek', columns='Hour', values='ArrDelay', aggfunc='mean')

# Plot
# la matriz con el retraso medio por día y hora
mean_pivot = df.pivot_table(
    index='DayOfWeek', columns='Hour', values='ArrDelay', aggfunc='mean'
)
# la matriz con el número de vuelos por celda
count_pivot = df.pivot_table(
    index='DayOfWeek', columns='Hour', values='ArrDelay', aggfunc='count'
)
# una máscara que oculta celdas con muy pocos vuelos (menos de 20)
mask = count_pivot < 20

# cmap='RdYlBu_r' → el color varía de rojo (retraso) a azul (adelanto)
# center=0 → el color medio (blanco) está en cero minutos
# annot=count_pivot → anota cada celda con el número de vuelos (súper útil)
# mask=mask → oculta las celdas poco fiables
# linewidths=0.5 → separa las celdas con líneas finas
plt.figure(figsize=(12,5))
sns.heatmap(
    mean_pivot, mask=mask, cmap='RdYlBu_r', center=0,
    annot=count_pivot, fmt=".0f", cbar_kws={'label':'ArrDelay medio'},
    linewidths=.5
)
plt.title('ArrDelay medio (celdas con ≥20 vuelos)')
plt.xlabel('Hora del día')
plt.ylabel('Día de la semana')
plt.savefig("plots/heatmap_delay_filtered.png", bbox_inches='tight')
plt.close()


print(f"Gráficas guardadas en: {output_dir.resolve()}")




# contar vuelos y ver el retraso medio en jueves (DayOfWeek=4), hora=4
sub = df[(df['DayOfWeek']==4) & (df['Hour']==4)]
print("n vuelos:", len(sub))
print("ArrDelay medio:", sub['ArrDelay'].mean())
print(sub['ArrDelay'].describe())

