## Fase 3: Preparación de Datos

**Objetivo:**

* Limpiar, transformar y preparar el dataset de vuelos para análisis y modelado posterior.

**Pasos realizados:**

1. **Carga de los datos**

   * Lectura de `airline.csv.shuffle` en Spark.
   * Para desarrollo rápido, uso de `limit(10000)` en versión *small* y eliminación de límite en dataset completo.

2. **Conversión de tipos**

   * Columnas numéricas (`Year`, `Month`, `DayofMonth`, `DayOfWeek`, `Distance`, `AirTime`, `TaxiIn`, `TaxiOut`, `DepDelay`, `ArrDelay`, `Cancelled`) pasadas a `DoubleType` y `IntegerType` según corresponda.

3. **Transformación de tiempos**

   * UDF `hhmm_to_minutes` para convertir campos `HHMM` (`DepTime`, `CRSDepTime`, `ArrTime`, `CRSArrTime`) a minutos desde medianoche.

4. **Limpieza de retrasos parciales**

   * Si `ArrDelay` <= 0 o `Cancelled` == 1, todos los retrasos parciales (`CarrierDelay`, `WeatherDelay`, `NASDelay`, `SecurityDelay`, `LateAircraftDelay`) se ponen a 0.

5. **Codificación de cancelaciones**

   * `CancellationCode` se rellena con `'N'` cuando es nulo.

6. **Rutas y medianas**

   * Creación de la columna `Route` como concatenación `Origin-Dest`.
   * Cálculo de la mediana global de `Distance`, `AirTime`, `TaxiIn`, `TaxiOut` mediante `approxQuantile`.

7. **Imputación por ruta**

   * Para `AirTime`, `TaxiIn`, `TaxiOut`, cálculo de la mediana por ruta (`percentile_approx`), unión y llenado de nulos con mediana de ruta y fallback a mediana global.
   * `Distance` imputada con mediana global.

8. **Eliminación de outliers**

   * Cálculo de media `m` y desviación estándar `s` de `ArrDelay`.
   * Filtrado de filas con |`ArrDelay` - m| / s >= 3.

9. **Selección de features finales**

   * Derivación de `ScheduledHour` a partir de `CRSDepTimeMins` (`int(CRSDepTimeMins / 60)`).
   * Creación de `Delayed15` como indicador binario (`1` si `ArrDelay` > 15).
   * Selección de columnas finales: `Year`, `Month`, `DayofMonth`, `DayOfWeek`, `ScheduledHour`, `Distance`, `AirTime`, `TaxiIn`, `TaxiOut`, `ArrDelay`, `DepDelay`, `Delayed15`, `UniqueCarrier`, `Route`.

10. **Salida**

    * Escritura en Parquet:

      * `data/vuelos_preparados_small.parquet` (muestra)
      * `data/vuelos_preparados.parquet` (dataset completo)

**Resultados de validación:**

* Dataset *small* (5k filas):

  * Sin nulos.
  * 0 duplicados.
  * Proporción `Delayed15` \~ 19.2%.
  * Rango `ScheduledHour`: 0–23.
  * 29 aerolíneas únicas, 2,273 rutas.

* Dataset completo (\~118M filas):

  * Sin nulos.
  * Proporción `Delayed15` \~ 17.7%.
  * Rango `ScheduledHour`: 0–24 (valor 24 corresponde a código horario 2400).
  * 29 aerolíneas, 7,766 rutas.

**Conclusión:**
Los datos han sido limpiados e imputados correctamente; se han eliminado outliers extremos y generado las variables finales para análisis y modelado de predicción de retrasos.
