# Evidencias para la exposición y defensa

La sección 7 de la guía docente pide presentar el problema, justificar el dataset, explicar variables y preprocesamiento, demostrar los algoritmos, interpretar resultados y responder preguntas técnicas. La siguiente secuencia vincula cada parte con evidencia ya ejecutada.

| Momento de la defensa | Evidencia a mostrar | Explicación breve |
| --- | --- | --- |
| Problema y dataset | [Flujo completo](../../outputs/figures/comparison/01_flujo_proyecto.png), [conservación](../../outputs/figures/comparison/02_conservacion.png), [validación](validacion_dataset.md) | 61.668 eventos de APC de 2021, 24 fechas y cuatro horas. Justificar el uso de ascensos y el tratamiento de cobertura y códigos |
| Árbol | [Árbol frente a líneas base](../../outputs/figures/supervised/01_comparacion_prueba.png), [primeros niveles](../../outputs/figures/supervised/08_arbol.png), [importancia](../../outputs/figures/supervised/07_importancias.png) | El árbol minimiza impureza mediante cortes, predice la media de hoja y se elige cronológicamente. La media ruta–hora gana en prueba |
| Clustering | [Silueta por enlace](../../outputs/figures/unsupervised/05_comparacion_silueta.png), [dendrograma](../../outputs/figures/unsupervised/07_dendrograma_definitivo.png), [perfiles](../../outputs/figures/unsupervised/10_demanda_horaria.png) | Se estandariza, se fusiona y se corta. Average aísla la ruta 17 con cobertura completa. Retirar fechas muestra fragilidad |
| Bandits | [Asignaciones](../../outputs/figures/reinforcement/02_alternativas.png), [aprendizaje](../../outputs/figures/reinforcement/04_recompensa_acumulada.png), [evaluación](../../outputs/figures/reinforcement/08_evaluacion.png) | El brazo es una distribución de vehículos. UCB empata con la política fija. El oráculo tiene información perfecta y la evaluación usa cuatro fechas |
| Cierre | [Cuaderno integral](../../notebooks/06_model_comparison.ipynb), [informe](07_informe_comparison.md) | Relacionar pronóstico, descripción y asignación. Explicar los límites y qué datos harían falta para validar el uso operacional |

## Fórmulas esenciales

- Árbol: impureza de un nodo = media de `(y − media del nodo)²`. Ganancia = impureza del padre menos la de los hijos ponderada por su proporción. MAE = promedio de `|observado − predicho|`. La poda agrega una penalización por hoja.
- Clustering: distancia euclidiana = raíz de la suma de diferencias cuadradas de valores estandarizados. Average es la media de distancias entre pares de dos grupos. Silueta = `(b − a)/max(a,b)`, donde a mide dispersión interna y b distancia al grupo alternativo más cercano.
- Bandit: media incremental `Q ← Q + (r − Q)/n`. UCB agrega `c × sqrt(log(t+1)/n)`. Recompensa = `0,5 × atención adicional − 0,5 × faltantes − 8 × vehículos − 0,2 × ociosidad`. Regret dinámico = suma de la diferencia frente al mejor brazo de cada escenario.

## Demostraciones sin conexión

1. Cargar `decision_tree_pipeline.joblib` desde la raíz con `joblib.load` y llamar a `estimar_ascensos(modelo, 300, 7, 2, 12)`. Explicar el aviso por combinación escasa y los datos disponibles.
2. Llamar a `consultar_ruta(Path("."), 17)` y a `explorar_corte(Path("."), 4.88041387744557)`. Comparar su perfil y el dendrograma, aclarando que un corte nuevo es exploratorio.
3. Crear `sesion = demostracion(Path("."), estrategia="ucb", semilla=42, rondas=12)` y ejecutar `next(sesion)` varias veces. Mostrar el brazo, la recompensa y la estimación actualizada. Indicar que se usan escenarios de calibración.

## Preguntas previsibles

- **¿Por qué usar ascensos y no pasajeros únicos?** El contador registra eventos de subida y una persona puede viajar varias veces.
- **¿Por qué ganó la media ruta–hora?** Captura directamente los predictores dominantes con poca varianza. La prueba tiene pocas fechas y una composición distinta a entrenamiento.
- **¿Qué significa aislar la ruta 17?** Su perfil se distingue en el corte elegido. El resultado cambia con fechas y características.
- **¿Por qué la recompensa puede ser negativa si el agente aprende?** Incluso la mejor acción incurre en costo y puede dejar demanda pendiente. La mejora es relativa a alternativas en los mismos escenarios.
- **¿La propuesta demuestra ahorro real?** Se verificó una simulación con supuestos y datos de 2021. Para estimar impacto operativo se requieren capacidad, costos y demanda verificables, además de una evaluación independiente.
- **¿Cómo se evitaría fuga al integrar los modelos?** Usar solo pronósticos y perfiles disponibles antes de actuar; fijar políticas en calibración y reservar fechas posteriores para prueba.
