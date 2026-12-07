"""Resumen y resultados principales."""
import pandas as pd
import streamlit as st

from dashboard.components import barras, encabezado, formato, indicadores
from dashboard.loaders import metrica


def mostrar(exposicion, icono):
    encabezado("CapMetro Analytics", "Análisis, predicción y simulación de la demanda de transporte público.", icono)
    resumen = metrica("model_comparison_summary")
    traza = resumen["trazabilidad"]
    indicadores([(etiqueta, formato(traza[campo])) for campo, etiqueta in [
        ("eventos_originales","Eventos originales"), ("columnas_originales","Variables originales"),
        ("ascensos_originales","Ascensos registrados"), ("eventos_admitidos","Eventos admitidos"),
        ("ascensos_admitidos","Ascensos admitidos"), ("bloques","Bloques agregados"),
        ("rutas_provisionales","Códigos de ruta"), ("fechas_apc","Fechas observadas")]])
    st.markdown("El proyecto estudia cuánto varían los ascensos por ruta y horario y cómo esa información puede orientar decisiones simuladas de asignación.")
    st.caption("Fuente: CapMetro APC, julio a diciembre de 2021. Tres algoritmos ejecutados.")
    eda = metrica("eda_summary")["demanda"]
    izquierda, derecha = st.columns(2)
    with izquierda:
        barras(pd.DataFrame(eda["mes"]), "mes", "ascensos", "Ascensos observados por mes", "inicio_mes")
    with derecha:
        barras(pd.DataFrame(eda["hora"]).assign(hora=lambda t:t.hora.map(lambda h:f"{h:02d}:00")),
               "hora", "media", "Ascensos por bloque observado y hora", "inicio_hora")
    arbol = next(x for x in resumen["supervisado"]["metricas"] if x["modelo"]=="arbol_final")
    clu = resumen["clustering"]["seleccion"]
    ucb = next(x for x in resumen["bandit"]["metricas"] if x["estrategia"]=="ucb")
    for col, titulo, descripcion, valores in zip(st.columns(3),
        ["Árbol de regresión","Clustering jerárquico","Multi-Armed Bandits"],
        ["Estima ascensos por bloque. La media ruta–hora ganó en prueba.",
         "Describe similitudes entre rutas. El corte aisló un perfil singular.",
         "Compara asignaciones simuladas. UCB empató con la política fija."],
        [[("MAE",formato(arbol["MAE"],2)),("RMSE",formato(arbol["RMSE"],2)),("R²",formato(arbol["R2"],2))],
         [("Rutas elegibles",sum(len(g["rutas"]) for g in resumen["clustering"]["grupos"])),
          ("Grupos",clu["k"]),("Silueta",formato(clu["silhouette"],4))],
         [("Recompensa UCB",formato(ucb["recompensa_media"],2)),("Cobertura simulada",formato(ucb["cobertura_pct"],2)+" %"),
          ("Ascensos adicionales",formato(ucb["adicional"],2))]]):
        with col.container(border=True):
            st.subheader(titulo)
            st.write(descripcion)
            for etiqueta, valor in valores:
                st.metric(etiqueta, valor)
    rutas = pd.DataFrame(eda["ruta"]).nlargest(8 if exposicion else 12, "media").sort_values("media")
    rutas["ruta"] = rutas.ruta.map(lambda ruta: f"Ruta {ruta}")
    barras(rutas, "media", "ruta", "Rutas con mayor demanda promedio", "inicio_rutas",
           orientation="h", hover_data=["bloques"], labels={"media": "Ascensos por bloque",
           "ruta": "Ruta", "bloques": "Bloques observados"})
