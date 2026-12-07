# Reglas del proyecto

- Trabaja por fases y espera autorización antes de iniciar la siguiente. Consulta la guía docente en `docs/referencias/` y documenta las decisiones y sus motivos en `docs/desarrollo/`.
- Escribe el código, comentarios, explicaciones, gráficos y documentación en español, con las excepciones técnicas para nombres de variables, funciones y librerías.
- Conserva intactos los archivos en `data/raw/`. Guarda los derivados en `data/processed/` y las figuras, métricas y modelos en sus carpetas de `outputs/`. Usa rutas relativas y el entorno virtual local.
- Define la unidad de análisis, el horizonte y las variables disponibles en el momento de la predicción. Excluye variables calculadas con el objetivo o información futura. Calcula rezagos y agregados usando únicamente observaciones previas.
- Divide por fecha antes de ajustar imputadores, codificadores, escaladores o modelos. Ajusta con entrenamiento, valida con fechas posteriores y reserva la prueba final para la evaluación. Mantén juntas las observaciones de una misma fecha al separar conjuntos.
- Fija y registra las semillas de los componentes aleatorios, las versiones, los parámetros y los criterios de evaluación. Distingue resultados observados de supuestos simulados y registra las limitaciones de la muestra.
- Conserva los tres algoritmos asignados al escenario 10. Documenta las métricas pertinentes para cada enfoque y los estados, acciones, recompensas, episodios y terminación de la simulación.
- Protege credenciales y archivos locales. Solicita autorización antes de crear remotos, hacer push o compartir el material. Respeta las condiciones de los datos y acuerda la reserva del dataset con el docente.

## Cierre de cada fase

Durante cada fase, registra commits incrementales en puntos funcionales verificados. Cuando haya selección de hiperparámetros, conserva un punto de control con la configuración elegida antes de evaluar la prueba reservada.

1. Ejecuta las pruebas de aceptación correspondientes.
2. Revisa los archivos modificados y los cambios que se incluirán en Git.
3. Actualiza la documentación de la fase y el estado del proyecto.
4. Crea un commit descriptivo con los cambios verificados de la fase.
5. Informa el hash y el mensaje del commit.
6. Comprueba el estado final con `git status`.
7. Solicita autorización antes de hacer push, salvo que ya exista autorización expresa para esa operación.

