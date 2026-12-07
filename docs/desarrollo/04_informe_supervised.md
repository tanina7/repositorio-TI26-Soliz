# Fase 4 · Árbol de regresión para la demanda de CapMetro

## Objetivo y fundamentos

Se estima el total de ascensos registrados por ruta y bloque de una hora. La unidad corresponde a un bloque observado de la muestra de 2021. Una misma persona puede registrar varios ascensos. Los datos no incluyen demanda insatisfecha ni observaciones continuas de los seis meses.

El aprendizaje supervisado ajusta una regla a pares de predictores y valores observados. Un árbol de clasificación produce categorías y uno de regresión produce un valor numérico. La raíz contiene el conjunto de ajuste. Cada nodo interno compara una variable con un umbral y dirige los casos a uno de dos hijos. Una hoja devuelve la media de sus respuestas. Las divisiones son recursivas y maximizan la reducción local de impureza.

Para un nodo \(t\) con \(n_t\) observaciones, \(\bar y_t=\sum_{i\in t} y_i/n_t\) e \(I(t)=\sum_{i\in t}(y_i-\bar y_t)^2/n_t\). El criterio **squared_error** selecciona el corte que reduce más la impureza ponderada de los hijos. La ganancia local es \(I(t)-(n_L I(L)+n_R I(R))/n_t\). La complejidad de costo es \(R_\alpha(T)=\sum_{t\in\mathrm{hojas}}(n_t/N)I(t)+\alpha|\mathrm{hojas}(T)|\). Una mayor penalización puede podar hojas. La profundidad y los tamaños mínimos también regulan el crecimiento. El árbol permite auditar decisiones e interacciones, aunque puede memorizar observaciones, producir saltos y generalizar mal con pocas fechas. [Documentación de árboles](https://scikit-learn.org/stable/modules/tree.html)

Ejemplo ficticio. Si las demandas 2, 4, 10 y 12 llegan a la raíz, la media es 7 y la impureza es 17. Una división en pares [2,4] y [10,12] produce medias de 3 y 11, con impureza ponderada 1 y ganancia 16.

## Datos y protocolo

Se verificaron las 61.668 filas originales, 47 columnas, 59.910 eventos admitidos y 63.934 ascensos agregados en 1.153 bloques, 67 códigos provisionales y 24 fechas APC. El cuaderno preserva las particiones de la Fase 3:

| Conjunto | Filas | Fechas APC | Cobertura horaria |
| --- | ---: | ---: | --- |
| Entrenamiento | 828 | 17 | 07, 11, 17, 21 |
| Validación | 143 | 3 | 11, 17, 21 |
| Ajuste final | 971 | 20 | 07, 11, 17, 21 |
| Prueba | 182 | 4 | 07, 11, 17, 21 |

Prueba se reservó para el 5, 19, 22 y 28 de diciembre. Las fechas completas constan en el JSON. Los códigos de ruta de validación y prueba se observaron en entrenamiento. Diciembre y el miércoles quedaron fuera tanto del entrenamiento inicial como del ajuste final.

El objetivo es **passenger_demand**. Los predictores, todos disponibles al inicio del bloque, son:

| Predictor | Representación |
| --- | --- |
| ruta | Identificador categórico |
| dia_semana | Categoría de 0 (lunes) a 6 (domingo) |
| hora | Entero ordenado, limitado a las cuatro horas muestreadas |
| mes | Entero ordenado, de julio a diciembre |
| fin_semana | Indicador binario derivado del día de la semana |

Se usa ColumnTransformer con OneHotEncoder(handle_unknown="ignore") para ruta y día. Hora, mes y fin de semana pasan sin estandarización. El árbol puede dividir usando el orden original, y el día de la semana y fin de semana aportan información relacionada. Se excluyen del modelo la demanda del bloque, descensos, carga, cantidad de eventos, distancias, duraciones y datos futuros. Los rezagos se omitieron porque solo hay un horario observado por fecha, con días discontinuos.

## Líneas base y selección

Las referencias son media global, media por ruta y media ruta–hora. Para ruta–hora se exigen dos observaciones. El respaldo usa primero la media de la ruta y luego la global. Inicialmente todo ajuste usa entrenamiento. El árbol inicial usa semilla 42, criterio cuadrático, profundidad libre, mínimo 2 para dividir, mínimo 1 por hoja y alfa 0.

Se compararon 240 combinaciones no redundantes de profundidad máxima (3, 5, 7, 10, 15 y libre), mínimo por división (2, 5, 10 y 20), mínimo por hoja (1, 3, 5 y 10) y alfa (0, 0,1, 1 y 10). El orden de selección fue MAE de validación, RMSE, profundidad, hojas y nodos. La configuración congelada fue **profundidad libre, mínimo 5 por división, mínimo 1 por hoja y alfa 0**. Se registró en el commit e9870f5 antes de cargar prueba. Un diagnóstico expansivo de tres cortes de entrenamiento dio MAE de **14,01**, **21,40** y **15,73**. La validación principal tiene tres fechas y carece de bloques de las 07:00.

| Modelo | MAE entrenamiento | RMSE entrenamiento | MAE validación | RMSE validación |
| --- | ---: | ---: | ---: | ---: |
| Media global | 51,86 | 73,72 | 52,99 | 83,54 |
| Media por ruta | 17,77 | 32,24 | 30,87 | 52,79 |
| Media ruta–hora | 10,32 | 18,10 | 23,59 | 44,61 |
| Árbol inicial | 0,00 | 0,00 | 23,99 | 44,12 |
| Árbol seleccionado | 5,69 | 10,50 | 23,13 | 41,32 |

El error cero del árbol inicial y su brecha frente a validación indican sobreajuste. Su profundidad, nodos y hojas fueron **67 / 1.573 / 787**. El candidato seleccionado redujo el tamaño a **66 / 691 / 346**. Tras reajustar la configuración congelada sobre los 971 bloques, el árbol definitivo quedó en **66 / 803 / 402**.

## Evaluación de prueba

| Modelo | MAE | MSE | RMSE | R² |
| --- | ---: | ---: | ---: | ---: |
| Media global | 49,48 | 4.607,79 | 67,88 | −0,01 |
| Media por ruta | 20,27 | 1.334,24 | 36,53 | 0,71 |
| Media ruta–hora | **16,15** | **770,48** | **27,76** | **0,83** |
| Árbol definitivo | 17,13 | 1.204,44 | 34,71 | 0,74 |

MAE promedia \(|y-\hat y|\), MSE promedia \((y-\hat y)^2\) y RMSE es la raíz del MSE. MAE y RMSE están en ascensos. El MSE, en ascensos al cuadrado, penaliza especialmente errores grandes. \(R^2=1-\sum(y-\hat y)^2/\sum(y-\bar y)^2\) puede ser negativo si el error cuadrático supera el de la media del conjunto evaluado. Los ceros hacen inadecuado MAPE como comparación principal.

El árbol redujo el MAE **65,38 %** frente a la media global y **15,46 %** frente a la media por ruta. Frente a ruta–hora presentó **6,07 % más MAE** y **25,03 % más RMSE**. La referencia ruta–hora obtuvo el mejor resultado en este corte. La selección del árbol se conservó tal como quedó en validación.

## Errores e interpretación

El residuo se define como observado menos predicho. Para los grupos bajo y alto se usaron cuartiles del ajuste (11 y 69 ascensos). En los 58 bloques bajos, el residuo medio fue **−3,73**. En los 36 altos fue **−34,41** y el MAE **47,82**, con sobreestimación neta en ambos grupos. Algunos picos individuales sí se subestimaron. El 28 de diciembre a las 07:00 registró el mayor MAE por fecha, **25,49** en 56 bloques. Los miércoles dieron **19,65** de MAE en 54 bloques frente a **16,07** en 128 bloques con día conocido. Día, fecha y hora quedan entrelazados por el diseño de la muestra y estas diferencias son descriptivas.

| Predictor | Importancia por impureza | Aumento medio de MAE al permutar |
| --- | ---: | ---: |
| Ruta | 79,51 % | 52,45 |
| Hora | 12,95 % | 6,59 |
| Día de semana | 2,89 % | 0,59 |
| Mes | 1,11 % | 0,00 |
| Fin de semana | 3,55 % | 0,46 |

La importancia por impureza puede favorecer variables con muchos cortes y la permutación puede repartir efectos de variables relacionadas. El mes es constante en prueba, por lo que permutarlo allí no aporta información sobre su importancia fuera de diciembre. Estos resultados no implican causalidad.

Ejemplos reales. En la ruta 300, el 28 de diciembre a las 07:00, el árbol siguió la rama de ruta 300, hora ≤ 19, día distinto de domingo y día martes hasta la hoja 798. Predijo **390,5** frente a **171** ascensos, con residuo **−219,5**. Para la ruta 111, el miércoles 22 a las 17:00, descartó otras rutas en las ramas iniciales y llegó a la hoja 234 al identificar la ruta 111. Observó y estimó **0**. Ambos casos tienen cero bloques de ajuste con la misma combinación exacta. El cuaderno conserva los recorridos completos.

## Uso local y siguientes fases

El modelo guardado reproduce las predicciones exportadas. Desde la raíz, con la misma versión de dependencias, se puede cargar y consultar sin internet y sin ajuste:

~~~python
from joblib import load
from supervised import estimar_ascensos

modelo = load("outputs/models/decision_tree_pipeline.joblib")
estimar_ascensos(modelo, ruta=300, hora=7, dia_semana=2, mes=12)
~~~

Carga archivos joblib únicamente de fuentes confiables. La demostración valida entradas y advierte sobre combinaciones con soporte bajo. Su alcance es la muestra de 2021.

Se ejecutó el cuaderno completo con kernels limpios desde la raíz y desde `notebooks/`. La segunda ejecución reprodujo los hashes de las exportaciones de métricas y del modelo. Pasaron cinco pruebas supervisadas y cuatro de preprocesamiento. Los diez PNG se verificaron a 300 DPI.

La cobertura limitada impide validar cualquier hora del día o extrapolar a demanda actual. Para la Fase 5, usar los perfiles elegibles de la Fase 3, mantener explícita la cobertura y estudiar redundancia entre índices horarios y por tipo de día antes de estandarizar y agrupar. La comparación supervisada debe conservar la media ruta–hora como referencia fuerte.

[Cuaderno ejecutado](../../notebooks/03_supervised_model.ipynb) · [Métricas](../../outputs/metrics/supervised_summary.json) · [Figuras](../../outputs/figures/supervised/) · [Reglas completas](../../outputs/models/decision_tree_rules.txt)

## Referencias

- Breiman, L., Friedman, J. H., Olshen, R. A., & Stone, C. J. (1984). *Classification and regression trees*. Wadsworth. [Ficha bibliográfica](https://dblp.org/rec/books/wa/BreimanFOS84.html) · [Edición en el catálogo de Routledge](https://www.routledge.com/Classification-and-Regression-Trees/Breiman-Friedman-Stone-Olshen/p/book/9780412048418/).
- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning: With applications in R* (2.ª ed.). Springer. [DOI](https://doi.org/10.1007/978-1-0716-1418-1).
- Géron, A. (2023). *Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow* (3.ª ed.). O’Reilly Media. Se usa el año de copyright de la edición, cuya primera publicación se registró en octubre de 2022. [Página editorial de créditos](https://www.oreilly.com/library/view/hands-on-machine-learning/9781098125967/copyright-page01.html).
