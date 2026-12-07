"""Lectura con caché de artefactos locales."""
from pathlib import Path
import json

import joblib
import pandas as pd
import streamlit as st
from sklearn.exceptions import InconsistentVersionWarning
import warnings

RAIZ = Path(__file__).resolve().parents[1]


@st.cache_data(show_spinner=False)
def leer_json(relativa):
    return json.loads((RAIZ / relativa).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def leer_csv(relativa, columnas=None):
    return pd.read_csv(RAIZ / relativa, usecols=columnas)


def metrica(nombre):
    return leer_json(f"outputs/metrics/{nombre}.json")


def tabla(nombre):
    return leer_csv(f"outputs/metrics/{nombre}.csv")


@st.cache_resource(show_spinner=False)
def modelo_arbol():
    ruta = RAIZ / "outputs/models/decision_tree_pipeline.joblib"
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", InconsistentVersionWarning)
            return joblib.load(ruta)
    except FileNotFoundError:
        raise
    except Exception as error:
        raise RuntimeError("No se pudo cargar el modelo local con las dependencias actuales.") from error
