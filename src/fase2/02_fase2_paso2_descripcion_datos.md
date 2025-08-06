
# Fase 2 - Comprensión de los datos: Paso 2 - Descripción de los datos

En esta etapa se analiza el significado, tipo y utilidad potencial de cada atributo del dataset de vuelos.

## Tabla descriptiva de columnas

| Columna             | Tipo        | Descripción                                                                 | Ejemplo / Notas                             |
|---------------------|-------------|------------------------------------------------------------------------------|---------------------------------------------|
| Year                | int64       | Año del vuelo                                                               | 2006, 2008                                   |
| Month               | int64       | Mes del vuelo (1–12)                                                        | 1 (Enero)                                    |
| DayofMonth          | int64       | Día del mes del vuelo                                                       | 15                                           |
| DayOfWeek           | int64       | Día de la semana (1=Lunes, 7=Domingo)                                       | 5                                            |
| DepTime             | float64     | Hora real de salida (local, en formato hhmm)                                | 1342 (13:42)                                 |
| CRSDepTime          | int64       | Hora programada de salida                                                   | 1330                                         |
| ArrTime             | float64     | Hora real de llegada                                                        | 1545                                         |
| CRSArrTime          | int64       | Hora programada de llegada                                                  | 1530                                         |
| FlightNum           | int64       | Número de vuelo                                                             | 132                                          |
| TailNum             | object      | Matrícula del avión                                                         | N753UW, puede usarse para analizar aviones  |
| UniqueCarrier       | object      | Código de aerolínea                                                         | 'DL', 'UA', 'AA'                             |
| Origin              | object      | Código IATA del aeropuerto de origen                                        | 'ATL'                                        |
| Dest                | object      | Código IATA del aeropuerto de destino                                       | 'JFK'                                        |
| Distance            | float64     | Distancia en millas                                                         | 540                                          |
| AirTime             | float64     | Tiempo en vuelo (en minutos)                                                | 110                                          |
| ActualElapsedTime   | float64     | Tiempo total real del vuelo (incluye taxi)                                  | 135                                          |
| CRSElapsedTime      | float64     | Tiempo estimado programado del vuelo (minutos)                              | 125                                          |
| TaxiIn              | float64     | Tiempo de taxi al llegar                                                    | 5                                            |
| TaxiOut             | float64     | Tiempo de taxi al salir                                                     | 10                                           |
| ArrDelay            | float64     | Retraso de llegada (minutos)                                                | Positivo = llegó tarde                      |
| DepDelay            | float64     | Retraso de salida (minutos)                                                 |                                              |
| Cancelled           | int64       | 1 = Cancelado, 0 = No                                                       |                                              |
| CancellationCode    | object      | Razón de cancelación: A = aerolínea, B = clima, C = NAS, D = seguridad     | Solo si Cancelled = 1                        |
| Diverted            | int64       | 1 = Desviado, 0 = No                                                        |                                              |
| CarrierDelay        | float64     | Retraso atribuido a la aerolínea                                            | Solo si ArrDelay > 0                         |
| WeatherDelay        | float64     | Retraso por clima                                                           |                                              |
| NASDelay            | float64     | Retraso por NAS (Sistema Nacional del Espacio Aéreo)                        |                                              |
| SecurityDelay       | float64     | Retraso por seguridad                                                       |                                              |
| LateAircraftDelay   | float64     | Retraso por llegada tardía del avión anterior                               |                                              |

## Observaciones

- Algunas columnas están relacionadas: por ejemplo, si ArrDelay es 0, lo esperable es que todos los tipos de delay también lo sean o estén vacíos.
- Existen columnas que posiblemente se puedan transformar (por ejemplo, convertir horas a formato datetime o minutos desde medianoche).
- Se observaron valores faltantes en varias de estas columnas, lo cual deberá ser abordado en la preparación de datos.

---

Este informe corresponde al **Paso 2 de la Fase 2** del proyecto CRISP-DM para predicción de retrasos en vuelos.
