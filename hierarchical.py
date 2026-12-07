"""Clustering descriptivo y consulta de rutas ya agrupadas."""
from numbers import Integral, Real
import json

import joblib
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster
from scipy.spatial.distance import cdist

HORAS = (7, 11, 17, 21)
TRAMOS = [f"{h:02d}" for h in HORAS] + ["laboral", "fin_semana"]
COBERTURA = [f"bloques_{t}" for t in TRAMOS]
PRINCIPALES = ["demanda_media"] + [f"indice_{h:02d}" for h in HORAS]
PROPUESTA = ["demanda_media", "demanda_desviacion"] + [f"indice_{t}" for t in TRAMOS]


def elegibilidad(perfiles):
    return (perfiles.bloques_observados.ge(12) & perfiles[COBERTURA].ge(2).all(axis=1)
            & np.isfinite(perfiles[PROPUESTA]).all(axis=1))


def reconstruir_perfiles(bloques):
    grupo = bloques.groupby("ruta")
    perfiles = grupo.passenger_demand.agg(
        demanda_media="mean", demanda_mediana="median", demanda_desviacion="std",
        bloques_observados="size",
    )
    denominador = perfiles.demanda_media.where(perfiles.demanda_media.gt(0))
    perfiles["demanda_cv"] = perfiles.demanda_desviacion / denominador
    for tramo in TRAMOS:
        if tramo.isdigit():
            mascara = bloques.hora.eq(int(tramo))
        else:
            mascara = bloques.fin_semana.eq(int(tramo == "fin_semana"))
        subgrupo = bloques.loc[mascara].groupby("ruta").passenger_demand
        perfiles[f"media_{tramo}"] = subgrupo.mean()
        perfiles[f"indice_{tramo}"] = perfiles[f"media_{tramo}"] / denominador
        perfiles[f"bloques_{tramo}"] = subgrupo.size().reindex(perfiles.index, fill_value=0)
    return perfiles


def consultar_ruta(raiz, ruta, vecinos=5):
    """Consultar el agrupamiento persistido sin volver a ajustarlo."""
    if isinstance(ruta, bool) or not isinstance(ruta, Integral):
        raise ValueError("La ruta debe ser un código entero.")
    if isinstance(vecinos, bool) or not isinstance(vecinos, Integral) or vecinos < 1:
        raise ValueError("El número de vecinos debe ser un entero positivo.")
    metricas = raiz / "outputs/metrics"
    resumen = json.loads((metricas / "unsupervised_summary.json").read_text(encoding="utf-8"))
    asignaciones = pd.read_csv(metricas / "clustering_assignments.csv").set_index("ruta")
    if ruta not in asignaciones.index:
        raise ValueError("Código de ruta desconocido.")
    grupo = asignaciones.loc[ruta, "grupo"]
    if pd.isna(grupo):
        raise ValueError(f"Ruta sin agrupación: {asignaciones.loc[ruta, 'motivo_cobertura']}")
    orden = resumen["orden_rutas"]
    perfiles = pd.read_csv(raiz / "data/processed/clustering_profiles.csv").set_index("ruta").loc[orden]
    # Cargar solamente artefactos del repositorio de confianza.
    escalador = joblib.load(raiz / "outputs/models/clustering_scaler.joblib")
    x = escalador.transform(perfiles[resumen["caracteristicas"]])
    posicion = orden.index(ruta)
    distancias = pd.Series(cdist(x[posicion:posicion + 1], x)[0], index=orden).drop(ruta)
    integrantes = asignaciones.index[asignaciones.grupo.eq(grupo)].tolist()
    horas = [f"media_{h:02d}" for h in HORAS]
    return {"ruta": int(ruta), "grupo": int(grupo), "integrantes": integrantes,
            "perfil_horario": pd.DataFrame({"Ruta": perfiles.loc[ruta, horas],
                                          "Media del grupo": perfiles.loc[integrantes, horas].mean()}),
            "vecinos": distancias.sort_values(kind="stable").head(vecinos).rename("distancia_euclidiana")}


def explorar_corte(raiz, altura):
    """Explorar un corte sin cambiar el agrupamiento publicado en los CSV."""
    if (isinstance(altura, bool) or not isinstance(altura, Real)
            or not np.isfinite(altura) or altura < 0):
        raise ValueError("La altura debe ser numérica, finita y no negativa.")
    resumen = json.loads((raiz / "outputs/metrics/unsupervised_summary.json").read_text(encoding="utf-8"))
    enlace = np.load(raiz / "outputs/models/hierarchical_linkage.npy", allow_pickle=False)
    etiquetas = fcluster(enlace, t=altura, criterion="distance")
    return {"altura": float(altura), "cantidad_grupos": len(set(etiquetas)),
            "asignaciones_exploratorias": pd.Series(etiquetas, index=resumen["orden_rutas"])}
