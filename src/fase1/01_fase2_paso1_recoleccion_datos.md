
# Fase 2 - Comprensión de los datos: Paso 1 - Recolección de los datos

## Origen del Dataset

- **Fuente**: [Stat Computing 2009 Data Expo](http://stat-computing.org/dataexpo/2009/)
- **Descripción**: Datos de vuelos comerciales dentro de EE.UU. desde 1987 hasta 2008.
- **Formato**: CSV comprimido en un archivo ZIP.
- **Tamaño completo**: ~12 GB (descomprimido).
- **Muestra utilizada**: 50.000 registros del archivo `airline.csv.shuffle`.

## Estructura de los Datos

- **Número de columnas**: 29
- **Columnas relevantes**:
  - Fechas: `Year`, `Month`, `DayofMonth`, `DayOfWeek`
  - Horarios: `DepTime`, `CRSDepTime`, `ArrTime`, `CRSArrTime`
  - Retrasos: `ArrDelay`, `DepDelay`, `CarrierDelay`, `WeatherDelay`, etc.
  - Otros: `Cancelled`, `CancellationCode`, `Diverted`, `FlightNum`, `TailNum`, `Origin`, `Dest`, `Distance`

## Exploración Inicial

- **Total de registros cargados**: 50.000
- **Aerolíneas únicas (UniqueCarrier)**: 29
- **Columnas con valores faltantes notables**:
  - `AirTime` (15.909 nulos)
  - `TaxiIn`, `TaxiOut`, `TailNum` (alrededor de 15.000 nulos)
  - `CarrierDelay`, `WeatherDelay`, `NASDelay`, `LateAircraftDelay`, `SecurityDelay` (36.000+ nulos)
- **Inconsistencias detectadas**:
  - `AirTime` contiene valores negativos (ej. -1396)

## Herramientas utilizadas

- Lenguaje: Python 3.12
- Librerías: `pandas`, `zipfile`, `pathlib`
- Entorno: entorno virtual creado con `venv`

---

Este informe corresponde al **Paso 1 de la Fase 2** del proyecto CRISP-DM para la predicción de retrasos en vuelos domésticos en EE.UU.
