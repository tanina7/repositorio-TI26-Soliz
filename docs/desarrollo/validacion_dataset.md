# Validación inicial del dataset

**Archivo.** `data/raw/capital_metro_muestra_2021.csv`  
**Fuente.** Capital Metropolitan Transportation Authority (CapMetro), [APC Raw July 2021 – December 2021](https://data.texas.gov/dataset/APC-Raw-July-2021-December-2021/im6q-3pc9).

## Resultados y mínimos del docente

| Verificación | Resultado | Mínimo | Estado |
| --- | ---: | ---: | --- |
| Registros | 61.668 | 5.000 | PASS |
| Columnas | 47 | 13 | PASS |
| Variables categóricas, incluidos identificadores | 21 | 3 | PASS |
| Variables cuantitativas, descontando tres copias exactas | 11 | 10 | PASS |

El archivo ocupa **19.100.225 bytes (18,22 MiB)**. El SHA-256, igual antes y después del traslado, es `d33b7eaf505424ace66fa9c5571cbbc9fbe51635abcc70f3641c8ed24ff7ef18`.

Se compararon filas completas contando las copias posteriores a la primera. Hay **0 filas duplicadas** y **537 valores nulos** en total, todos en `booking_id` (0,87 % de las filas). Los códigos y fechas enteras se conservaron tal como aparecen en el CSV. El protocolo de validación sólo lee los datos y deriva fechas en memoria para contarlas.

## Cobertura temporal

La distribución principal usa el día calendario de `apc_date_time`, interpretado con el formato `%Y%m%d%H%M%S`. Se observan **24 fechas**, del **2 de julio al 28 de diciembre de 2021**, con cuatro fechas por mes. El campo `transit_date_time` contiene **41 fechas** entre el **30 de junio y el 28 de diciembre de 2021**. La elección del campo temporal afecta a los recuentos y deberá justificarse al definir las particiones.

| Mes de 2021 | Registros por fecha APC | Registros por fecha de servicio |
| --- | ---: | ---: |
| Junio | 0 | 2 |
| Julio | 10.044 | 10.042 |
| Agosto | 10.591 | 10.591 |
| Septiembre | 9.955 | 9.955 |
| Octubre | 11.132 | 11.132 |
| Noviembre | 10.894 | 10.894 |
| Diciembre | 9.052 | 9.052 |
| **Total** | **61.668** | **61.668** |

## Rutas y redundancias

- `route_id` tiene **77 códigos distintos**, incluido el código `0` en 538 registros. Hay 76 códigos distintos si se excluye ese valor del recuento. Su significado queda por confirmar.
- `current_route_id` y `headsign_route` tienen 68 códigos distintos cada uno. Difieren de `route_id` en 4.503 y 4.542 filas, respectivamente. Conviene revisar su significado antes de decidir qué campo representa la ruta.
- Las únicas parejas con igualdad exacta en toda la muestra son `max_load` y `raw_max_load`, `offs` y `raw_off`, y `ons` y `raw_on`. La igualdad observada se limita a este archivo.

## Tipos y significado de las columnas

Los tipos corresponden a la inferencia de Pandas al leer el CSV. El papel indicado es una clasificación inicial basada en el nombre y los valores. Los códigos numéricos identifican entidades o categorías. `actual_sequence` indica orden. Las 14 columnas cuantitativas contienen conteos, distancias, duraciones o coordenadas. Las 11 medidas distintas incluyen estas últimas y no implican 11 predictores utilizables. Los conteos del mismo evento requieren especial cuidado para evitar fuga de información.

| Columna | Tipo inferido | Papel | Nulos |
| --- | --- | --- | ---: |
| `act_trip_start_time` | `int64` | Temporal codificada | 0 |
| `actual_sequence` | `int64` | Ordinal | 0 |
| `apc_date_time` | `int64` | Temporal codificada | 0 |
| `block_id` | `int64` | Categórica (código o identificador) | 0 |
| `booking_id` | `str` | Categórica (código o identificador) | 537 |
| `booking_num` | `int64` | Categórica (código o identificador) | 0 |
| `booking_start_date` | `int64` | Temporal codificada | 0 |
| `bs_id` | `int64` | Categórica (código o identificador) | 0 |
| `close_date_time` | `int64` | Temporal codificada | 0 |
| `current_route_id` | `int64` | Categórica (código o identificador) | 0 |
| `day_type_vs` | `int64` | Categórica (código o identificador) | 0 |
| `direction_code_id` | `int64` | Categórica (código o identificador) | 0 |
| `dwell_time` | `int64` | Cuantitativa | 0 |
| `ext_trip_id` | `int64` | Categórica (código o identificador) | 0 |
| `garage_id` | `int64` | Categórica (código o identificador) | 0 |
| `headsign_route` | `int64` | Categórica (código o identificador) | 0 |
| `import_error` | `int64` | Categórica (código o identificador) | 0 |
| `import_trip_error` | `int64` | Categórica (código o identificador) | 0 |
| `insert_date_time` | `int64` | Temporal codificada | 0 |
| `max_load` | `int64` | Cuantitativa | 0 |
| `non_rev_distance` | `float64` | Cuantitativa | 0 |
| `non_rev_seconds` | `int64` | Cuantitativa | 0 |
| `num_sat` | `int64` | Cuantitativa | 0 |
| `offs` | `int64` | Cuantitativa | 0 |
| `ons` | `int64` | Cuantitativa | 0 |
| `open_date_time` | `int64` | Temporal codificada | 0 |
| `operator_id` | `int64` | Categórica (código o identificador) | 0 |
| `position_source` | `int64` | Categórica (código o identificador) | 0 |
| `quality_indicator` | `int64` | Categórica (código o identificador) | 0 |
| `raw_max_load` | `int64` | Cuantitativa | 0 |
| `raw_off` | `int64` | Cuantitativa | 0 |
| `raw_on` | `int64` | Cuantitativa | 0 |
| `rev_distance` | `float64` | Cuantitativa | 0 |
| `rev_seconds` | `int64` | Cuantitativa | 0 |
| `route_id` | `int64` | Categórica (código o identificador) | 0 |
| `run_id` | `int64` | Categórica (código o identificador) | 0 |
| `sched_time` | `int64` | Temporal codificada | 0 |
| `seg_arr_time` | `int64` | Temporal codificada | 0 |
| `seg_dep_time` | `int64` | Temporal codificada | 0 |
| `start_trip_time` | `int64` | Temporal codificada | 0 |
| `time_id` | `int64` | Categórica (código o identificador) | 0 |
| `tp_id` | `int64` | Categórica (código o identificador) | 0 |
| `transit_date_time` | `int64` | Temporal codificada | 0 |
| `variation` | `str` | Categórica (código o identificador) | 0 |
| `veh_lat` | `float64` | Cuantitativa | 0 |
| `veh_long` | `float64` | Cuantitativa | 0 |
| `vehicle_id` | `int64` | Categórica (código o identificador) | 0 |

## Adecuación y limitaciones

Los conteos de ascensos (`ons`) permiten plantear una medida de demanda observada por ruta y horario. Los perfiles agregados pueden alimentar el clustering y servir como referencia de demanda para un simulador con costos y capacidad explícitos. Los nulos, códigos categóricos, marcas temporales y campos redundantes requieren decisiones de preprocesamiento. La muestra cubre días aislados y su método de selección no está documentado, lo que limita la representatividad temporal. El proveedor describe los datos APC como registros crudos del sistema de localización de vehículos e indica que sus informes oficiales pasan por controles adicionales. La reserva del dataset con el docente está pendiente de confirmación. [Ficha pública del dataset](https://catalog.data.gov/dataset/apc-raw-july-2021-december-2021).

## Inclusión en Git

El tamaño está por debajo del umbral de advertencia de GitHub de 50 MiB y del límite de 100 MiB por archivo, por lo que cabe en el flujo habitual de Git. CapMetro autoriza la reproducción y redistribución de sus datos alojados en el portal bajo una licencia limitada y revocable, con restricciones sobre el uso asociado de marcas y materiales protegidos. Se identifica a Capital Metropolitan Transportation Authority como titular y se enlaza la fuente. El CSV queda disponible para versionado local. [Límites de GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github) · [Condiciones de uso de CapMetro](https://www.capmetro.org/developertools).

