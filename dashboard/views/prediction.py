"""Predicción interactiva con el pipeline persistido."""
import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components import DIAS, MESES, barras, encabezado, formato, grafico, imagen, indicadores
from dashboard.loaders import metrica, modelo_arbol, tabla
from supervised import estimar_ascensos


def mostrar(exposicion, icono):
    encabezado("Predicción de demanda","Estima ascensos para un bloque de una hora con el árbol entrenado.",icono)
    modelo = modelo_arbol()
    rutas = sorted(modelo.cobertura_demostracion_["rutas"])
    with st.form("prediccion"):
        a,b,c,d = st.columns(4)
        ruta=a.selectbox("Ruta",rutas,index=rutas.index(300))
        hora=b.selectbox("Horario",[7,11,17,21],format_func=lambda h:f"{h:02d}:00")
        dia=c.selectbox("Día de la semana",range(7),format_func=DIAS.__getitem__)
        mes=d.selectbox("Mes",list(MESES),format_func=MESES.__getitem__)
        enviar=st.form_submit_button("Estimar demanda",type="primary")
    if enviar:
        try:
            st.session_state["prediccion_resultado"] = (ruta,hora,estimar_ascensos(modelo,ruta,hora,dia,mes))
        except ValueError as error:
            st.session_state.pop("prediccion_resultado",None)
            st.warning(str(error))
    if "prediccion_resultado" in st.session_state:
        r,h,resultado=st.session_state.prediccion_resultado
        with st.container(border=True):
            st.subheader("Tu estimación")
            st.metric("Ascensos estimados por bloque de una hora",formato(resultado["ascensos_estimados"],2))
            indicadores([("Ruta y horario",f"{r} · {h:02d}:00"),
                         ("Tipo de día","Fin de semana" if resultado["fin_semana"] else "Laboral"),
                         ("Bloques históricos",resultado["bloques_historicos"])])
        for aviso in resultado["avisos"]:
            st.warning(aviso)
        st.caption("Una estimación decimal representa la media de la hoja del árbol para un bloque del contexto de 2021.")
    st.subheader("Evaluación histórica de diciembre")
    comparacion=tabla("supervised_model_comparison").query("conjunto == 'prueba'").copy()
    etiquetas={"media_global":"Media global","media_ruta":"Media por ruta","media_ruta_hora":"Media ruta–hora","arbol_final":"Árbol"}
    comparacion["modelo"]=comparacion.modelo.map(etiquetas)
    arbol=comparacion.loc[comparacion.modelo.eq("Árbol")].iloc[0]
    indicadores([(k if k!="R2" else "R²",formato(arbol[k],2)) for k in ["MAE","MSE","RMSE","R2"]])
    st.info("La media histórica ruta–hora obtuvo el menor MAE en diciembre. MAE y RMSE se expresan en ascensos, MSE en ascensos² y R² mide ajuste relativo.")
    tabla_modelos=comparacion.drop(columns="conjunto").sort_values("MAE").rename(columns={"modelo":"Modelo","R2":"R²"})
    st.dataframe(tabla_modelos.round(3),hide_index=True,width="stretch",
                 column_config={"MAE":"MAE (ascensos)","MSE":"MSE (ascensos²)","RMSE":"RMSE (ascensos)"})
    pred=tabla("supervised_test_predictions")
    muestra=st.selectbox("Ejemplo histórico de prueba",pred.index,
                        format_func=lambda i:f"Ruta {pred.loc[i,'ruta']} · {pred.loc[i,'fecha_apc']} · {pred.loc[i,'hora']:02d}:00")
    p=pred.loc[muestra]
    indicadores([(etiqueta,formato(p[k],2)) for k,etiqueta in
                 [("demanda_real","Ascensos reales"),("demanda_predicha","Estimación histórica"),
                  ("error_absoluto","Error absoluto"),("residuo","Residuo real − estimado")]])
    imagen("supervised/01_comparacion_prueba.png","Árbol y líneas base")
    if not exposicion:
        a,b=st.columns(2)
        with a:
            fig=px.scatter(pred,x="demanda_real",y="demanda_predicha",hover_data=["ruta","fecha_apc"],title="Ascensos reales y predichos")
            maximo=pred[["demanda_real","demanda_predicha"]].max().max()
            fig.add_shape(type="line",x0=0,y0=0,x1=maximo,y1=maximo,line={"dash":"dash"})
            grafico(fig,"pred_dispersion")
        with b:
            grafico(px.histogram(pred,x="residuo",title="Distribución de residuos"),"pred_residuos")
        importancia=pd.DataFrame(metrica("supervised_summary")["importancias"]).T.rename_axis("Variable").reset_index()
        barras(importancia,"impureza","Variable","Importancia por reducción de impureza","pred_importancias")
        imagen("supervised/08_arbol.png","Primeros niveles del árbol")
