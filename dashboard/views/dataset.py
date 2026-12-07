"""Exploración filtrada de eventos y bloques."""
import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.components import DIAS, MESES, barras, encabezado, formato, grafico, imagen, indicadores, paginar
from dashboard.loaders import leer_csv, metrica


@st.cache_data(show_spinner=False)
def datos_dashboard(originales=False):
    if originales:
        datos = leer_csv("data/raw/capital_metro_muestra_2021.csv")
        datos["ruta"] = datos.current_route_id
        marca = pd.to_datetime(datos.apc_date_time.astype(str), format="%Y%m%d%H%M%S")
        datos["fecha_apc"] = marca.dt.normalize().dt.strftime("%Y-%m-%d")
        datos["hora"] = marca.dt.hour
        datos["mes"] = marca.dt.month
        datos["dia_semana"] = marca.dt.day_of_week
        datos["fin_semana"] = marca.dt.day_of_week.ge(5).astype(int)
    else:
        datos = leer_csv("data/processed/supervised_dataset.csv")
        datos["fecha_apc"] = datos.fecha_apc.str.slice(0,10)
    return datos


def filtrar(datos, filtros):
    for col, valores in filtros.items():
        if valores:
            datos = datos.loc[datos[col].isin(valores)]
    return datos


def controles(datos, clave):
    campos = [("mes","Mes"),("fecha_apc","Fecha"),("hora","Horario"),("ruta","Ruta"),("fin_semana","Tipo de día")]
    def limpiar():
        for campo, _ in campos:
            st.session_state[f"{clave}_{campo}"] = []

    st.button("Restablecer filtros", key=f"restablecer_{clave}", on_click=limpiar)
    etiquetas = {"fin_semana": lambda v:"Fin de semana" if v else "Laboral",
                 "hora":lambda h:f"{h:02d}:00", "mes":MESES.__getitem__}
    filtros = {campo: c.multiselect(etiqueta, sorted(datos[campo].unique()), key=f"{clave}_{campo}",
                                    format_func=etiquetas.get(campo,str), placeholder="Selecciona opciones")
               for c,(campo,etiqueta) in zip(st.columns(len(campos)),campos)}
    return filtrar(datos,filtros)


def mostrar(exposicion, icono):
    encabezado("Dataset y análisis exploratorio","Explora la cobertura de los conteos APC y el balance de preparación.",icono)
    origen, eda_tab, calidad, prep_tab, preparados = st.tabs(
        ["Datos originales","Análisis exploratorio","Calidad de datos","Preprocesamiento","Datos preparados"])
    eda, prep = metrica("eda_summary"), metrica("preprocessing_summary")
    with origen:
        st.caption("Una fila representa un evento APC. Se conserva el código de ruta del viaje, incluido el 0.")
        original = controles(datos_dashboard(True),"original")
        indicadores([("Eventos filtrados",formato(len(original))),("Ascensos",formato(original.ons.sum()))])
        paginar(original,"eventos_originales",exposicion)
    with eda_tab:
        datos = controles(datos_dashboard(),"exploracion")
        if datos.empty:
            st.info("No hay observaciones para los filtros seleccionados.")
        else:
            indicadores([("Eventos",formato(datos.eventos_observados.sum())),
                         ("Ascensos observados",formato(datos.passenger_demand.sum())),
                         ("Media por bloque de ruta",formato(datos.passenger_demand.mean(),2)),
                         ("Bloques de ruta",formato(len(datos))),("Rutas presentes",datos.ruta.nunique())])
            st.caption("Los promedios de hora, mes y tipo de día suman primero las rutas filtradas en cada bloque fecha–hora. Las sumas de la muestra no representan totales operativos mensuales.")
            simultaneos = datos.groupby(["fecha_apc","hora","dia_semana","mes","fin_semana"],as_index=False).passenger_demand.sum()
            rutas = datos.groupby("ruta").passenger_demand.mean().nlargest(12).rename("media").reset_index()
            rutas["ruta"] = rutas.ruta.map(lambda ruta: f"Ruta {ruta}")
            barras(rutas.sort_values("media"),"media","ruta","Media por bloque de ruta · hasta 12 rutas",
                   "eda_ruta",orientation="h",labels={"media":"Ascensos por bloque","ruta":"Ruta"})
            pares = [("hora","Horario"),("mes","Mes"),("fin_semana","Tipo de día")]
            for col,(clave,titulo) in zip(st.columns(3),pares):
                with col:
                    g=simultaneos.groupby(clave).passenger_demand.agg(media="mean",bloques="size").reset_index()
                    g[clave]=g[clave].map(lambda v: f"{v:02d}:00" if clave=="hora" else ("Fin de semana" if v else "Laboral") if clave=="fin_semana" else MESES[v])
                    barras(g,clave,"media",titulo,f"eda_{clave}",hover_data=["bloques"])
            mapa = simultaneos.pivot_table(index="dia_semana",columns="hora",values="passenger_demand",aggfunc="mean")
            mapa.index = [DIAS[i] for i in mapa.index]
            mapa.columns = [f"{h:02d}:00" for h in mapa.columns]
            grafico(px.imshow(mapa,color_continuous_scale=["#F7F5FB","#9575CD","#302344"],
                               labels={"x":"Hora","y":"Día","color":"Ascensos"},title="Ascensos medios por día y hora"),"eda_mapa")
    with calidad:
        columnas = pd.DataFrame(eda["calidad"]["columnas"])
        st.dataframe(columnas.loc[columnas.Nulos.gt(0)] if exposicion else columnas,width="stretch",hide_index=True)
        st.json({"Coordenadas":eda["calidad"]["coordenadas"],"Duplicados":eda["calidad"]["duplicados"],
                 "Pares redundantes":eda["calidad"]["pares_redundantes"]},expanded=True)
    with prep_tab:
        st.dataframe(pd.DataFrame(prep["etapas"]),hide_index=True,width="stretch")
        st.write(prep["balance_ascensos"])
        st.dataframe(pd.DataFrame(prep["particiones"]).T, width="stretch")
        if not exposicion:
            st.dataframe(pd.DataFrame(prep["impacto_por_regla_no_aditivo"]),hide_index=True,width="stretch")
            paginar(leer_csv("data/processed/exclusiones_eventos.csv"),"exclusiones",exposicion)
        imagen("comparison/02_conservacion.png","Conservación de eventos y ascensos")
    with preparados:
        st.caption("Una fila representa un bloque observado de ruta, fecha y hora.")
        paginar(controles(datos_dashboard(),"preparados"),"bloques_preparados",exposicion)
