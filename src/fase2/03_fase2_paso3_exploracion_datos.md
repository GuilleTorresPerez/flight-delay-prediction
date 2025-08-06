# Fase 2 - Comprensión de los datos: Paso 3 – Exploración de los datos

En esta sección se resumen los resultados obtenidos de las visualizaciones realizadas sobre la muestra del 10 % (≈50 000 vuelos) del dataset.

---

## 1. Distribución de ArrDelay

![Histograma ArrDelay](../../plots/hist_arrdelay.png)

- La mayoría de los vuelos llegan a tiempo o con pocos minutos de retraso.
- Existe una cola larga de retrasos positivos (hasta ~200 min en el rango visualizado).
- Se observan también valores negativos (vuelos adelantados), pero con menor frecuencia.

---

## 2. Retraso medio por mes

![Retraso medio por mes](../../plots/bar_avg_by_month.png)

- **Diciembre** es el mes con mayor retraso medio (~10 min), posiblemente por el tráfico navideño.
- **Septiembre** muestra el retraso medio más bajo (~3.3 min).
- Picos secundarios en verano (junio–agosto).

---

## 3. Retraso medio por día de la semana

![Retraso medio por día de la semana](../../plots/bar_avg_by_dow.png)

- Los días con más demoras son **jueves** (~8.8 min) y **viernes** (~9.5 min).
- El **sábado** (4.1 min) y el **martes** (5.7 min) son los más puntuales.
- Fin de semana en general más ágil que mitad de semana.

---

## 4. Tasa de cancelación por aerolínea

![Top 10 aerolíneas por tasa de cancelación](../../plots/bar_cancel_rate.png)

- **9E (Pinnacle)** lidera cancelaciones (~3.9 %).
- Le siguen **MQ (Envoy Air)** y **DH (Air Deccan)** con ~3.6 % y ~3.2 %.
- Aerolíneas principales (AA, NW) tienen tasas menores (~2.1 %–2.2 %).

---

## 5. Razones de cancelación

![Razones de cancelación](../../plots/bar_cancellation_reasons.png)

- Predominan las cancelaciones por **causa operativa (A)** y **meteorológica (B)**.
- Menos frecuentes NAS (C) y casi nulas por seguridad (D).

---

## 6. Columnas con más valores nulos

![Top 10 columnas con más nulos](../../plots/bar_missing_values.png)

- `CancellationCode`: ~49 000 nulos (solo existe si Cancelled=1).
- Retrasos desglosados (`CarrierDelay`, `WeatherDelay`, etc.): >36 000 nulos (solo si ArrDelay>0).
- `AirTime`, `TaxiIn`, `TaxiOut`, `TailNum`: ~15 000 nulos.

---

## 7. Distancia vs Retraso – Scatter mejorado

![Scatter mejorado](../../plots/scatter_distance_vs_arrdelay.png)

- Se recortó la distancia al percentil 95 y los retrasos al percentil 1–99 para evitar outliers extremos.
- Gran densidad en vuelos de 0–1 500 mi con retrasos en ±50 min.

---


## 10. Heatmap filtrado: Retraso medio por Día vs Hora

![Heatmap filtered](../../plots/heatmap_delay_filtered.png)

- Destaca la franja **14–19 h** con mayores retrasos (15–20 min), especialmente **miércoles a viernes**.
- Mañanas y domingos más puntuales.
- El filtrado (≥20 vuelos) elimina artefactos de celdas con pocos datos.

---

## Conclusión general

- **Retrasos acumulados en tardes** por efecto cascada y horas pico.
- **Miércoles–viernes** son los días críticamente menos puntuales.
- **Fines de semana** (especialmente sábados y domingos) operan con menos demoras.
- **Cancelaciones** motivadas sobre todo por razones operativas y meteorológicas.
- Existen varias columnas clave con gran proporción de datos faltantes que deberán abordarse en la fase de preparación.

Este análisis EDA sienta las bases para la **Fase 3: Preparación de los datos**, donde se realizará la limpieza, transformación y construcción de variables para el modelado predictivo.

---

*Reporte generado para la documentación CRISP-DM del proyecto de predicción de retrasos en vuelos domésticos en EE. UU.*
