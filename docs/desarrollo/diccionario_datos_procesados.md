# Diccionario de datos procesados

S = supervisado y sus particiones, C = clustering, B = Bandit y sus dos periodos, E = auditoría de exclusiones. Las fechas CSV son ISO sin zona horaria. Las celdas numéricas vacías representan valores ausentes.

| Variable | Tipo | Unidad | Origen | Transformación | Uso | Disponibilidad previa | Limitación |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ruta | Entero categórico | Código | current_route_id admisible | Renombrado | S/C/B | Sí, ruta a pronosticar | Validez comercial provisional |
| fecha_apc | Datetime | Día | apc_date_time | Fecha calendario a medianoche | S/B/E | Sí, día objetivo | Reloj APC sin zona documentada |
| bloque_horario | Datetime | Hora | apc_date_time | Truncado a la hora | S/B/E | Sí, inicio objetivo | Solo bloques observados |
| anio, mes, dia_mes | Entero | Calendario | fecha_apc | Componentes de fecha | S | Sí, solo mes en lista inicial | Un año y seis meses |
| dia_semana | Entero categórico | 0–6 | fecha_apc | Lunes = 0 | S | Sí | Miércoles ausente en entrenamiento |
| hora | Entero | Hora 0–23 | bloque_horario | Hora de inicio | S/B | Sí | Solo 7, 11, 17, 21 |
| fin_semana, tipo_dia | Entero binario / texto | Categoría | fecha_apc | Sábado o domingo | S/B (tipo_dia solo B) | Sí | Sin feriados verificados |
| passenger_demand | Entero | Ascensos | ons | Suma por ruta y bloque | S/B | No, objetivo observado | Ascensos de la muestra |
| eventos_observados | Entero | Eventos | Filas admitidas | Conteo por bloque | S/B | No | Presencia, sin garantía de completitud |
| carga_media | Real | Pasajeros a bordo | max_load válido | Media por evento en bloque B o ruta C | B/C | No | Ponderada por eventos |
| eventos_carga_valida | Entero | Eventos | max_load válido | Conteo por bloque B o ruta C | B/C | No | Cobertura de carga |
| demanda_media, demanda_mediana, demanda_desviacion | Real | Ascensos por bloque | passenger_demand | Media, mediana y desviación muestral por ruta | C | No para el bloque supervisado | Desviación ausente con menos de dos bloques |
| demanda_cv | Real | Razón | Demanda por ruta | Desviación dividida por media positiva | C | No para el bloque supervisado | Ausente si media cero o desviación indefinida |
| media_07, media_11, media_17, media_21, media_laboral, media_fin_semana | Real | Ascensos por bloque | passenger_demand | Media por ruta y categoría temporal | C | No para el bloque supervisado | Ausente sin cobertura |
| indice_07, indice_11, indice_17, indice_21, indice_laboral, indice_fin_semana | Real | Razón | Medias por grupo y ruta | Media por categoría dividida por media positiva de ruta | C | No para el bloque supervisado | Puede depender de composición horaria y cobertura |
| bloques_observados, bloques_07, bloques_11, bloques_17, bloques_21, bloques_laboral, bloques_fin_semana | Entero | Bloques | Claves observadas | Conteo por ruta o por categoría temporal | C | No | Cero significa falta de cobertura |
| elegible_clustering, motivo_cobertura | Booleano / texto | Indicador | Perfil y cobertura | Reglas fijas; texto con criterios incumplidos | C | No | Motivo vacío si elegible |
| periodo_bandit | Texto | Categoría | fecha_apc | Primeras 20 fechas o últimas cuatro | B | Metadato de partición | La evaluación queda reservada |
| bloques_calibracion, elegible_bandit | Entero / booleano | Bloques e indicador | Bloques de calibración | Total por ruta y regla de elegibilidad | B | Disponibles tras calibración | No se calculan usando evaluación |
| fila_csv | Entero | Línea | Posición original | Índice base uno más cabecera | E | Auditoría | Requiere el CSV original |
| route_id, current_route_id, headsign_route | Entero categórico | Código | Campos APC originales | Copiados | E | Auditoría | Ruta fija, del viaje y alternativa respectivamente |
| fecha_servicio | Datetime | Día | transit_date_time | Fecha operativa a medianoche | E | Auditoría | Puede diferir de la fecha APC |
| ons, offs, max_load | Entero | Pasajeros | Campos APC originales | Copiados sin corregir para trazabilidad | E | No | Ascensos, descensos y carga del evento |
| motivos | Texto | Categorías | Máscaras de exclusión | Motivos concatenados | E | Auditoría | Una fila puede tener varios motivos |

## Campos originales fuera de los modelos

Las tablas agregadas solo toman conteos y carga válidos, la ruta del viaje y el calendario derivado de APC. Los campos crudos duplicados, el identificador de programación, los otros identificadores, las coordenadas, los códigos de calidad y los tiempos y distancias quedan como datos fuente o de auditoría. Los metadatos y la lista explícita de predictores supervisados se documentan en el JSON de la fase. [Diccionario APC](https://data.texas.gov/dataset/APC-Raw-July-2021-December-2021/im6q-3pc9).

