# Fase 3 · Preprocesamiento de la demanda de CapMetro

## Reconciliación y reglas

El cuaderno reprodujo las cifras del EDA. El CSV tiene 61.668 eventos, 47 columnas, 67.277 ascensos y 66.741 descensos. Se verificó su SHA-256 y se convirtieron las once marcas temporales sin errores de lectura. Para los bloques se utilizó la fecha y hora APC, que describe el momento de recolección y reproduce la cobertura observada. Se conserva la fecha operativa como referencia de auditoría. Tiene 41 fechas frente a 24 APC. En 141 eventos precede a la APC por un día y en 32 por entre dos y ocho días. Estos últimos representan 42 ascensos y permanecen sujetos a revisión.

| Regla | Eventos | Ascensos en esos eventos | Decisión |
| --- | ---: | ---: | --- |
| Código de viaje igual a 0 | 1.758 | 3.343 | Excluir del agregado y guardar fila y motivo de origen |
| Ruta fija distinta de la de viaje | 4.503 | 5.027 | Conservar cuando el código de viaje sea admisible. Se admitieron 3.276 eventos con 3.076 ascensos |
| `booking_id` ausente | 537 | 1.413 | Omitir la variable. La ausencia no excluye eventos |
| Latitud o longitud en cero | 166 | 197 | Anular ambos componentes en los mismos 166 eventos |
| `non_rev_seconds` inválida | 2 | 4 | Anular solo la duración afectada |
| `non_rev_seconds`, `rev_seconds`, `dwell_time` válidas superiores a una hora | 7 / 27 / 66 | 27 / 165 / 648 | Conservar con señal de revisión |
| Filas duplicadas completas, magnitudes no geográficas negativas | 0 | 0 | Sin cambios |

Las reglas pueden solaparse. El registro de exclusiones usa una sola fila por evento y el balance cuenta cada exclusión una vez. El límite físico conservador de duración es 24 horas para una permanencia o un desplazamiento hasta el siguiente punto. La permanencia también se coteja con apertura y cierre. Las distancias se preservan en la unidad original, sin aplicar un máximo porque se desconoce la configuración de unidades. Los picos de pasajeros se conservan sin asumir capacidades de flota. Se retiraron tres columnas de las copias en memoria tras comprobar igualdad completa de `raw_on`, `raw_off` y `raw_max_load` con sus pares. Las demás variables observadas durante el evento se reservan para los usos detallados en el diccionario o en el CSV fuente.

## Rutas y balance de conservación

CapMetro define `current_route_id` como la ruta del viaje y `route_id` como el código fijo asociado al bloque. Se buscaron versiones de 2021 en Transitland, Mobility Database y OpenMobilityData. La búsqueda no proporcionó un catálogo con cobertura comprobada de julio a diciembre y una correspondencia verificable con las claves APC. Los 67 códigos dentro del rango de referencia son admisibles de forma provisional. El único código apartado es **0**. Los códigos se enumeran en el JSON. [Diccionario de CapMetro](https://data.texas.gov/dataset/APC-Raw-July-2021-December-2021/im6q-3pc9) · [Transitland](https://www.transit.land/data/feeds/f-9v6-capitalmetro) · [Mobility Database](https://mobilitydatabase.org/feeds/gtfs/mdb-150) · [OpenMobilityData](https://openmobilitydata.org/p/capital-metro/24).

**67.277 ascensos originales = 63.934 admitidos + 3.343 excluidos.** Se admitieron 59.910 de 61.668 eventos. Las tablas supervisada y Bandit contienen los mismos 63.934 ascensos en 1.153 bloques ruta–fecha–hora. Hay 24 bloques con ascensos observados iguales a cero. Las combinaciones ausentes quedan fuera de las tablas.

## Datos supervisados

| Conjunto | Fechas APC exactas (2021) | Filas | Rutas | Horas |
| --- | --- | ---: | ---: | --- |
| Entrenamiento (17) | 02, 11, 26 y 31 jul · 03, 17, 21 y 22 ago · 05, 14, 16 y 26 sep · 02, 09, 14 y 15 oct · 08 nov | 828 | 67 | 07, 11, 17, 21 |
| Validación (3) | 18, 21 y 28 nov | 143 | 63 | 11, 17, 21 |
| Prueba (4) | 05, 19, 22 y 28 dic | 182 | 56 | 07, 11, 17, 21 |

El corte 17/3/4 equivale a 70,8 %, 12,5 % y 16,7 % de las fechas. Conserva cuatro fechas finales para prueba y agrupa eventos del mismo día. Validación carece de observaciones a las 07:00. En prueba aparecen diciembre y miércoles, ausentes de entrenamiento. Todos los códigos de ruta y horas de ambos conjuntos aparecen en entrenamiento.

`passenger_demand` suma ascensos, que pueden incluir más de un viaje de una misma persona. Los predictores permitidos son `ruta`, `hora`, `dia_semana`, `mes` y `fin_semana`. Fecha, inicio, año, día de mes y cantidad de eventos se conservan como metadatos. La cantidad real de eventos, los conteos, la carga, las distancias y duraciones del propio bloque introducirían fuga. La muestra irregular no sustenta un rezago de hora o día anterior, y la cobertura de cuatro horas limita una representación cíclica. Se propone ajustar `OneHotEncoder(handle_unknown="ignore")` para ruta y día de semana dentro de un `ColumnTransformer` que preserve hora, mes y fin de semana. Todo ajuste usará entrenamiento. Comparar con una línea base y elegir hiperparámetros en validación antes de evaluar prueba. Dada la cobertura limitada, informar MAE, RMSE y R² junto con el desglose de errores y cobertura por fecha.

## Clustering y Bandit

Clustering conserva **67 perfiles**, de los cuales **39** cumplen el mínimo de 12 bloques, dos por cada hora y dos por tipo de día, con características completas. Los 28 restantes tienen motivos de inelegibilidad registrados. La propuesta inicial usa media, desviación y seis índices de demanda relativa por hora o tipo de día. La mediana, el CV y la carga quedan como alternativas. Se propone evaluar redundancia entre índices y estandarizar solo las características seleccionadas. Los códigos, conteos de cobertura e indicadores de calidad no se usarán como magnitudes de distancia. Las medias de categorías ausentes quedan vacías.

Bandit separa **971 bloques de calibración en 20 fechas** y **182 bloques de evaluación en cuatro fechas posteriores**. Hay **39 rutas elegibles** con criterios de cobertura calculados exclusivamente en calibración. Las 39 aparecen en evaluación. Se conservaron todos los bloques y se marcó la elegibilidad. Capacidad, flota, costos y recompensas quedan para la fase de simulación.

## Exportaciones y verificación

| Archivo CSV | Filas × columnas |
| --- | ---: |
| supervised_dataset | 1.153 × 11 |
| supervised_train | 828 × 11 |
| supervised_validation | 143 × 11 |
| supervised_test | 182 × 11 |
| clustering_profiles | 67 × 28 |
| bandit_demand | 1.153 × 13 |
| bandit_calibration | 971 × 13 |
| bandit_evaluation | 182 × 13 |
| exclusiones_eventos | 1.758 × 11 |

El cuaderno exporta siete gráficos, el registro de exclusión y el resumen de impacto por regla. El diccionario registra el esquema, tipos, unidades, origen y disponibilidad de cada variable. Las pruebas automatizadas reconstruyen claves y demanda desde el CSV, verifican el hash y contrastan archivos, particiones y elegibilidad.

[Cuaderno](../../notebooks/02_preprocessing.ipynb) · [Diccionario](diccionario_datos_procesados.md) · [Resumen JSON](../../outputs/metrics/preprocessing_summary.json) · [Gráficos](../../outputs/figures/preprocessing/) · [Pruebas](../../tests/test_preprocessing.py)
