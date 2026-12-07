"""Comparación separada por enfoque y métricas filtrables."""
import pandas as pd
import streamlit as st

from dashboard.components import encabezado, formato, imagen, paginar
from dashboard.loaders import metrica, tabla


def mostrar(exposicion,icono):
    encabezado("Comparación y conclusiones","Pronosticar, describir perfiles y evaluar decisiones son tareas complementarias.",icono)
    resumen=metrica("model_comparison_summary")
    arbol=next(x for x in resumen["supervisado"]["metricas"] if x["modelo"]=="arbol_final")
    ucb=next(x for x in resumen["bandit"]["metricas"] if x["estrategia"]=="ucb")
    clu=resumen["clustering"]["seleccion"]
    paneles=[
        ("Árbol de regresión","Ascensos por ruta y hora",f"MAE {formato(arbol['MAE'],2)}","Reglas auditables. La media ruta–hora ganó en prueba."),
        ("Clustering jerárquico","Índices horarios y demanda media",f"Silueta {formato(clu['silhouette'],4)}","Detecta un perfil singular. Sensible a fechas y variables."),
        ("Bandits","Escenarios simultáneos y recompensa",f"UCB {formato(ucb['recompensa_media'],2)}","UCB empató con la fija histórica bajo los supuestos simulados.")]
    for col,(titulo,entrada,resultado,limite) in zip(st.columns(3),paneles):
        with col.container(border=True):
            st.subheader(titulo)
            st.caption(entrada)
            st.markdown(f"**{resultado}**")
            st.write(limite)
    st.warning("Las métricas tienen escalas diferentes. Los tres modelos se evaluaron de forma independiente y la aplicación no combina sus salidas para tomar decisiones.")
    with st.expander("Objetivos, entradas, salidas y parámetros",expanded=not exposicion):
        matriz=pd.DataFrame([
            ["Pronóstico","Calendario y ruta","Ascensos por bloque","MAE, RMSE y R²"],
            ["Agrupamiento","Perfil por ruta","Grupos y dendrograma","Silueta y estabilidad"],
            ["Asignación simulada","Demanda y recompensa","Acciones y cobertura","Recompensa y regret"],
        ],columns=["Objetivo","Entrada","Salida","Evaluación"])
        st.dataframe(matriz,hide_index=True,width="stretch")
        arbol_cfg=resumen["supervisado"]["seleccion"]
        bandit_cfg=resumen["bandit"]["politica"]["hiperparametros"]
        parametros=pd.DataFrame([
            ("Árbol","Profundidad máxima",str(arbol_cfg["max_depth"] or "Sin límite"),"Límite de niveles del árbol"),
            ("Árbol","Mínimo para dividir",str(arbol_cfg["min_samples_split"]),"Observaciones necesarias para intentar un corte"),
            ("Árbol","Mínimo por hoja",str(arbol_cfg["min_samples_leaf"]),"Observaciones mínimas después de dividir"),
            ("Clustering","Enlace y grupos",f"{clu['metodo']} · {clu['k']}","Distancia entre grupos y corte elegido"),
            ("Bandits","Epsilon",formato(bandit_cfg["epsilon"],2),"Probabilidad de explorar aleatoriamente"),
            ("Bandits","Coeficiente UCB",str(bandit_cfg["ucb"]),"Peso del término de exploración"),
        ],columns=["Enfoque","Parámetro","Valor","Interpretación"])
        st.dataframe(parametros,hide_index=True,width="stretch")
        if not exposicion:
            with st.expander("Configuración técnica en JSON"):
                st.json({"Árbol":arbol_cfg,"Clustering":clu,"Bandits":bandit_cfg})
    datos=tabla("integrated_results")
    st.subheader(f"Resultados integrados · {len(datos)} métricas")
    for col,campo in zip(st.columns(4),["enfoque","algoritmo","contexto","conjunto"]):
        elegida=col.selectbox(campo.title(),sorted(datos[campo].unique()),index=None,placeholder="Todos",key=f"comparacion_{campo}")
        if elegida is not None:
            datos=datos.loc[datos[campo].eq(elegida)]
    paginar(datos,"metricas_integradas",exposicion)
    st.subheader("Trabajo futuro")
    st.write("Ampliar la cobertura, contrastar rutas con GTFS histórico y obtener capacidades y costos verificables. Cualquier integración futura requiere una evaluación temporal independiente.")
    imagen("comparison/01_flujo_proyecto.png","Flujo del proyecto")
