# Fase 5 · Clustering jerárquico de rutas de CapMetro

## Objetivo y datos

Detectar patrones de demanda entre rutas con cobertura suficiente. El archivo tiene **67 rutas y 28 columnas**. Se confirmaron **39 rutas elegibles y 28 excluidas**, con al menos 12 bloques, dos por cada una de las cuatro horas, dos por tipo de día y variables completas para las elegibles. Se reconstruyeron los indicadores de demanda desde los 1.153 bloques para cotejar el CSV. Las rutas excluidas conservan su estado y motivo. Las claves son códigos provisionales sin verificación histórica comercial completa.

## Fundamentos y preparación

El agrupamiento aglomerativo fusiona perfiles sin etiquetas desde grupos de una sola observación. La alternativa divisiva parte de un grupo general. La matriz euclidiana usa \(d(x,y)=\sqrt{\sum_j(x_j-y_j)^2}\) sobre variables \(z=(x-\mu)/\sigma\) estandarizadas con media y desviación poblacionales. Single y complete toman el mínimo y máximo de distancias entre pares, average toma su media, y Ward minimiza el incremento intragrupo \(\Delta SSE=\frac{|A||B|}{|A|+|B|}\|\bar x_A-\bar x_B\|^2\). La altura señala el costo de fusión según el enlace. El dendrograma conserva su orden y permite explorar cortes. La silueta \((b-a)/\max(a,b)\) compara la distancia media de una ruta a su grupo (\(a\)) con la menor distancia media a otro grupo (\(b\)); a los unitarios se les asigna silueta cero. Se usan además Davies–Bouldin (menor es mejor), Calinski–Harabasz (mayor es mejor) y correlación cofenética (fidelidad de la jerarquía a las distancias originales). [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.linkage.html) · [Scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.AgglomerativeClustering.html)

El conjunto principal se fijó antes de comparar enlaces: **demanda media** y **cuatro índices horarios (07, 11, 17 y 21)**. Cada índice es la media de la franja dividida por la media de su ruta. Su promedio ponderado por bloques vale 1 y los pesos pueden diferir por ruta. Se conservaron las cuatro franjas para representar patrones de todo el horario muestreado y se midió el efecto de retirar la última. La media se correlaciona con mediana (**0,996**), desviación (**0,974**) y carga (**0,908**). Se excluyeron del conjunto principal para reducir representación repetida del nivel. Los dos índices de tipo de día correlacionan **−0,990** y también cumplen el promedio ponderado unitario. Se incorporó solo fin de semana en una sensibilidad. El CV se probó como variabilidad relativa. Ruta y campos de cobertura, elegibilidad y calidad permanecen como identificadores o auditoría. La matriz final tiene **39 × 5** valores finitos, media aproximadamente cero y desviación poblacional uno por columna.

## Comparación y elección

Se evaluaron **28 configuraciones** (Ward, complete, average y single, con 2–8 grupos). Se prefiere la mayor silueta y, dentro de 0,03 del máximo, se priorizan menos unitarios, luego mayor silueta, menor Davies–Bouldin, mayor Calinski–Harabasz y menor número de grupos. En las 28 configuraciones, SciPy y Scikit-learn dieron pertenencias equivalentes (ARI = 1). Las etiquetas numéricas pueden cambiar sin que cambien las pertenencias. Empates en alturas podrían producir diferencias entre cortar por número de fusiones y cortar por altura. La partición elegida admite ambos.

| Configuración | Silueta | Davies–Bouldin | Calinski–Harabasz | Tamaños | Correlación cofenética |
| --- | ---: | ---: | ---: | --- | ---: |
| **Average, 2** | **0,3901** | 0,4366 | 4,2337 | 38 y 1 | 0,8132 |
| Ward, 5 | 0,2755 | 1,0762 | 12,2924 | 15, 8, 7, 5 y 4 | 0,5437 |

Average con dos grupos obtuvo la mayor silueta. El mejor candidato sin unitarios fue Ward con cinco grupos y quedó fuera de la tolerancia. El corte definitivo **4,8804** reproduce las pertenencias de average. La estructura dominante es un perfil singular frente a un grupo amplio, cuya heterogeneidad se aprecia en los diagramas de caja.

## Interpretación de grupos

Medias sobre las rutas del grupo, en las unidades originales. La demanda y la desviación se expresan en ascensos por bloque. La carga media representa pasajeros a bordo por evento válido.

| Grupo | Rutas | Demanda media | Media de medianas | Desv. media | 07:00 | 11:00 | 17:00 | 21:00 | Laboral | Fin de semana | Carga | Bloques por ruta |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G1 | 38 | 66,72 | 64,54 | 28,52 | 81,18 | 65,41 | 82,61 | 35,90 | 77,29 | 56,42 | 4,24 | 23,34 |
| G2 | 1 | 50,13 | 54,00 | 29,48 | 62,00 | 83,50 | 43,50 | 11,50 | 58,67 | 41,58 | 3,97 | 24,00 |

**G1.** Rutas 1, 2, 3, 4, 5, 6, 7, 10, 18, 19, 20, 30, 201, 217, 233, 237, 243, 271, 300, 310, 311, 315, 318, 322, 323, 324, 325, 333, 335, 337, 339, 345, 350, 383, 392, 550, 801 y 803. En promedio, los ascensos son mayores a las 17:00 y 07:00, y menores a las 21:00. Las medias de grupo no describen por sí solas a cada ruta.

**G2.** Ruta 17. Presenta el máximo a las 11:00 y una caída hasta 11,50 ascensos a las 21:00. Cubre los 24 bloques, por lo que la asignación unitaria no se explica por falta de fechas. Describe un caso singular de la muestra. No implica que el mismo código quede aislado con otras características o fechas.

La proyección PCA explica **32,28 %** y **27,62 %** en sus dos componentes (59,91 % en conjunto). Sirve para visualizar y puede ocultar diferencias. Las asignaciones se obtuvieron en cinco dimensiones.

## Estabilidad y límites

- A dos grupos y sobre las 39 rutas, cambiar de método produjo ARI entre **−0,026 y 0,063**. Usar tres grupos con average dio **0,649**.
- Usar solo el patrón horario o sustituir media por mediana mantuvo ARI **1,000**. Retirar el índice de las 21:00 produjo **0,636**. Incluir CV, carga o fin de semana, o usar solo nivel y dispersión, dio ARI cercano a cero.
- Al dejar fuera una fecha, se reconstruyeron perfiles, se reaplicó la elegibilidad y se compararon **36 a 39 rutas comunes**. La partición coincidió exactamente en **8 de 24** ejercicios. En los otros 16, el ARI fue cercano a **−0,03**. La mediana fue **−0,026** y el intervalo observado fue **−0,029 a 1,000**.

Las métricas internas describen esta muestra. Los dos grupos son sensibles al método y a las fechas, pese a que la misma tabla reproduce exactamente el agrupamiento. El análisis es descriptivo sobre 24 fechas y cuatro horas, con un bloque por fecha. Una validación de generalización requeriría observaciones futuras suficientes y códigos históricos confirmados.

## Demostración y reproducción

Ejecutar el cuaderno con el kernel local de .venv. También se pueden consultar los resultados persistidos desde la raíz mediante Python, sin conexión ni reajuste. Cargar el escalador joblib solo desde fuentes confiables.

~~~python
from pathlib import Path
from hierarchical import consultar_ruta, explorar_corte

raiz = Path(".")
consulta = consultar_ruta(raiz, ruta=17, vecinos=5)
print(consulta["grupo"], consulta["integrantes"])
print(consulta["perfil_horario"])
print(consulta["vecinos"])
print(explorar_corte(raiz, altura=4.88041387744557)["cantidad_grupos"])
~~~

La consulta se limita a rutas agrupadas. Explorar un corte no altera la tabla definitiva. AgglomerativeClustering no dispone de una asignación predictiva convencional para rutas nuevas.

El cuaderno se ejecutó con kernel limpio y se verificó la coincidencia byte a byte de las 19 exportaciones al repetirlo desde la raíz. Pasaron cinco pruebas de clustering y nueve de las fases anteriores. Se comprobó la integridad de los 12 PNG a 300 DPI, la reproducción de métricas y la conservación de los archivos supervisados.

## Uso en la Fase 6

Los perfiles pueden orientar escenarios de asignación de autobuses y distinguir escalas y horarios observados. Si se usan como entrada al simulador que evalúa diciembre, hay que recalcular la elegibilidad, los perfiles, la estandarización y los grupos exclusivamente sobre calibración, o dejar esta segmentación como descripción retrospectiva. La capacidad, flota y costos serán supuestos explícitos de la simulación.

[Cuaderno](../../notebooks/04_unsupervised_model.ipynb) · [Comparación](../../outputs/metrics/unsupervised_model_comparison.csv) · [Asignaciones](../../outputs/metrics/clustering_assignments.csv) · [Perfiles](../../outputs/metrics/cluster_profiles.csv) · [Estabilidad](../../outputs/metrics/clustering_stability.csv) · [Figuras](../../outputs/figures/unsupervised/)

## Referencias

- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning: With applications in R* (2.ª ed.). Springer. [DOI](https://doi.org/10.1007/978-1-0716-1418-1).
- Kaufman, L., & Rousseeuw, P. J. (1990). *Finding groups in data: An introduction to cluster analysis*. Wiley. [DOI](https://doi.org/10.1002/9780470316801).
- SciPy Developers. (s. f.). *scipy.cluster.hierarchy.linkage*. SciPy Manual. [Documentación](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.linkage.html).
- Scikit-learn Developers. (s. f.). *AgglomerativeClustering*. Scikit-learn User Guide. [Documentación](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.AgglomerativeClustering.html).
