# Inventario de evidencias finales

Capturas reales de CapMetro Analytics en Microsoft Edge a 1920 × 1080. La revisión también se realizó a 1366 × 768. Los códigos de ruta son provisionales y la demanda corresponde a observaciones de 2021.

| Archivo | Resultado visible y fuente | Uso recomendado |
| --- | --- | --- |
| [01_inicio.png](capturas_dashboard/01_inicio.png) | Indicadores de alcance desde model_comparison_summary.json y demanda desde eda_summary.json | Abrir la presentación |
| [02_dataset.png](capturas_dashboard/02_dataset.png) | Vista paginada y controles del CSV original, con 61.668 eventos | Explicar la unidad de observación |
| [03_prediccion.png](capturas_dashboard/03_prediccion.png) | Consulta del árbol persistido para ruta 300, 07:00, lunes de julio, con aviso de cobertura | Distinguir una estimación nueva de la evaluación histórica |
| [04_clustering.png](capturas_dashboard/04_clustering.png) | Consulta de ruta 17, perfil horario y grupo unitario desde las asignaciones persistidas | Ilustrar similitud y cobertura |
| [05_bandits.png](capturas_dashboard/05_bandits.png) | Primera ronda de Epsilon-Greedy, semilla 42, configuración base, con observaciones de calibración | Mostrar la ejecución paso a paso |
| [06_comparacion.png](capturas_dashboard/06_comparacion.png) | Métricas independientes y parámetros desde las exportaciones integradas | Sintetizar fortalezas y limitaciones |
| [07_exploratorio.png](capturas_dashboard/07_exploratorio.png) | Media de demanda y cobertura de bloques de supervisado | Explicar denominadores y diferencias por ruta y hora |
| [08_dendrograma.png](capturas_dashboard/08_dendrograma.png) | Altura exploratoria sobre la matriz de enlace persistida | Mostrar cómo cambia el corte |
| [09_modo_exposicion.png](capturas_dashboard/09_modo_exposicion.png) | Inicio en modo exposición, con los mismos indicadores y menos detalles | Recomendar el modo para proyectar |

Para cifras y diseños de impresión, priorizar las figuras originales a 300 DPI y sus tablas:

| Evidencia | Fuente numérica | Uso |
| --- | --- | --- |
| [Balance](../../outputs/figures/comparison/02_conservacion.png) | [Preprocesamiento](../../outputs/metrics/preprocessing_summary.json) | Efecto de la limpieza y exclusiones |
| [Árbol vs. referencias](../../outputs/figures/supervised/01_comparacion_prueba.png) | [Tabla](../../outputs/metrics/supervised_model_comparison.csv) | Mostrar que ruta–hora obtuvo menor MAE |
| [Silueta por enlace](../../outputs/figures/unsupervised/05_comparacion_silueta.png) y [dendrograma](../../outputs/figures/unsupervised/07_dendrograma_definitivo.png) | [Comparación](../../outputs/metrics/unsupervised_model_comparison.csv) y [estabilidad](../../outputs/metrics/clustering_stability.csv) | Justificar el corte y discutir la sensibilidad |
| [Recompensas](../../outputs/figures/reinforcement/04_recompensa_acumulada.png) y [comparación](../../outputs/figures/reinforcement/08_evaluacion.png) | [Curvas](../../outputs/metrics/bandit_learning_curves.csv) y [tabla](../../outputs/metrics/bandit_strategy_comparison.csv) | Exponer aprendizaje y empate entre UCB y la fija histórica |

El [recorrido de defensa](evidencias_exposicion.md) incluye parámetros exactos de las demostraciones.
