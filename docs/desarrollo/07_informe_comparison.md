# Fase 7 · Comparación integral e interpretación

## Objetivo y trazabilidad

El proyecto estudia cuántos ascensos se observan, qué rutas comparten patrones y cómo se comportan distintas asignaciones en un simulador. El cuaderno integral coteja las tablas de comparación con los JSON, recalcula errores desde las predicciones persistidas y concilia los resultados Bandit con las rondas exportadas. Las cifras siguientes coinciden con sus fuentes a la precisión mostrada.

Se verificaron **61.668 eventos**, **47 columnas** y **67.277 ascensos** originales. Se admitieron **59.910 eventos y 63.934 ascensos**, y se apartaron **1.758 eventos con 3.343 ascensos**. La agregación produjo **1.153 bloques**, **67 códigos de ruta provisionales**, **24 fechas APC** y cuatro horas (07, 11, 17 y 21). Cada fecha aporta un solo bloque horario. El proceso se ilustra en las figuras de [flujo](../../outputs/figures/comparison/01_flujo_proyecto.png) y [conservación](../../outputs/figures/comparison/02_conservacion.png).

| Enfoque | Representación y cobertura | Pregunta y salida | Función objetivo y evaluación |
| --- | --- | --- | --- |
| Supervisado | 1.153 × 11 bloques ruta–fecha–hora. 828 de entrenamiento, 143 de validación y 182 de prueba | Estimar ascensos observados por bloque mediante una regla auditable | Reducción ponderada de error cuadrático. MAE, MSE, RMSE y R² con fechas reservadas |
| Clustering | 67 × 28 perfiles, 39 elegibles | Identificar perfiles de rutas similares y describir jerarquías | Distancia euclidiana, enlace y corte. Índices internos y estabilidad por ARI |
| Bandit | 1.153 × 13 bloques. 971 × 13 de calibración y 182 × 13 de evaluación. Tres rutas simultáneas en 20 y 4 escenarios respectivos | Comparar decisiones de asignación y recompensa simulada | Recompensa esperada por brazo. Atención, costo, ociosidad y regret |

El árbol necesita ascensos etiquetados y predictores previos al bloque. El clustering necesita perfiles comparables con cobertura suficiente y ausencia explícita. El Bandit exige un entorno con acciones válidas y recompensas auditables. Las métricas responden preguntas distintas y se interpretan en su contexto.

## Supervisado

| Modelo, diciembre | MAE | MSE | RMSE | R² |
| --- | ---: | ---: | ---: | ---: |
| Media global | 49,48 | 4.607,79 | 67,88 | −0,01 |
| Media por ruta | 20,27 | 1.334,24 | 36,53 | 0,71 |
| Media por ruta y hora | **16,15** | **770,48** | **27,76** | **0,83** |
| Árbol definitivo | 17,13 | 1.204,44 | 34,71 | 0,74 |

El árbol inicial obtuvo MAE **0,00** en entrenamiento y **23,99** en validación, señal de sobreajuste. La selección cronológica eligió mínimo 5 para dividir, 1 por hoja, profundidad libre y alfa cero. El ajuste seleccionado obtuvo **5,69** y **23,13** respectivamente. El árbol definitivo usó entrenamiento y validación para reajustarse antes de evaluar diciembre. La media ruta–hora reduce varianza al usar directamente dos predictores fuertes en una muestra escasa. En diciembre obtuvo mejor resultado aun cuando el árbol seleccionado había logrado menor MAE en validación.

La ruta y la hora concentran **79,51 %** y **12,95 %** de importancia por impureza. Los bloques bajos y altos tuvieron residuos medios de **−3,73** y **−34,41**, indicativos de sobreestimación neta. Algunos picos individuales se subestimaron. Hay solo cuatro fechas de prueba y diciembre y miércoles estaban ausentes del ajuste. [Métricas](../../outputs/metrics/supervised_model_comparison.csv) · [Errores](../../outputs/metrics/supervised_errors_by_group.csv) · [Informe de Fase 4](04_informe_supervised.md)

## No supervisado

Se compararon **28 configuraciones**. El enlace **Average** obtuvo dos grupos de **38 y 1** con silueta **0,3901**, Davies–Bouldin **0,4366**, Calinski–Harabasz **4,2337** y cofenética **0,8132**. El corte a **4,8804** aísla a la ruta **17** con cobertura completa. Su mayor media ocurre a las 11:00 y alcanza 83,50 ascensos. Las otras 38 rutas muestran mayor media conjunta a las 17:00 (82,61), pero incluyen perfiles heterogéneos.

Ward con cinco grupos fue la mejor alternativa sin unitarios por silueta (**0,2755**). Los enlaces comparan cercanía entre pares o, en Ward, incremento de dispersión intragrupo. Mantener la misma tabla reproduce las asignaciones. Al retirar una fecha, la partición coincidió en solo **8 de 24** repeticiones, y al cambiar características la concordancia varió notablemente. Las 28 rutas excluidas carecían de cobertura o perfiles suficientes según los criterios de elegibilidad. PCA muestra aproximadamente **59,91 %** de la varianza en dos componentes y se usa solo como apoyo visual. [Configuraciones](../../outputs/metrics/unsupervised_model_comparison.csv) · [Estabilidad](../../outputs/metrics/clustering_stability.csv) · [Informe de Fase 5](05_informe_unsupervised.md)

## Refuerzo

Las rutas **217, 310 y 300** se seleccionaron con calibración. Hubo **10 alternativas**, hasta dos vehículos y capacidad efectiva simulada de **30 ascensos adicionales por vehículo**. Se usaron **20 semillas** y **240 rondas**. En calibración se eligieron epsilon **0,10** y UCB **30**. UCB recomendó dos vehículos a la ruta 300 en 20 episodios y Epsilon-Greedy en 17. La recompensa de entrenamiento de UCB mejoró de **−42,08** a **−28,23** entre las primeras y últimas 40 rondas.

| Estrategia, cuatro escenarios de diciembre | Recompensa media | Atención adicional | Cobertura | Costo | Ociosidad | Regret fijo | Regret dinámico |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aleatoria | −45,68 | 33,46 | 75,66 % | 44,00 | 131,54 | 68,85 | 124,85 |
| Fija histórica | −28,47 | 120,00 | 83,81 % | 64,00 | 120,00 | 0,00 | 56,00 |
| Epsilon-Greedy | −29,62 | 111,51 | 83,01 % | 60,80 | 116,49 | 4,59 | 60,59 |
| UCB | −28,47 | 120,00 | 83,81 % | 64,00 | 120,00 | 0,00 | 56,00 |
| Oráculo | −14,47 | 120,00 | 83,81 % | 32,00 | 0,00 | −56,00 | 0,00 |

Costo, ociosidad, atención y regrets se acumulan por semilla y luego se promedian. La fija histórica empató a UCB. El oráculo tiene información perfecta y por ello obtiene la misma atención con menor costo y ociosidad simulados. Su regret fijo puede ser negativo porque cambia de brazo; el dinámico compara con el mejor por escenario. El nivel negativo de recompensa también contiene penalizaciones y costos, por lo que la mejora se juzga respecto de una referencia común. Capacidad, flota y costos modificaron sustancialmente las recompensas. Los ascensos son observaciones históricas usadas como aproximación de demanda. La capacidad, costos y atención pendiente son construcciones del simulador. [Comparación Bandit](../../outputs/metrics/bandit_strategy_comparison.csv) · [Sensibilidad](../../outputs/metrics/bandit_sensitivity.csv) · [Informe de Fase 6](06_informe_reinforcement.md)

## Conclusiones, límites y continuidad

El árbol es una referencia interpretable, aunque en prueba conviene considerar la media histórica ruta–hora como punto de comparación fuerte. El clustering encuentra un caso singular y su fragilidad ante fechas y características limita la extrapolación. Los Bandits aprenden una preferencia útil frente al azar, con resultados similares a una política simple y sensibles al diseño del simulador. En conjunto, los tres enfoques ofrecen evidencia metodológica sobre la muestra de 2021. La muestra tiene fechas discontinuas, completitud desconocida, códigos históricos sin validación comercial completa y ausencia de capacidades y costos oficiales. Estos resultados no validan demanda actual ni ahorros de una red operativa.

La integración actual es conceptual. Una integración funcional futura podría alimentar decisiones con un pronóstico previo al bloque y perfiles recalculados sin fechas de evaluación. Para demostrar valor incremental se necesitan comparaciones con reglas simples y una prueba posterior común. Se recomienda recopilar datos continuos, validar rutas con GTFS histórico, incorporar meteorología, feriados y eventos observados y conseguir capacidades y costos comprobables antes de explorar regresores alternativos, estabilidad fuera de la muestra y Bandits contextuales.

[Cuaderno integral](../../notebooks/06_model_comparison.ipynb) · [JSON por enfoque](../../outputs/metrics/model_comparison_summary.json) · [CSV integrado](../../outputs/metrics/integrated_results.csv) · [Plan del dashboard](plan_dashboard.md) · [Evidencias de defensa](evidencias_exposicion.md)
