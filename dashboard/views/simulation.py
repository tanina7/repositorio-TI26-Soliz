"""Evaluación persistida y simulación interactiva en calibración."""
from dataclasses import asdict

import pandas as pd
import plotly.express as px
import streamlit as st

from bandit import Configuracion, alternativas, consulta_politica, demostracion
from dashboard.components import AZUL, ROSA, VIOLETA, barras, encabezado, formato, grafico, imagen, indicadores
from dashboard.loaders import RAIZ, metrica, tabla

ESTRATEGIAS={"epsilon":"Epsilon-Greedy","ucb":"UCB","aleatoria":"Aleatoria",
             "fija_historica":"Fija histórica","oraculo":"Oráculo"}
SESION="simulacion_bandit"


@st.cache_data(show_spinner=False)
def politica():
    return consulta_politica(RAIZ)


def asignacion_visual(asignacion):
    for col,(ruta,n) in zip(st.columns(len(asignacion)),asignacion.items()):
        with col.container(border=True):
            st.write(f"**Ruta {ruta}**")
            st.markdown(f"### {('🚌 ' * n).strip() if n else '—'}")
            st.caption(f"{n} vehículos asignados")


def parametros(p, anterior):
    defaults = anterior["ajustes"] if anterior else None
    inicial = defaults[0] if defaults else "epsilon"
    estrategia=st.selectbox("Estrategia",["epsilon","ucb","aleatoria"],
                            index=["epsilon","ucb","aleatoria"].index(inicial),format_func=ESTRATEGIAS.__getitem__)
    a,b,c=st.columns(3)
    semilla=a.number_input("Semilla",0,2147483647,defaults[2] if defaults else 42)
    rondas=b.number_input("Rondas",1,240,defaults[3] if defaults else 20)
    base=asdict(defaults[4]) if defaults else p["entorno"]
    flota=c.slider("Flota adicional",0,4,base["flota"])
    with st.expander("Capacidad, costos y recompensa"):
        columnas=st.columns(3)
        controles={}
        campos=[("capacidad","Capacidad por vehículo"),("costo","Costo por vehículo"),
                ("beneficio","Beneficio por atención adicional"),("penal_faltante","Penalización por demanda pendiente"),
                ("penal_ociosa","Penalización por capacidad ociosa")]
        for i,(campo,etiqueta) in enumerate(campos):
            controles[campo]=columnas[i%3].number_input(etiqueta,min_value=.01 if campo=="capacidad" else 0.0,
                                                        value=float(base[campo]),step=.25)
    conf=Configuracion(flota=flota,**controles)
    parametro=0.0
    if estrategia!="aleatoria":
        valor=defaults[1] if defaults and defaults[0]==estrategia else float(p["hiperparametros"][estrategia])
        parametro=st.number_input("Epsilon" if estrategia=="epsilon" else "Coeficiente UCB",
                                  min_value=0.0,max_value=1.0 if estrategia=="epsilon" else None,
                                  value=float(valor),step=.01 if estrategia=="epsilon" else 1.0,
                                  key=f"coef_{estrategia}")
    explicito = conf == Configuracion(**p["entorno"]) or estrategia=="aleatoria" or st.checkbox(
        "Confirmo el parámetro de exploración para los nuevos supuestos")
    return (estrategia,parametro,semilla,rondas,conf),explicito


def interactivo(p, exposicion):
    st.info("Simulación nueva · usa exclusivamente escenarios de calibración.")
    activa=st.session_state.get(SESION)
    ajustes,explicito=parametros(p,activa)
    estrategia,parametro,semilla,rondas,conf=ajustes
    acciones=pd.DataFrame(alternativas(len(p["rutas"]),conf.flota),columns=[f"Ruta {r}" for r in p["rutas"]])
    acciones.index.name="Brazo"
    with st.expander(f"Alternativas válidas · {len(acciones)} brazos"):
        st.dataframe(acciones,width="stretch")
    pendiente=activa is not None and activa["ajustes"]!=ajustes
    if pendiente:
        st.warning("Cambiaste parámetros. Inicia una simulación nueva para aplicarlos.")
    a,b,c,d=st.columns(4)
    iniciar=a.button("Iniciar nueva simulación",type="primary",disabled=not explicito)
    historial=activa["historial"] if activa else []
    bloqueado=not activa or pendiente or len(historial)>=activa["ajustes"][3]
    paso=b.button("Avanzar una ronda",disabled=bloqueado)
    todas=c.button("Ejecutar rondas restantes",disabled=bloqueado)
    reset=d.button("Reiniciar",disabled=not activa)
    if reset:
        st.session_state.pop(SESION,None)
        st.rerun()
    if iniciar:
        st.session_state[SESION]={"ajustes":ajustes,"historial":[],
                                  "generador":demostracion(RAIZ,estrategia,parametro,conf,semilla,rondas)}
        st.rerun()
    if paso or todas:
        generador=activa["generador"]
        try:
            historial.extend(list(generador) if todas else [next(generador)])
        except (ValueError,RuntimeError,StopIteration) as error:
            st.warning(f"No se pudo avanzar la simulación: {error}")
            st.session_state.pop(SESION,None)
        else:
            st.rerun()
    if not historial:
        st.caption("Avanza una ronda después de iniciar para ver la asignación y la recompensa.")
        return
    ultima=historial[-1]
    serie=pd.DataFrame(historial)
    serie["Acumulada"]=serie.recompensa.cumsum()
    st.subheader(f"{ESTRATEGIAS[activa['ajustes'][0]]} · ronda {ultima['ronda']} · brazo {ultima['accion']}")
    asignacion_visual(ultima["asignacion"])
    indicadores([(etiqueta,formato(ultima[k],2)) for k,etiqueta in
        [("demanda","Demanda revelada"),("adicional","Atención adicional"),("sin_atender","Pendiente"),
         ("ociosa","Capacidad ociosa"),("costo","Costo normalizado"),("recompensa","Recompensa")]]
        +[("Recompensa acumulada",formato(serie.Acumulada.iat[-1],2))])
    st.write("**Asignación recomendada:** "+", ".join(f"{r}: {n}" for r,n in ultima["asignacion_recomendada"].items()))
    if ultima["terminado"]:
        st.success(f"Simulación completada · {ultima['ronda']} rondas. Atención adicional total: {formato(serie.adicional.sum(),2)}.")
    grafico(px.line(serie,x="ronda",y=["recompensa","Acumulada"],markers=True,
                    title="Recompensa por ronda y acumulada"),"sim_recompensa")
    brazos=pd.DataFrame({"Brazo":[str(i) for i in range(len(ultima["q"]))],
                         "Valor estimado":ultima["q"],"Selecciones":ultima["n"]})
    for col,campo,clave in zip(st.columns(2),["Valor estimado","Selecciones"],["sim_q","sim_n"]):
        with col:
            barras(brazos,"Brazo",campo,campo,clave)
    if not exposicion:
        st.dataframe(brazos,hide_index=True,width="stretch")
    exportar=serie.drop(columns=["q","n"]).to_csv(index=False).encode("utf-8-sig")
    st.download_button("Descargar historial de esta simulación",exportar,"simulacion_local.csv","text/csv")


def mostrar(exposicion,icono):
    encabezado("Simulación Multi-Armed Bandits","Compara políticas registradas o ejecuta un episodio paso a paso.",icono)
    p=politica()
    resumen=metrica("reinforcement_summary")
    evidencia,simular,fundamentos=st.tabs(["Resultados experimentales","Simulación interactiva","Fundamentos y configuración"])
    with evidencia:
        st.caption(f"Prueba congelada · {len(resumen['fechas_evaluacion'])} escenarios de diciembre · rutas "+", ".join(map(str,p["rutas"])))
        datos=tabla("bandit_strategy_comparison").assign(estrategia=lambda t:t.estrategia.map(ESTRATEGIAS))
        st.info("UCB empató con la política fija histórica. El oráculo conoce la demanda de cada escenario y sirve como referencia.")
        fig=px.bar(datos,x="estrategia",y="recompensa_media",color="estrategia",
                   title="Recompensa media por escenario",
                   color_discrete_map={"Aleatoria":"#75658A","Fija histórica":AZUL,"Epsilon-Greedy":ROSA,
                                       "UCB":VIOLETA,"Oráculo":"#302344"},
                   labels={"estrategia":"Estrategia","recompensa_media":"Unidades normalizadas"})
        fig.update_layout(showlegend=False)
        grafico(fig,"ban_prueba")
        columnas={"estrategia":"Estrategia","recompensa_media":"Recompensa media",
                  "cobertura_pct":"Cobertura (%)","adicional":"Ascensos adicionales","vehiculos":"Vehículos",
                  "regret_dinamico":"Regret frente al oráculo"}
        st.dataframe(datos[list(columnas)].rename(columns=columnas).round(2),hide_index=True,width="stretch")
        st.caption("Recompensa en unidades normalizadas por escenario. Ascensos adicionales, vehículos y regret acumulan las cuatro fechas y se promedian entre semillas.")
        if not exposicion:
            with st.expander("Tabla técnica completa"):
                st.dataframe(datos,hide_index=True,width="stretch")
        ucb=pd.Series([s["accion"] for s in p["congeladas"]["ucb"]]).mode().iat[0]
        st.subheader("Asignación más recomendada por UCB")
        asignacion_visual(dict(zip(p["rutas"],p["acciones"][ucb])))
        st.caption(f"{len(p['acciones'])} alternativas · epsilon {p['hiperparametros']['epsilon']} · UCB {p['hiperparametros']['ucb']:g}")
        if not exposicion:
            st.dataframe(pd.DataFrame(p["acciones"],columns=[f"Ruta {r}" for r in p["rutas"]]))
            imagen("reinforcement/04_recompensa_acumulada.png","Recompensa acumulada durante calibración")
    with simular:
        interactivo(p,exposicion)
    with fundamentos:
        st.markdown("El agente elige un brazo, que representa una distribución de vehículos. El entorno revela únicamente después de actuar la demanda y la recompensa de la acción. Epsilon-Greedy alterna exploración aleatoria y explotación. UCB premia la incertidumbre de brazos poco explorados.")
        st.latex(r"R = b E - p_f F - c V - p_o O")
        st.write("E es la demanda adicional atendida, F la pendiente, V los vehículos asignados y O la capacidad extra ociosa. Los ascensos APC alimentan los escenarios como aproximación de demanda.")
        st.caption("Capacidades, costos y penalizaciones son supuestos simulados. Los resultados no cuantifican ahorros reales.")
        st.json(p["entorno"])
