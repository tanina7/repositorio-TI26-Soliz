"""Consulta de perfiles y cortes del enlace persistido."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy.cluster.hierarchy import dendrogram
import streamlit as st

from dashboard.components import barras, encabezado, formato, grafico, imagen, indicadores, paginar
from dashboard.loaders import RAIZ, leer_csv, metrica, tabla
from hierarchical import consultar_ruta, explorar_corte


@st.cache_data(show_spinner=False)
def enlace_guardado():
    return np.load(RAIZ/"outputs/models/hierarchical_linkage.npy",allow_pickle=False)


@st.cache_data(show_spinner=False)
def consultar(ruta, vecinos):
    return consultar_ruta(RAIZ,ruta,vecinos)


def mostrar(exposicion, icono):
    encabezado("Clustering de rutas","Consulta la partición descriptiva y explora cortes alternativos del dendrograma.",icono)
    resumen=metrica("unsupervised_summary")
    asig=tabla("clustering_assignments")
    perfiles=tabla("cluster_profiles")
    fuente=leer_csv("data/processed/clustering_profiles.csv").set_index("ruta")
    met=resumen["metricas"]
    indicadores([("Rutas disponibles",len(asig)),("Elegibles",int(asig.grupo.notna().sum())),
                 ("Excluidas",int(asig.grupo.isna().sum())),("Método",resumen["metodo"].title()),
                 ("Grupos definitivos",int(met["k"])),("Silueta",formato(met["silhouette"],4))])
    igual=tabla("clustering_stability").query("familia == 'sin una fecha'")
    st.warning(f"La partición se reprodujo en {int(np.isclose(igual.ARI,1).sum())} de {len(igual)} ejercicios al retirar una fecha. La ruta 17 forma el grupo unitario.")
    definitivo, consulta, corte, cobertura=st.tabs(["Grupos definitivos","Consultar ruta","Explorar corte","Cobertura y estabilidad"])
    with definitivo:
        st.dataframe(perfiles[["grupo","nombre","rutas","demanda_media"]],hide_index=True,width="stretch")
        with st.expander("Integrantes de cada grupo"):
            for fila in perfiles.itertuples():
                miembros = [int(ruta) for ruta in str(fila.integrantes).split("|")]
                st.markdown(f"**🔵 Grupo {fila.grupo}**" if fila.grupo == 1 else f"**🟣 Grupo {fila.grupo}**")
                st.dataframe(pd.DataFrame({"Ruta":miembros}), hide_index=True,
                             height=min(240, 36+35*len(miembros)), width="stretch")
        a,b=st.columns(2)
        with a:
            imagen("unsupervised/10_demanda_horaria.png","Demanda horaria por grupo")
        with b:
            imagen("unsupervised/08_tamanos.png","Tamaño de los grupos")
        imagen("unsupervised/07_dendrograma_definitivo.png","Dendrograma definitivo")
        if not exposicion:
            imagen("unsupervised/12_pca.png","PCA descriptivo de los perfiles")
            st.dataframe(pd.DataFrame([met]),hide_index=True,width="stretch")
    with consulta:
        rutas=resumen["orden_rutas"]
        ruta=st.selectbox("Ruta elegible",rutas,index=rutas.index(17))
        vecinos=st.slider("Cantidad de vecinos",1,min(10,len(rutas)-1),5)
        r=consultar(ruta,vecinos)
        indicadores([("Grupo",r["grupo"]),("Ascensos medios por bloque",formato(fuente.loc[ruta,"demanda_media"],2))])
        with st.expander("Rutas que comparten este grupo"):
            st.dataframe(pd.DataFrame({"Ruta":r["integrantes"]}),hide_index=True,height=min(240,36+35*len(r["integrantes"])))
        perfil=r["perfil_horario"].copy()
        perfil.index=[f"{c[-2:]}:00" for c in perfil.index]
        grafico(px.line(perfil,markers=True,labels={"index":"Horario","value":"Ascensos por bloque"}),"perfil_ruta")
        st.dataframe(r["vecinos"].rename_axis("Ruta").reset_index(),hide_index=True,width="stretch")
    with corte:
        enlace=enlace_guardado()
        maxima=float(enlace[-1,2])
        altura=st.slider("Altura de corte",0.0,maxima,float(resumen["altura"] or maxima/2),step=maxima/300)
        r=explorar_corte(RAIZ,altura)
        st.metric("Grupos exploratorios",r["cantidad_grupos"])
        st.caption(f"Corte definitivo: {formato(resumen['altura'],4)}. El corte interactivo conserva las asignaciones definitivas.")
        arbol=dendrogram(enlace,labels=list(map(str,resumen["orden_rutas"])),no_plot=True)
        fig=go.Figure(data=[go.Scatter(x=x,y=y,mode="lines",line={"color":"#6495CE"},showlegend=False,hoverinfo="skip")
                            for x,y in zip(arbol["icoord"],arbol["dcoord"])])
        fig.add_hline(y=altura,line_dash="dash",line_color="#DB82AC")
        fig.update_xaxes(tickvals=list(range(5,len(arbol["ivl"])*10,10)),ticktext=arbol["ivl"],tickangle=-90)
        fig.update_layout(title="Dendrograma y corte exploratorio",yaxis_title="Altura de fusión")
        grafico(fig,"dendrograma_corte",430)
        grupos=r["asignaciones_exploratorias"].rename("Grupo exploratorio")
        st.dataframe(grupos.value_counts().sort_index().rename("Rutas").reset_index(),hide_index=True)
        paginar(grupos.rename_axis("Ruta").reset_index(),"corte_exploratorio",exposicion)
    with cobertura:
        paginar(asig.loc[asig.grupo.isna(),["ruta","motivo_cobertura","bloques_observados"]],"rutas_excluidas",exposicion)
        if not exposicion:
            paginar(tabla("clustering_stability"),"estabilidad",exposicion)
