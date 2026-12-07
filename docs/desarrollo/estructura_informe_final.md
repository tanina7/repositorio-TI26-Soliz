# Estructura propuesta del informe final

Esta propuesta sigue las secciones 5 y 6 de LI22. La fecha de portada se completa al elaborar la entrega definitiva.

| Apartado | Contenido y evidencia prevista |
| --- | --- |
| Portada e índice | Universidad del Valle, Ingeniería en Sistemas Informáticos, Tanina Magdiel Soliz Quispe, escenario 10, nombre del dataset y fecha de entrega. Numerar al maquetar |
| Introducción, problema y objetivos | Demanda de transporte público y tres enfoques complementarios. [README](../../README.md) y [flujo](../../outputs/figures/comparison/01_flujo_proyecto.png) |
| Dataset | CapMetro APC, fuente, dimensiones, tipos y cobertura. [Validación](validacion_dataset.md) y [diccionario](diccionario_datos_procesados.md) |
| EDA | Calidad, demanda por hora y ruta, distribuciones y correlaciones. [Informe EDA](02_informe_eda.md) y [gráficos](../../outputs/figures/eda/) |
| Preprocesamiento | Reglas, conservación, particiones, cobertura y fuga. [Informe](03_informe_preprocessing.md) y [balance](../../outputs/figures/comparison/02_conservacion.png) |
| Fundamentos | Impureza y poda, distancia euclidiana y silueta, actualización incremental/epsilon/UCB. [Cuadernos](../../notebooks/) |
| Árbol de decisión | Pipeline, hiperparámetros, cortes cronológicos, métricas y residuos. [Informe](04_informe_supervised.md) y [resultados](../../outputs/metrics/supervised_model_comparison.csv) |
| Clustering | Escalado, métodos, dendrograma, perfiles, estabilidad y exclusiones. [Informe](05_informe_unsupervised.md) y [dendrograma](../../outputs/figures/unsupervised/07_dendrograma_definitivo.png) |
| Bandits | Entorno, observación, estado interno, acciones, recompensa, terminación, episodios, sensibilidad y evaluación. [Informe](06_informe_reinforcement.md) y [curvas](../../outputs/figures/reinforcement/04_recompensa_acumulada.png) |
| Comparación | Resultados por enfoque y líneas base. [Informe integral](07_informe_comparison.md) y [CSV integrado](../../outputs/metrics/integrated_results.csv) |
| Dashboard | Complemento de consulta y demostración. [Guía](guia_demostracion_dashboard.md) y [capturas](capturas_dashboard/) |
| Limitaciones, conclusiones y recomendaciones | 24 fechas, códigos provisionales, sensibilidad y costos simulados; mejorar datos y evaluación prospectiva. [Comparación](07_informe_comparison.md) |
| Referencias | Consolidar APA, conservar enlaces editoriales y evitar duplicar ISLR. |

## Inventario bibliográfico

Hay **seis libros distintos** identificados en las referencias editoriales previas: Breiman et al. (1984), *Classification and Regression Trees*; James et al. (2021), *An Introduction to Statistical Learning*; Géron (2023, copyright de la 3.ª edición), *Hands-On Machine Learning*; Kaufman y Rousseeuw (1990), *Finding Groups in Data*; Sutton y Barto (2018), *Reinforcement Learning: An Introduction*; y Lattimore y Szepesvári (2020), *Bandit Algorithms*. Las fichas, ediciones y enlaces están en los [informes supervisado](04_informe_supervised.md), [no supervisado](05_informe_unsupervised.md) y [de refuerzo](06_informe_reinforcement.md). La guía exige un mínimo de tres libros en el PDF final.
