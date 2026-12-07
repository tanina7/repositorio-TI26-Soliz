# Predicción de demanda de transporte público

Proyecto final de Machine Learning (LI22), escenario 10. Tanina Magdiel Soliz Quispe, Ingeniería en Sistemas Informáticos, Universidad del Valle (Univalle).

La demanda de pasajeros varía entre rutas y horarios. El proyecto estudia esa variación para estimar la demanda, identificar rutas con patrones similares y evaluar alternativas de asignación de vehículos en una simulación.

## Objetivos

**Objetivo general.** Analizar la demanda de transporte público con registros históricos de Capital Metro y evaluar cómo los perfiles de demanda pueden orientar la asignación de vehículos.

- Estimar pasajeros por ruta y horario a partir de registros históricos y variables temporales con un árbol de decisión para regresión (`DecisionTreeRegressor`).
- Agrupar rutas con perfiles de demanda similares mediante clustering jerárquico (`AgglomerativeClustering` y SciPy) y representar sus similitudes con un dendrograma.
- Comparar asignaciones de vehículos en un entorno simulado que considere demanda, capacidad y costos operativos mediante Multi-Armed Bandits, con Epsilon-Greedy como estrategia inicial.

## Datos

La muestra local contiene 61.668 registros de conteo automático de pasajeros, 47 columnas y 24 fechas de observación APC repartidas entre julio y diciembre de 2021. Incluye conteos de ascensos, descensos y carga, además de códigos de ruta, marcas temporales y mediciones operativas. La cobertura temporal es discontinua, el método de selección de las fechas de la muestra no está documentado y hay diferencias entre la fecha APC y la fecha de servicio. Los resultados tendrán que interpretarse dentro de esa cobertura. [Fuente de Capital Metro](https://data.texas.gov/dataset/APC-Raw-July-2021-December-2021/im6q-3pc9) · [Validación del CSV](docs/desarrollo/validacion_dataset.md) · [Condiciones de uso de CapMetro](https://www.capmetro.org/developertools).

## Estructura

| Ruta | Contenido |
| --- | --- |
| `data/raw/` | Muestra CSV original |
| `data/processed/` | Tablas supervisadas, perfiles de rutas, datos Bandit y exclusiones |
| `notebooks/` | Seis cuadernos de trabajo, del análisis exploratorio a la comparación |
| `docs/referencias/` | Guía oficial del proyecto |
| `docs/desarrollo/` | Validación inicial y registro de decisiones |
| `outputs/figures/`, `outputs/metrics/` | Gráficos e indicadores del EDA y del preprocesamiento |
| `outputs/models/` | Modelos de fases posteriores |
| `tests/` | Pruebas de aceptación de las exportaciones |
| `AGENTS.md`, `requirements.txt` | Reglas de trabajo y dependencias |

## Ejecución local

Instala Python 3.13, Git y las extensiones Python y Jupyter de VS Code. Desde la raíz del proyecto, ejecuta en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si el entorno ya existe, usa su intérprete directamente. En VS Code, abre la carpeta del repositorio y luego `notebooks/01_EDA.ipynb`. En **Seleccionar kernel → Entornos de Python**, elige el intérprete `.venv\Scripts\python.exe`. También puedes abrir Jupyter en el navegador local:

```powershell
.\.venv\Scripts\python.exe -m notebook
```

En Linux o macOS, el intérprete equivalente es `.venv/bin/python`.

## Estado

Fase 4. Aprendizaje supervisado completado. El árbol de regresión elige hiperparámetros con validación cronológica y deja diciembre para la evaluación final. En prueba obtuvo un MAE de 17,13 ascensos por bloque. La media histórica por ruta y hora obtuvo 16,15.

[Cuaderno EDA](notebooks/01_EDA.ipynb) · [Informe EDA](docs/desarrollo/02_informe_eda.md) · [Indicadores JSON](outputs/metrics/eda_summary.json) · [Gráficos](outputs/figures/eda/)

[Cuaderno de preprocesamiento](notebooks/02_preprocessing.ipynb) · [Informe](docs/desarrollo/03_informe_preprocessing.md) · [Diccionario](docs/desarrollo/diccionario_datos_procesados.md) · [Indicadores](outputs/metrics/preprocessing_summary.json)

[Cuaderno supervisado](notebooks/03_supervised_model.ipynb) · [Informe y demostración local](docs/desarrollo/04_informe_supervised.md) · [Métricas](outputs/metrics/supervised_summary.json) · [Gráficos](outputs/figures/supervised/)

Para reproducir la Fase 4, ejecuta el cuaderno supervisado con el kernel de `.venv`. Para verificar las exportaciones desde la raíz, ejecuta `.\.venv\Scripts\python.exe -m unittest discover -s tests`. El informe incluye una demostración que usa el pipeline guardado sin volver a ajustar el modelo.

Fase 5. Clustering jerárquico completado. El enlace promedio agrupó 39 rutas en una partición de 38 y 1, con silueta 0,3901. El cuaderno documenta la sensibilidad a variaciones de características y fechas. Usa el kernel de `.venv` para ejecutar el cuaderno o consultar los resultados persistidos mediante la demostración del informe.

[Cuaderno de clustering](notebooks/04_unsupervised_model.ipynb) · [Informe y demostración](docs/desarrollo/05_informe_unsupervised.md) · [Métricas](outputs/metrics/unsupervised_summary.json) · [Gráficos](outputs/figures/unsupervised/)

Fase 6. Multi-Armed Bandits completado. El simulador asigna vehículos adicionales entre tres rutas. Las políticas se congelaron antes de evaluar las cuatro fechas de diciembre. UCB empató con la media histórica de recompensas por alternativa y Epsilon-Greedy quedó ligeramente por debajo.

[Cuaderno de Bandits](notebooks/05_reinforcement_learning.ipynb) · [Informe y demostración](docs/desarrollo/06_informe_reinforcement.md) · [Métricas](outputs/metrics/reinforcement_summary.json) · [Gráficos](outputs/figures/reinforcement/)

Fase 7. Comparación integral completada. Los seis cuadernos están implementados y ejecutados. El cuaderno integral lee las exportaciones de las fases anteriores y mantiene separadas las métricas de pronóstico, agrupamiento y simulación.

[Cuaderno integral](notebooks/06_model_comparison.ipynb) · [Informe](docs/desarrollo/07_informe_comparison.md) · [Métricas integradas](outputs/metrics/integrated_results.csv) · [Plan del dashboard](docs/desarrollo/plan_dashboard.md) · [Evidencias de defensa](docs/desarrollo/evidencias_exposicion.md)

Fase 8. **CapMetro Analytics** reúne seis vistas interactivas, consultas de los modelos persistidos y una simulación de calibración por sesión.

Desde la raíz del proyecto, instala las dependencias y abre Streamlit:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abre `http://127.0.0.1:8501` o la URL local de la terminal. Con el entorno activado también puedes usar `python -m streamlit run app.py`. [Informe del dashboard](docs/desarrollo/08_informe_dashboard.md) · [Guía de demostración](docs/desarrollo/guia_demostracion_dashboard.md)

En Windows también puedes abrir [iniciar_dashboard.bat](iniciar_dashboard.bat) con doble clic. El acceso directo busca Streamlit en `.venv` y abre el servidor en localhost. Para detenerlo, pulsa **Ctrl+C** en la terminal que inició Streamlit. Para volver a abrirlo, ejecuta el mismo comando o inicia el archivo de nuevo.

Fase 9. Validación técnica y ajustes para la exposición completados. Consulta la [matriz LI22](docs/desarrollo/09_matriz_cumplimiento.md), el [informe de validación](docs/desarrollo/09_informe_validacion.md), el [inventario de evidencias](docs/desarrollo/inventario_evidencias_finales.md) y la [estructura del informe final](docs/desarrollo/estructura_informe_final.md).

La redacción y maquetación de los documentos finales queda pendiente de autorización.

