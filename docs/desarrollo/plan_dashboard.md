# Plan del dashboard local

El dashboard propuesto presentará resultados persistidos y ofrecerá consultas reproducibles. La interfaz incorporará un indicador visible del modo: **resultado experimental** o **simulación nueva de calibración**. Cargar los artefactos desde la raíz del proyecto y conservar las dependencias de `requirements.txt`. Streamlit será una dependencia nueva a seleccionar y fijar durante la implementación. Los PNG son recursos locales. Joblib solo se carga desde este repositorio de confianza con las versiones usadas al generar el modelo.

| Sección | Inventario y esquema principal | Filtros, acciones y advertencias |
| --- | --- | --- |
| Inicio | `outputs/metrics/model_comparison_summary.json` con trazabilidad, fuentes, resultados por enfoque | Selección de sección. Indicar periodo 2021 y que cada enfoque tiene su propio objetivo |
| Dataset, EDA y preprocesamiento | `eda_summary.json`, `preprocessing_summary.json`, `data/processed/supervised_dataset.csv` con ruta, fecha, hora, objetivo y eventos | Mes, fecha, hora, ruta y tipo de día. Diferenciar cobertura, registros y ascensos. Preservar ausencia de combinaciones |
| Árbol | `outputs/models/decision_tree_pipeline.joblib`, `supervised_model_comparison.csv` (conjunto, modelo, métricas) y `supervised_test_predictions.csv` (ruta, fecha, hora, real, predicha y errores) | Ruta conocida, hora 7/11/17/21, día 0–6 y mes 7–12. Mostrar soporte histórico, categorías ausentes y error. Contexto de 2021 |
| Clustering | `clustering_assignments.csv` (ruta, estado, grupo, motivo y cobertura), `cluster_profiles.csv` (grupo, medias, integrantes), `clustering_profiles.csv` de datos y escalador/enlace de `outputs/models/` | Ruta elegible, vecinos y altura de corte. Mostrar excluidas y motivos. Los cortes exploratorios quedan aparte del agrupamiento definitivo |
| Bandits | `outputs/models/bandit_policy.json`, `bandit_strategy_comparison.csv`, `bandit_learning_curves.csv` y `bandit_evaluation_results.csv` (semilla, ronda o fecha, brazo y componentes) | Elegir estrategia, semilla y rondas; permitir capacidad, flota, costos y penalizaciones con controles válidos. Comenzar un agente nuevo tras cambiar parámetros. No usar diciembre en la demostración |
| Comparación | `integrated_results.csv` con enfoque, algoritmo, métrica, valor, unidad, contexto, conjunto y fuente | Filtrar por enfoque, contexto y conjunto. Paneles separados, con unidades originales y enlaces a fuentes |

Los CSV y JSON de métricas de la tabla se encuentran en `outputs/metrics/`. El dataset por ruta de clustering se encuentra en `data/processed/`. Los resultados estáticos de Bandit son los de diciembre y no se sobrescriben al simular.

## Funciones verificadas en el repositorio

- `supervised.estimar_ascensos(modelo, ruta, hora, dia_semana, mes)`. Cargar el pipeline con `joblib.load`; la función devuelve estimación, indicador de fin de semana, soporte, avisos y alcance.
- `hierarchical.consultar_ruta(raiz, ruta, vecinos=5)`. Carga los artefactos y devuelve grupo, integrantes, perfil horario y vecinos. `hierarchical.explorar_corte(raiz, altura)` aplica un corte exploratorio con el enlace persistido.
- `bandit.consulta_politica(raiz)`. Consulta las políticas, parámetros y rutas persistidos. `bandit.demostracion(raiz, estrategia="epsilon", parametro=None, config=None, semilla=42, rondas=20)` genera pasos de calibración para estrategias epsilon, UCB o aleatoria. Las referencias fija y oráculo se muestran desde la evaluación persistida.
- `bandit.Configuracion(flota=2, capacidad=30, costo=8, beneficio=0.5, penal_faltante=0.5, penal_ociosa=0.2)`. Validar flota de 0 a 4, capacidad positiva y parámetros finitos no negativos. Para parámetros simulados nuevos, solicitar explícitamente el coeficiente de exploración.

Proponer almacenamiento en caché de lecturas y modelos de solo consulta. Guardar en el estado de sesión las configuraciones y pasos de una demostración. Reiniciar la sesión de demostración al cambiar sus parámetros. La interfaz deberá manejar archivos ausentes, incompatibilidad de versiones y rutas inválidas, además de distinguir las cuatro horas estudiadas de una cobertura continua.
