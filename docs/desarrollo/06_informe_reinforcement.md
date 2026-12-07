# Fase 6 · Multi-Armed Bandits para asignar vehículos

## Objetivo y alcance

Comparar alternativas de asignación de vehículos adicionales con un entorno interactivo de decisiones repetidas. Se usan ascensos históricos de CapMetro como aproximación de demanda para los escenarios. Los costos, las capacidades de servicio y los vehículos adicionales son simulados, sin equivalencia monetaria u operativa validada.

## Fundamentos y simulador

Un agente Bandit estima el valor esperado \(q_*(a)=\mathbb E[R\mid A=a]\) de cada brazo a partir de las recompensas que observa después de elegirlo. La media muestral se actualiza con \(Q_n(a)=Q_{n-1}(a)+(r-Q_{n-1}(a))/n\). Por ejemplo, dos recompensas ficticias de 2 y 6 dan una media de 4, que baja a 3 al observar una tercera de 1. Epsilon-Greedy explora con probabilidad \(\epsilon\) y elige entre máximos el resto del tiempo. Si hay \(K\) brazos y \(G\) es el conjunto de máximos, \(\pi(a)=\epsilon/K+(1-\epsilon)\mathbf1[a\in G]/|G|\). UCB visita todos los brazos antes de usar \(Q_t(a)+c\sqrt{\log(t+1)/N_t(a)}\), donde \(c\) se expresa en unidades de recompensa.

El entorno expone antes de actuar la ronda y la cantidad de brazos. Demanda, atención y costos se calculan después del paso. El agente aprende únicamente con la recompensa de su propia acción. Su estado interno son los conteos y estimaciones por brazo y el generador aleatorio. El estado interno del agente no es un estado de transición de un proceso de decisión de Markov. Aquí la acción no cambia el siguiente escenario, a diferencia de problemas secuenciales tratados con Q-Learning. El episodio termina tras 240 rondas. La recompensa acumulada suma \(r_t(A_t)\) y el regret resta ese valor a la recompensa del mejor brazo fijo retrospectivo o a la suma de los mejores brazos por escenario. La referencia dinámica usa información perfecta.

## Datos, rutas y alternativas

Se verificaron **1.153 bloques**, **971** en las 20 fechas de calibración y **182** en las cuatro fechas posteriores de evaluación. Las **39 rutas elegibles** se reprodujeron con calibración. Para seleccionar rutas se usaron solo las primeras 16 fechas: mínimo de 12 bloques y dos por hora y tipo de día, cobertura simultánea completa, y los niveles bajo, central y alto de demanda media dentro del conjunto que cumple. Las cuatro fechas restantes de calibración se reservaron para elegir hiperparámetros.

| Ruta | Ascensos medios por bloque en calibración | Capacidad base simulada |
| --- | ---: | ---: |
| 217 | 11,25 | 7,875 |
| 310 | 43,30 | 34,875 |
| 300 | 255,50 | 198,375 |

La capacidad base es el 75 % de la mediana de las primeras 16 fechas. Los ascensos, la fecha, el horario, el tipo de día, la carga válida y la cobertura son datos observados. La carga se conserva para auditoría. El escenario principal usa hasta dos vehículos, cada uno con **30 ascensos adicionales de capacidad efectiva por bloque**, y costo de **8 unidades normalizadas**. Las diez alternativas, ordenadas como (217, 310, 300), son (0,0,0), (0,0,1), (0,0,2), (0,1,0), (0,1,1), (0,2,0), (1,0,0), (1,0,1), (1,1,0) y (2,0,0). Las distribuciones permiten concentrar o repartir vehículos. El diseño de elegir una sola ruta habría ocultado las asignaciones compartidas. Se mantienen solo escenarios con cobertura simultánea de las tres rutas y se contabilizan los incompletos sin imputar ceros.

Si \(T_i=\min(D_i,B_i)\) es la atención base, \(E_i=\min(D_i-T_i,30a_i)\) es la atención adicional, \(F_i=D_i-T_i-E_i\) el faltante y \(O_i=30a_i-E_i\) la capacidad adicional ociosa. La recompensa es \(R=\sum_i(0,5E_i-0,5F_i-8a_i-0,2O_i)\). Atender una unidad aporta 0,5 y evita 0,5 de penalización. Su efecto total es un solo beneficio marginal de 1 más un término base constante por escenario. El costo y la ociosidad desincentivan enviar vehículos para demanda ya cubierta. La capacidad efectiva del bloque no representa asientos físicos, y los faltantes simulados no miden pasajeros reales que quedaron sin servicio.

## Entrenamiento, selección y congelación

Se usaron las semillas 100 a 119, con 240 rondas por episodio. Cada semilla remuestrea bloques simultáneos, con reposición y un flujo aleatorio independiente para los brazos. Se realizaron 20 episodios por candidato y estrategia. Se compararon \(\epsilon\) de 0,01, 0,05, 0,10 y 0,20, y \(c\) de 5, 15, 30 y 60. El orden de selección fue mayor recompensa de explotación congelada en cuatro fechas internas, mayor demanda adicional y menor parámetro. Se eligieron **epsilon = 0,10** (recompensa interna −28,17) y **UCB c = 30** (−26,58, empatado con 60). Con las 20 fechas de calibración se ajustaron nuevamente las estrategias y se congeló el brazo recomendado por cada semilla. La fija histórica eligió por media contrafactual de calibración **dos vehículos a la ruta 300**. El commit 8ab7bd2 guarda la política antes de abrir diciembre.

| Estrategia | Recompensa por ronda, primeras 40 | Últimas 40 | Acumulada por episodio |
| --- | ---: | ---: | ---: |
| Epsilon-Greedy | −40,08 | −29,83 | −7.867,20 |
| UCB | −42,08 | −28,23 | −7.863,21 |

UCB recomendó el brazo de dos vehículos a la ruta 300 en las 20 semillas. Epsilon-Greedy lo recomendó en 17. Las rondas reutilizan fechas, de modo que su cantidad no equivale a nuevas observaciones históricas.

## Evaluación congelada en diciembre

Las fechas **5, 19, 22 y 28 de diciembre de 2021** tuvieron demanda observada simultánea para las tres rutas. Todas las estrategias se compararon sobre los mismos cuatro escenarios por semilla. Las aprendidas y la histórica mantuvieron su brazo. La aleatoria escogió uniformemente y el oráculo conoció el resultado de cada brazo en cada escenario. El oráculo es una referencia de evaluación que no se puede aplicar de la misma forma en operación. Las cantidades acumuladas de la tabla se promedian entre semillas.

| Estrategia | Recompensa media | Acumulada | Adicional atendida | Sin atender | Cobertura | Ociosa | Costo | Regret fijo | Regret dinámico | DE de recompensa media |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aleatoria | −45,68 | −182,73 | 33,46 | 258,29 | 75,66 % | 131,54 | 44,00 | 68,85 | 124,85 | 8,29 |
| Fija histórica | −28,47 | −113,88 | 120,00 | 171,75 | 83,81 % | 120,00 | 64,00 | 0,00 | 56,00 | 0,00 |
| Epsilon-Greedy | −29,62 | −118,46 | 111,51 | 180,24 | 83,01 % | 116,49 | 60,80 | 4,59 | 60,59 | 3,47 |
| UCB | −28,47 | −113,88 | 120,00 | 171,75 | 83,81 % | 120,00 | 64,00 | 0,00 | 56,00 | 0,00 |
| Oráculo | −14,47 | −57,88 | 120,00 | 171,75 | 83,81 % | 0,00 | 32,00 | −56,00 | 0,00 | 0,00 |

La demanda simulada sumó **1.061 ascensos**. UCB empató con la fija histórica y Epsilon-Greedy quedó ligeramente por debajo. El oráculo cubrió los mismos ascensos que UCB usando cuatro vehículos acumulados frente a ocho, efecto de conocer cada escenario. El regret fijo negativo del oráculo es posible porque cambia de acción y puede superar al mejor brazo fijo. La desviación entre semillas corresponde al algoritmo ejecutado sobre las mismas fechas. Cuatro fechas y los supuestos simulados limitan cualquier conclusión operativa.

## Sensibilidad

Sobre calibración, se probaron flotas de 1 y 3, capacidades de 20 y 45, costos de 4 y 16 y penalizaciones por faltante de 0,25 y 1. Cada variante reentrenó los agentes desde cero. En la fija histórica, la recompensa media cambió de **−37,45 a −23,33** al pasar de uno a tres vehículos, de **−39,05 a −15,33** al cambiar de 20 a 45 ascensos adicionales por vehículo, y de **−18,46 a −42,46** al subir el costo de 4 a 16. La penalización altera la escala de recompensa, por lo que las comparaciones entre supuestos también requieren mirar cobertura y demanda. UCB empató con la histórica en varias variantes y quedó por debajo en otras. El resultado depende de las reglas del simulador.

## Demostración local y continuidad

Desde la raíz, con el kernel de .venv, usar:

~~~python
from pathlib import Path
from bandit import Configuracion, consulta_politica, demostracion

raiz = Path(".")
print(consulta_politica(raiz)["rutas"])
print(consulta_politica(raiz)["acciones"])
sesion = demostracion(raiz, estrategia="epsilon", semilla=42, rondas=12)
paso = next(sesion)
print(paso["asignacion"], paso["recompensa"], paso["q"], paso["asignacion_recomendada"])
# Cada next(sesion) avanza una ronda.
alternativa = demostracion(raiz, "ucb", parametro=30, config=Configuracion(flota=1))
print(next(alternativa))
~~~

El módulo permite ejecutar y comparar estrategias sobre la misma semilla, e inspeccionar el estado interno. La demostración usa exclusivamente calibración y reinicia las estimaciones. Los resultados definitivos se pueden consultar en JSON y CSV sin recalibrar.

El cuaderno se ejecutó desde la raíz y desde `notebooks/` con kernels limpios. Las 21 exportaciones coincidieron byte a byte. Pasaron cinco pruebas de Bandits y catorce de las fases anteriores. Se verificaron las políticas congeladas, la integridad de las entradas y los 12 PNG a 300 DPI.

El árbol y el clustering sirven de contexto, sin alimentar la política. Una futura integración debe medir el efecto de integrar pronósticos, controlar la fuga temporal y reconstruir cualquier segmentación usada para calibrar solo con datos anteriores a la evaluación. La comparación integral debe mantener separadas las métricas de regresión, agrupación y simulación. El futuro dashboard puede reutilizar el generador de pasos y mostrar los resultados congelados junto a las simulaciones que el usuario configure.

[Cuaderno](../../notebooks/05_reinforcement_learning.ipynb) · [Resumen](../../outputs/metrics/reinforcement_summary.json) · [Política congelada](../../outputs/models/bandit_policy.json) · [Gráficos](../../outputs/figures/reinforcement/)

## Referencias

- Sutton, R. S., & Barto, A. G. (2018). *Reinforcement learning: An introduction* (2.ª ed.). MIT Press. [Ficha editorial](https://mitpress.mit.edu/9780262039246/reinforcement-learning/).
- Lattimore, T., & Szepesvári, C. (2020). *Bandit algorithms*. Cambridge University Press. [Ficha editorial](https://www.cambridge.org/core/books/bandit-algorithms/8E39FD004E6CE036680F90DD0C6F09FC).
