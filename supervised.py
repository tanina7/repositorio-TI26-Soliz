"""Preparación, entrenamiento y demostración del árbol de regresión."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeRegressor

PREDICTORES = ["ruta", "hora", "dia_semana", "mes", "fin_semana"]
OBJETIVO = "passenger_demand"
CLAVE = ["ruta", "fecha_apc", "bloque_horario"]
SEMILLA = 42
SOPORTE = 2
ESQUEMA = CLAVE + ["anio", "mes", "dia_mes", "dia_semana", "hora",
                  "fin_semana", OBJETIVO, "eventos_observados"]
TAMANOS = {"train": (828, 17), "validation": (143, 3), "test": (182, 4)}


def leer_particion(raiz, nombre):
    datos = pd.read_csv(raiz / f"data/processed/supervised_{nombre}.csv",
                        parse_dates=["fecha_apc", "bloque_horario"])
    if (list(datos) != ESQUEMA or (len(datos), datos.fecha_apc.nunique()) != TAMANOS[nombre]
            or datos.isna().any().any() or datos.duplicated(CLAVE).any()
            or not datos[OBJETIVO].ge(0).all()):
        raise ValueError(f"Partición con esquema, cobertura o valores inesperados: {nombre}")
    for columna in set(ESQUEMA) - {"fecha_apc", "bloque_horario"}:
        if not pd.api.types.is_integer_dtype(datos[columna]):
            raise ValueError(f"Tipo inesperado en {columna}")
    if (not datos.bloque_horario.dt.normalize().equals(datos.fecha_apc)
            or not datos.bloque_horario.dt.hour.eq(datos.hora).all()
            or not datos.fecha_apc.dt.dayofweek.eq(datos.dia_semana).all()
            or not datos.fecha_apc.dt.month.eq(datos.mes).all()
            or not datos.dia_semana.ge(5).astype(int).equals(datos.fin_semana)):
        raise ValueError("El calendario de la partición es incoherente.")
    return datos


def construir_arbol(**parametros):
    transformador = ColumnTransformer([
        ("categorias", OneHotEncoder(handle_unknown="ignore"), ["ruta", "dia_semana"]),
        ("calendario", "passthrough", ["hora", "mes", "fin_semana"]),
    ])
    return Pipeline([
        ("preparacion", transformador),
        ("arbol", DecisionTreeRegressor(criterion="squared_error", random_state=SEMILLA, **parametros)),
    ])


def ajustar_arbol(datos, **parametros):
    return construir_arbol(**parametros).fit(datos[PREDICTORES], datos[OBJETIVO])


def metricas(real, predicho):
    mse = mean_squared_error(real, predicho)
    return {"MAE": float(mean_absolute_error(real, predicho)), "MSE": float(mse),
            "RMSE": float(np.sqrt(mse)), "R2": float(r2_score(real, predicho))}


def complejidad(modelo):
    arbol = modelo.named_steps["arbol"]
    return {"profundidad": arbol.get_depth(), "nodos": arbol.tree_.node_count,
            "hojas": arbol.get_n_leaves()}


def ajustar_referencias(datos):
    por_ruta = datos.groupby("ruta")[OBJETIVO].mean()
    por_hora = datos.groupby(["ruta", "hora"])[OBJETIVO].agg(["mean", "size"])
    return float(datos[OBJETIVO].mean()), por_ruta, por_hora.loc[por_hora["size"] >= SOPORTE, "mean"]


def predecir_referencias(referencias, datos):
    global_, por_ruta, por_hora = referencias
    ruta = datos.ruta.map(por_ruta).fillna(global_).to_numpy()
    ruta_hora = por_hora.reindex(pd.MultiIndex.from_frame(datos[["ruta", "hora"]])).to_numpy()
    return {"media_global": np.full(len(datos), global_), "media_ruta": ruta,
            "media_ruta_hora": np.where(np.isnan(ruta_hora), ruta, ruta_hora)}

