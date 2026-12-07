# Fase 9 · Validación integral y preparación de entrega

## Objetivo y alcance

Verificar el repositorio técnico de CapMetro Analytics, su aplicación local y las evidencias de los tres enfoques antes de redactar los PDF. La revisión toma como base la guía LI22 y conserva las salidas experimentales publicadas.

## Interfaz y ejecución

La barra lateral ahora tiene fondo violeta oscuro, texto claro, iconos y selección visible. El tema oficial de Streamlit establece contraste y barra de herramientas mínima. Se agregó fondo blanco a los indicadores con un único selector de estilo. Inicio ordena rutas como categorías en un gráfico horizontal con cobertura. Dataset muestra meses en español, permite limpiar filtros y conserva los nombres técnicos en tablas y CSV. Predicción separa el resultado solicitado de la evaluación histórica y muestra R². Clustering presenta los integrantes en tablas y distingue el corte exploratorio. Bandits destaca los indicadores principales, sus unidades y la referencia oráculo. Comparación explica parámetros en tabla y conserva el JSON técnico en un desplegable. Modo exposición conserva controles y resultados desfavorables.

El iniciador de Windows valida el intérprete y Streamlit antes de abrir la aplicación. Ejecuta `.\.venv\Scripts\python.exe -m streamlit run app.py` desde la raíz o abre [iniciar_dashboard.bat](../../iniciar_dashboard.bat). Detén el servidor con **Ctrl+C** y vuelve a ejecutar el mismo comando para reiniciar.

## Validación metodológica

| Enfoque | Comprobación |
| --- | --- |
| Árbol | Fechas disjuntas y ordenadas, predictores disponibles antes del bloque, selección congelada antes de diciembre y reproducción de predicciones y MAE/MSE/RMSE/R². La referencia ruta–hora sigue siendo mejor en prueba. |
| Clustering | 39 perfiles elegibles, características sin códigos de ruta, escalador persistido, equivalencia de particiones y enlace, métricas internas y estabilidad limitada. Las 28 rutas excluidas mantienen motivo y carecen de asignación. |
| Bandits | Rutas, capacidades y políticas se decidieron con calibración. Las acciones respetan flota y la recompensa se concilia en pruebas controladas. Las políticas conservan sus brazos de calibración frente a los mismos cuatro escenarios de diciembre. Costos y capacidades son supuestos. |

Las conclusiones se limitan a la cobertura APC y al simulador. Los valores persistidos del árbol, clustering y Bandit se conservaron. El CSV crudo y los archivos previos de `data/` y `outputs/` conservan los bytes publicados.

## Reproducción, pruebas y dependencias

Se creó un entorno limpio temporal dentro de la carpeta ignorada `.venv`, separado del intérprete habitual de la estudiante. Windows 11 (compilación 26200), Python 3.13.3, Streamlit 1.68.0, Plotly 6.5.2 y pytest 9.0.2. Se instaló `requirements.txt` y pytest como herramienta de validación. Las versiones de Pandas, NumPy, SciPy, Scikit-learn y Joblib siguen fijadas en requirements. El entorno existente se conservó.

| Comprobación | Resultado |
| --- | --- |
| `pip check` e importaciones de dependencias | PASS |
| `python -m pytest -q` en entorno limpio | PASS · 28 pruebas y 37 subpruebas |
| Seis notebooks válidos y ejecutados en copia aislada | PASS |
| Reproducción de exportaciones después de los ajustes | PASS · 92 archivos idénticos |
| Inicio real de Streamlit, navegación y revisión en 1366 × 768 y 1920 × 1080 | PASS |
| Arranque de Windows mediante `iniciar_dashboard.bat` en puerto local de prueba | PASS |
| Predicción, consulta y corte, simulación, descargas y modo exposición con solicitudes externas bloqueadas | PASS |
| Historial, archivos ignorados, fuentes sin rutas locales absolutas y análisis de patrones de credenciales | PASS |

**Correcciones reproducibles.** El primer archivo de copia dependía de `core.autocrlf` y convirtió LF a CRLF. El blob Git del CSV seguía siendo idéntico al original. Se repitió la extracción preservando bytes y se agregó `.gitattributes` para que futuros checkouts y archivos mantengan `data/` y `outputs/`. La ejecución inicial reprodujo 91 de 92 artefactos. La única diferencia fue la memoria estimada en el EDA (29.216.265 bytes con cadenas Python, 24.176.334 con PyArrow, incorporado como dependencia de Streamlit). Se fijó el almacenamiento de cadenas Python en la lectura EDA y se verificó la coincidencia sin reemplazar el JSON publicado.

Se observaron y actualizaron [nueve capturas reales](capturas_dashboard/), con navegación, predicción ejecutada, consulta, corte y simulación en marcha. La app funciona con recursos locales. La suite verificó, además, filtros vacíos, reinicio, preservación de asignaciones y manejo de archivos ausentes. No se requirió cambiar versiones de modelos ni el framework.

## Cumplimiento, seguridad y pendientes

La [matriz LI22](09_matriz_cumplimiento.md) registra 22 requisitos cumplidos, cuatro parciales, cuatro pendientes y uno que no aplica. Quedan por formalizar la reserva ante el docente, la incorporación de bibliografía al PDF, la completitud de los PDF obligatorios y la entrega académica. Las pruebas de Git no encontraron patrones de credenciales, entornos versionados ni temporales reconocidos. El archivo de mayor tamaño es el CSV original de 18,22 MiB, que puede publicarse en Git ordinario. CapMetro permite redistribuir los datos del portal conforme a su licencia. [Condiciones de CapMetro](https://www.capmetro.org/developertools) · [Límites de GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

El repositorio está técnicamente preparado para elaborar los documentos finales. Los PDF, la entrega al docente y la defensa oral siguen pendientes. Véanse la [estructura propuesta](estructura_informe_final.md), el [inventario visual](inventario_evidencias_finales.md), las [evidencias de exposición](evidencias_exposicion.md) y el [resumen verificable](../../outputs/metrics/validation_summary.json).
