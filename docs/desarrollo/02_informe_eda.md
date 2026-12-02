# Fase 2 · Análisis exploratorio de la demanda de CapMetro

## Objetivo y metodología

Caracterizar la cobertura, la calidad y la demanda observada en la muestra local del escenario 10. El cuaderno lee el CSV original, coteja las 47 variables con el diccionario de CapMetro y deriva en memoria la fecha y hora APC. Para comparar demanda, suma ascensos por bloque de una hora y promedia sobre los bloques observados. En los perfiles por ruta, cada bloque representa una combinación de ruta, fecha y hora. [Fuente y diccionario oficial](https://data.texas.gov/dataset/APC-Raw-July-2021-December-2021/im6q-3pc9).

## Características y estadísticas

El archivo contiene **61.668 registros**, **47 columnas**, **67.277 ascensos** y **66.741 descensos**. Pesa **19.100.225 bytes** y ocupa **27,86 MiB** en memoria profunda de Pandas. El diccionario distingue identificadores de variables cuantitativas. Las tres copias exactas de conteos se excluyeron de las correlaciones y de la tabla descriptiva de magnitudes.

| Variable | Media | Mediana | Máximo | Filas señaladas por IQR |
| --- | ---: | ---: | ---: | ---: |
| Ascensos | 1,09 | 1 | 68 | 7.355 |
| Descensos | 1,08 | 1 | 42 | 7.265 |
| Carga a bordo | 5,71 | 4 | 64 | 2.117 |
| Permanencia en parada (s) | 145,16 | 15 | 13.504 | 11.315 |
| Distancia comercial (unidad original) | 0,79 | 0,47 | 24,01 | 4.712 |
| Tiempo comercial al siguiente punto (s) | 254,12 | 143 | 65.288 | 5.631 |

La cola superior eleva la media de permanencia y tiempo comercial. El máximo de `non_rev_seconds` es **495.740.475 segundos**, unos **15,7 años**. Es incompatible con un desplazamiento operativo al siguiente punto y requiere investigar un posible error de codificación o medición. El umbral IQR de esa variable es cero porque sus cuartiles son cero. Los 26 valores positivos quedan señalados por esa regla y requieren una revisión diferenciada. El máximo de 68 ascensos debe contrastarse con la carga, el vehículo y el contexto antes de decidir su tratamiento. Las distancias conservan la unidad original porque el CSV carece de la configuración de millas o kilómetros.

## Cobertura y demanda temporal

La muestra contiene **24 fechas APC** entre el 2 de julio y el 28 de diciembre de 2021. Hay cuatro fechas por mes y **un único bloque horario observado por fecha**. Solo aparecen bloques que comienzan a las **07:00, 11:00, 17:00 y 21:00**, seis por hora. Cada total describe filas muestreadas. En particular, cobertura de un bloque significa presencia de filas y su completitud es desconocida.

| Mes APC | Registros | Ascensos observados | Bloques | Ascensos por bloque |
| --- | ---: | ---: | ---: | ---: |
| Julio | 10.044 | 10.032 | 4 | 2.508,00 |
| Agosto | 10.591 | 11.804 | 4 | 2.951,00 |
| Septiembre | 9.955 | 10.398 | 4 | 2.599,50 |
| Octubre | 11.132 | 13.125 | 4 | 3.281,25 |
| Noviembre | 10.894 | 12.585 | 4 | 3.146,25 |
| Diciembre | 9.052 | 9.333 | 4 | 2.333,25 |

Las **07:00** registraron el mayor promedio, **3.526,17 ascensos por bloque**, seguidas por las **17:00** con **3.398,83**. Los 12 bloques laborales promediaron **3.376,58** y los 12 de fin de semana **2.229,83**. El jueves tuvo la mayor media por día de la semana, **4.376,67** en tres bloques. Las diferencias pueden reflejar la mezcla de horarios, rutas y cantidad de registros. La clasificación laboral se basa en el día calendario y no identifica feriados.

`transit_date_time` describe el día operativo del horario activo. Tiene **41 fechas**, del 30 de junio al 28 de diciembre, y puede anteceder a la fecha APC. La selección de fechas y la completitud de cada bloque se desconocen. Las sumas mensuales corresponden a la muestra y la desagregación por hora describe únicamente cuatro horarios.

## Resultados por ruta

`current_route_id` identifica la ruta de viaje de cada entrada. Se obtuvieron **67 códigos admisibles** por rango y se dejaron aparte **1.758 registros con 3.343 ascensos**. La admisibilidad numérica es un criterio exploratorio. La pertenencia al servicio comercial debe contrastarse con un catálogo histórico. El campo `route_id`, fijo y asociado al bloque, tiene **77 códigos** y difiere de la ruta de viaje en **4.503 filas**.

| Ruta | Registros | Ascensos | Bloques | Ascensos por bloque |
| --- | ---: | ---: | ---: | ---: |
| 300 | 5.027 | 6.011 | 24 | 250,46 |
| 801 | 3.697 | 5.842 | 24 | 243,42 |
| 7 | 4.352 | 4.871 | 24 | 202,96 |
| 10 | 4.271 | 4.699 | 24 | 195,79 |
| 20 | 3.728 | 4.214 | 24 | 175,58 |

La ruta 111 tuvo la menor media, **0,50 ascensos por bloque**, sobre ocho bloques. La ruta 1, con 24 bloques y 12 por tipo de día, promedió **146,83** en días laborales y **124,25** en fines de semana. Los rankings indican el denominador y el mapa conserva las horas sin observaciones como celdas vacías.

## Calidad y fuga de información

- Se identificaron **537 faltantes** en `booking_id` (**0,87 %**), **0 duplicados completos** y **0 columnas constantes**.
- `ons/raw_on`, `offs/raw_off` y `max_load/raw_max_load` coincidieron en todas las filas. Hubo **538** códigos fuera de rango en cada uno de `route_id` y `block_id`. Los ceros en `tp_id`, `operator_id` y `run_id` pueden tener significado documentado.
- **166 filas** tienen algún componente de coordenada en cero. Las demás cumplen los límites físicos y caen en la caja geográfica exploratoria. Las magnitudes no geográficas revisadas tienen **0 negativos**.
- Las 11 marcas temporales se pudieron convertir. En **32 filas**, la fecha operativa precede a la APC por más de un día. Hubo 141 filas con un día de diferencia. El intervalo entre apertura y cierre concuerda con `dwell_time` en todas las filas.
- Frente a los ascensos, la carga obtuvo Pearson **0,312** y la permanencia obtuvo Spearman **0,398**. Los descensos mostraron Pearson **0,085** y Spearman **−0,244**. La diferencia entre coeficientes merece inspección de las distribuciones discretas y los empates. Las correlaciones describen asociaciones. La carga, la permanencia, los descensos, los ascensos y las medidas realizadas del bloque objetivo serían fuentes de fuga si se usan para pronosticar ese mismo bloque.

## Decisiones para la fase siguiente

1. Contrastar los códigos de ruta con el catálogo de 2021 y resolver el significado y tratamiento de los códigos especiales.
2. Definir el calendario operativo y la unidad ruta–fecha–hora. Conservar indicadores de cobertura y separar los conjuntos cronológicamente por día. Ajustar cualquier transformación exclusivamente con entrenamiento.
3. Investigar duraciones físicamente incompatibles y coordenadas en cero con los códigos de calidad. Documentar por separado los criterios para errores de medición y picos plausibles de demanda.
4. Construir predictores con calendario, programación disponible y rezagos causales. Para clustering, resumir perfiles por ruta con media, dispersión, tipo de día, carga y cobertura. En la futura simulación, usar la demanda observada para calibrar escenarios y declarar los supuestos de capacidad y costo.

El patrón más sólido para esta fase es la diferencia entre bloques observados. La escasez de fechas y horas determina cuáles comparaciones y evaluaciones tienen apoyo en los datos.

[Cuaderno ejecutado](../../notebooks/01_EDA.ipynb) · [Indicadores JSON](../../outputs/metrics/eda_summary.json) · [Gráficos PNG](../../outputs/figures/eda/)
