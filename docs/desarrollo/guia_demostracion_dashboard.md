# Guía de demostración del dashboard

1. Abre una terminal en la raíz y ejecuta `.\.venv\Scripts\python.exe -m streamlit run app.py`. En el navegador abre la URL local de la terminal. Activa **Modo exposición** desde la barra lateral si estás proyectando.
2. En **Inicio**, compara el número de ascensos originales con los admitidos y señala que las tarjetas corresponden a pruebas distintas.
3. En **Dataset y análisis exploratorio**, usa la pestaña de análisis y selecciona julio y ruta 300. Después combina julio con una fecha de diciembre para comprobar que aparece un mensaje de cobertura ausente. Limpia los filtros y prueba descargar un CSV de la selección.
4. En **Predicción de demanda**, elige ruta 300, 07:00, miércoles y diciembre. Pulsa **Estimar demanda** y lee los avisos de cobertura. Consulta un ejemplo histórico aparte y explica por qué la media ruta–hora conserva el mejor resultado de diciembre.
5. En **Clustering de rutas**, consulta la ruta 17, lee su perfil y compara los vecinos. En **Explorar corte**, mueve la altura y muestra cómo cambian las pertenencias exploratorias. La tabla definitiva conserva los grupos 38 y 1.
6. En **Simulación Multi-Armed Bandits**, compara UCB con la política fija en los resultados experimentales. Cambia a **Simulación interactiva**, selecciona UCB, semilla 42 y 12 rondas. Pulsa **Iniciar nueva simulación**, avanza una ronda y muestra la asignación, recompensa y estimación. Completa las rondas. Reinicia y prueba flota cero, confirmando el parámetro para el nuevo escenario.
7. En **Comparación y conclusiones**, filtra por enfoque y conjunto. Justifica por qué las unidades de MAE, silueta y recompensa no se combinan en una puntuación.
8. Cierra recordando que los datos son históricos y discontinuos, que los costos son simulados y que la aplicación no valida una integración operativa.

Para pruebas manuales en pantalla de 1366 × 768 y 1920 × 1080, comprueba que no haya desplazamiento horizontal de página, que las etiquetas sean legibles, que las advertencias se vean al cambiar de modo y que la simulación conserve su historial entre interacciones.
