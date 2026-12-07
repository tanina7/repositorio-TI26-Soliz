"""Preparación, entrenamiento y demostración del árbol de regresión."""

from numbers import Integral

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
            or not datos.fecha_apc.dt.day_of_week.eq(datos.dia_semana).all()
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
    return {"profundidad": int(arbol.get_depth()), "nodos": int(arbol.tree_.node_count),
            "hojas": int(arbol.get_n_leaves())}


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


def registrar_cobertura(modelo, ajuste):
    """Conservar frecuencias de ajuste para la demostración sin entrenar de nuevo."""
    modelo.cobertura_demostracion_ = {
        "rutas": set(ajuste.ruta),
        "soportes": ajuste.groupby(PREDICTORES[:-1]).size().to_dict(),
    }
    return modelo


def estimar_ascensos(modelo, ruta, hora, dia_semana, mes):
    """Estimar ascensos en un bloque de la muestra histórica y describir su soporte."""
    entradas = {"ruta": ruta, "hora": hora, "dia_semana": dia_semana, "mes": mes}
    for nombre, valor in entradas.items():
        if isinstance(valor, bool) or not isinstance(valor, Integral):
            raise ValueError(f"{nombre} debe ser un entero.")
    cobertura = modelo.cobertura_demostracion_
    if ruta not in cobertura["rutas"]:
        raise ValueError("Ruta ausente de los datos de ajuste.")
    if hora not in (7, 11, 17, 21):
        raise ValueError("Hora válida: 7, 11, 17 o 21.")
    if not 0 <= dia_semana <= 6 or not 7 <= mes <= 12:
        raise ValueError("Usa un día de 0 (lunes) a 6 (domingo) y un mes de 7 a 12.")
    entradas["fin_semana"] = int(dia_semana >= 5)
    encoder = modelo.named_steps["preparacion"].named_transformers_["categorias"]
    avisos = []
    if dia_semana not in encoder.categories_[1]:
        avisos.append("Día de la semana ausente del ajuste. Su codificación queda en cero.")
    if mes not in {clave[3] for clave in cobertura["soportes"]}:
        avisos.append("Mes ausente del ajuste. El árbol reutiliza las regiones aprendidas.")
    soporte = cobertura["soportes"].get((ruta, hora, dia_semana, mes), 0)
    if soporte < SOPORTE:
        avisos.append(f"Soporte histórico bajo: {soporte} bloques con esa combinación.")
    prediccion = modelo.predict(pd.DataFrame([entradas], columns=PREDICTORES))[0]
    return {"ascensos_estimados": float(prediccion), "fin_semana": entradas["fin_semana"],
            "bloques_historicos": soporte, "avisos": avisos,
            "alcance": "Bloque de una hora en el contexto de la muestra de 2021."}

