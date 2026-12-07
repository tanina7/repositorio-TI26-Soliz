"""Componentes compartidos y gráficos de lectura."""
import plotly.express as px
import streamlit as st
from dashboard.loaders import RAIZ

AZUL, VIOLETA, ROSA = "#6495CE", "#9575CD", "#DB82AC"
PALETA = [AZUL, VIOLETA, ROSA, "#51406F", "#367087"]
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = dict(zip(range(7, 13), ["Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]))
CONTEXTO = "Muestra discontinua de 2021 · cuatro horarios observados · códigos de ruta provisionales."


def formato(valor, decimales=0):
    return f"{valor:,.{decimales}f}".translate(str.maketrans(",.", ".,"))


def encabezado(titulo, descripcion, icono):
    st.title(titulo, anchor=False)
    st.write(descripcion)
    st.caption(f"{icono} {CONTEXTO}")


def indicadores(items):
    for inicio in range(0, len(items), 4):
        grupo = items[inicio:inicio+4]
        for col, (etiqueta, valor) in zip(st.columns(len(grupo)), grupo):
            col.metric(etiqueta, valor, border=True)


def grafico(fig, clave, alto=340):
    fig.update_layout(height=alto, margin=dict(l=18, r=20, t=48, b=25),
                      font_color="#302344", paper_bgcolor="white", plot_bgcolor="white")
    st.plotly_chart(fig, width="stretch", key=clave, config={"displaylogo": False})


def barras(datos, x, y, titulo, clave, **opciones):
    fig = px.bar(datos, x=x, y=y, title=titulo, color_discrete_sequence=PALETA, **opciones)
    grafico(fig, clave)


def imagen(ruta, titulo):
    path = RAIZ / "outputs/figures" / ruta
    if not path.is_file():
        raise FileNotFoundError(path)
    st.image(str(path), caption=titulo, width="stretch")


def paginar(tabla, clave, exposicion=False):
    if tabla.empty:
        st.info("No hay observaciones para los filtros seleccionados.")
        return
    limite = 10 if exposicion else 25
    paginas = (len(tabla)+limite-1)//limite
    pagina = st.selectbox("Página", range(1, paginas+1), key=f"pagina_{clave}_{paginas}") if paginas > 1 else 1
    st.caption(f"{formato(len(tabla))} filas · página {pagina} de {paginas}")
    st.dataframe(tabla.iloc[(pagina-1)*limite:pagina*limite], width="stretch", hide_index=True)
    st.download_button("Descargar datos filtrados", tabla.to_csv(index=False).encode("utf-8-sig"),
                       f"{clave}.csv", "text/csv", key=f"descarga_{clave}")
