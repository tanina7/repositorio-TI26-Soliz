"""Punto de entrada local de CapMetro Analytics."""
import logging
from importlib import import_module

import streamlit as st

PAGINAS = {
    "Inicio": ("home", ":material/home:"),
    "Dataset y análisis exploratorio": ("dataset", ":material/database:"),
    "Predicción de demanda": ("prediction", ":material/timeline:"),
    "Clustering de rutas": ("clustering", ":material/account_tree:"),
    "Simulación Multi-Armed Bandits": ("simulation", ":material/directions_bus:"),
    "Comparación y conclusiones": ("comparison", ":material/analytics:"),
}
ICONOS = dict(zip(PAGINAS, ["⌂", "▤", "↗", "◇", "🚌", "▥"]))

st.set_page_config(page_title="CapMetro Analytics", page_icon="🚌", layout="wide")
st.html("""<style>
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border-radius: 0.65rem;
    padding: 0.65rem 0.85rem;
}
</style>""")
with st.sidebar:
    st.title("🚌 CapMetro Analytics")
    pagina = st.radio("Navegación", list(PAGINAS), key="pagina",
                      format_func=lambda nombre: f"{ICONOS[nombre]}  {nombre}")
    exposicion = st.toggle("Modo exposición", key="exposicion")
    st.divider()
    st.markdown("**Tanina Magdiel Soliz Quispe**  \nUniversidad del Valle")
    st.caption("Julio–diciembre de 2021 · Escenario 10")

modulo, icono = PAGINAS[pagina]
try:
    vista = import_module(f"dashboard.views.{modulo}")
    vista.mostrar(exposicion, icono)
except FileNotFoundError as error:
    logging.exception("Artefacto local ausente")
    st.error(f"Falta el archivo local {getattr(error, 'filename', None) or error}. Revisa los archivos del proyecto.")
except (ValueError, KeyError, OSError, RuntimeError, ImportError, AttributeError, TypeError):
    logging.exception("Error al cargar la sección %s", pagina)
    st.error("No se pudo mostrar esta sección. Revisa las dependencias y los artefactos locales. El detalle está en la terminal.")
