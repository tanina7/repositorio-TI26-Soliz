# Fase 8 · CapMetro Analytics

## Objetivo y arquitectura

La aplicación local facilita la exposición de los tres enfoques mediante seis secciones que consumen los artefactos persistidos. `app.py` gestiona navegación y errores. `dashboard/loaders.py` resuelve rutas con pathlib y almacena CSV y JSON en caché de datos, y el pipeline confiable en caché de recursos. `dashboard/components.py` concentra formatos, gráficas y paginación. Cada sección vive en `dashboard/views/`. Streamlit 1.68.0 y Plotly 6.5.2 se fijaron en requirements. Se preservaron los requisitos anteriores.

El tema usa violeta oscuro, violeta, azul y rosa suave con fondos claros y tarjetas blancas. Los componentes nativos de Streamlit permiten mantener navegación lateral y controles sin CSS dependiente de selectores internos. Plotly sirve para exploración y los PNG experimentales se leen desde disco. El servidor solo escucha en la interfaz local y la configuración desactiva la telemetría de uso.

| Sección | Funcionalidad |
| --- | --- |
| Inicio | Indicadores de trazabilidad, demanda observada y resultados separados de cada enfoque |
| Dataset | Cinco pestañas, filtros por mes, fecha, hora, ruta y tipo de día, paginación y CSV de las selecciones. Los gráficos normalizan por bloques observados y distinguen eventos de ascensos |
| Predicción | Consulta real del pipeline con ruta, hora, día y mes. Muestra soporte, avisos, ejemplos históricos, residuos e importancia |
| Clustering | Integrantes, perfil, vecinos, corte interactivo, estabilidad y rutas excluidas. Explorar un corte conserva las asignaciones definitivas |
| Bandits | Lectura de evaluación congelada y simulación de calibración con sus propios parámetros, acciones, recompensas y exportación en memoria |
| Comparación | Paneles separados, matriz conceptual, conclusiones y filtros sobre los 279 registros de métricas |

Se reutilizan `supervised.estimar_ascensos`, `hierarchical.consultar_ruta`, `hierarchical.explorar_corte`, `bandit.consulta_politica`, `bandit.Configuracion` y `bandit.demostracion`. La simulación mantiene su generador y su historial en `st.session_state`, por sesión. Los cambios de parámetros bloquean el avance hasta iniciar otra simulación. El modo exposición limita detalles secundarios sin alterar los resultados ni desactivar consultas.

## Ejecución en Windows

Desde la raíz, instala las dependencias en el entorno virtual del proyecto y ejecuta:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

Abre la dirección local que muestre Streamlit, normalmente `http://127.0.0.1:8501`. Con el entorno activado también funciona `python -m streamlit run app.py`. Tras la instalación no se requieren servicios externos. Usa los artefactos locales de confianza para las consultas Joblib. La terminal registra el detalle de errores, mientras que la interfaz muestra mensajes breves.

## Limitaciones

El periodo corresponde a una muestra discontinua de 2021 con cuatro horas observadas y códigos provisionales. El agrupamiento tiene sensibilidad a las fechas y no ofrece un predictor para rutas nuevas. La simulación usa capacidades, costos y recompensas normalizados. UCB empató con la política histórica en cuatro escenarios de diciembre. La aplicación reúne tres demostraciones independientes. El informe, la presentación y los cuadernos siguen siendo las evidencias académicas principales.

## Validación visual

La suite aprobó 28 pruebas, incluidas cinco de dashboard. AppTest verificó navegación, modo exposición, filtros vacíos, predicción, consulta y corte de clustering, y el ciclo de simulación hasta su terminación y reinicio. Se reprodujo también el manejo de archivos ausentes. `pip check` confirmó la compatibilidad de las dependencias y Git verificó la integridad de los datos, notebooks y artefactos experimentales anteriores.

Se inició el servidor local en Windows y se abrieron las seis secciones en Microsoft Edge a 1366 × 768 y 1920 × 1080. La prueba bloqueó solicitudes externas y comprobó que cada sección cargara sin desbordamiento horizontal de página. Las capturas se tomaron a 1920 × 1080.

| Capturas reales | Capturas reales |
| --- | --- |
| [Inicio](capturas_dashboard/01_inicio.png) | [Dataset](capturas_dashboard/02_dataset.png) |
| [Predicción](capturas_dashboard/03_prediccion.png) | [Clustering](capturas_dashboard/04_clustering.png) |
| [Bandits](capturas_dashboard/05_bandits.png) | [Comparación](capturas_dashboard/06_comparacion.png) |

[Recorrido de demostración](guia_demostracion_dashboard.md) · [Plan previo](plan_dashboard.md) · [Cuaderno integral](../../notebooks/06_model_comparison.ipynb)
