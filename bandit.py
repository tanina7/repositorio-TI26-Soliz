"""Simulador de asignación con retroalimentación de un solo brazo."""
from dataclasses import asdict, dataclass
from itertools import product
from numbers import Integral
from pathlib import Path
import json

import numpy as np
import pandas as pd

OBJETIVO = "passenger_demand"
CLAVE = ["ruta", "fecha_apc", "bloque_horario"]


@dataclass(frozen=True)
class Configuracion:
    flota: int = 2
    capacidad: float = 30
    costo: float = 8
    beneficio: float = 0.5
    penal_faltante: float = 0.5
    penal_ociosa: float = 0.2

    def __post_init__(self):
        if isinstance(self.flota, bool) or not isinstance(self.flota, Integral) or not 0 <= self.flota <= 4:
            raise ValueError("Usa de cero a cuatro vehículos adicionales.")
        magnitudes = [self.capacidad, self.costo, self.beneficio, self.penal_faltante, self.penal_ociosa]
        if not np.isfinite(magnitudes).all() or min(magnitudes) < 0 or self.capacidad == 0:
            raise ValueError("Magnitudes finitas no negativas y capacidad positiva requeridas.")


def leer_bandit(raiz, parte):
    tabla = pd.read_csv(Path(raiz) / f"data/processed/bandit_{parte}.csv",
                        parse_dates=["fecha_apc", "bloque_horario"])
    if tabla.duplicated(CLAVE).any() or not np.isfinite(tabla[OBJETIVO]).all() or not tabla[OBJETIVO].ge(0).all():
        raise ValueError("Se requieren claves únicas y demanda finita no negativa.")
    return tabla


def dividir_calibracion(tabla):
    fechas = sorted(tabla.fecha_apc.unique())
    if len(tabla) != 971 or len(fechas) != 20 or tabla.fecha_apc.dt.month.ge(12).any():
        raise ValueError("Calibración debe contener las 20 fechas anteriores a diciembre.")
    return tabla.loc[tabla.fecha_apc.isin(fechas[:16])], tabla.loc[tabla.fecha_apc.isin(fechas[16:])]


def rutas_elegibles(tabla):
    cobertura = tabla.groupby("ruta").size().rename("bloques").to_frame()
    for columna, niveles in [("hora", [7, 11, 17, 21]), ("fin_semana", [0, 1])]:
        for nivel in niveles:
            cobertura[f"{columna}_{nivel}"] = tabla.loc[tabla[columna].eq(nivel)].groupby("ruta").size().reindex(
                cobertura.index, fill_value=0)
    return cobertura.index[cobertura.bloques.ge(12) & cobertura.drop(columns="bloques").ge(2).all(axis=1)]


def seleccionar_rutas(inicial):
    completas = escenarios(inicial, rutas_elegibles(inicial), exigir_completos=False)
    medias = completas.dropna(axis=1).mean().sort_values(kind="stable")
    if len(medias) < 3:
        raise ValueError("Cobertura insuficiente para seleccionar tres rutas.")
    return [int(medias.index[i]) for i in (0, len(medias) // 2, len(medias) - 1)]


def escenarios(tabla, rutas, exigir_completos=True):
    base = tabla[["fecha_apc", "bloque_horario"]].drop_duplicates().set_index(
        ["fecha_apc", "bloque_horario"]).sort_index().index
    panel = tabla.loc[tabla.ruta.isin(rutas)].pivot(index=["fecha_apc", "bloque_horario"],
                                                  columns="ruta", values=OBJETIVO)
    panel = panel.reindex(index=base, columns=rutas)
    return panel.dropna() if exigir_completos else panel


def alternativas(n_rutas, flota):
    return np.asarray([a for a in product(range(flota + 1), repeat=n_rutas) if sum(a) <= flota])


def consecuencias(demanda, base, asignacion, config):
    demanda, base, asignacion = (np.asarray(a, dtype=float) for a in (demanda, base, asignacion))
    if (demanda.ndim != 1 or demanda.shape != base.shape or base.shape != asignacion.shape
            or not all(np.isfinite(a).all() and (a >= 0).all() for a in (demanda, base, asignacion))
            or not np.equal(asignacion, np.floor(asignacion)).all() or asignacion.sum() > config.flota):
        raise ValueError("Demanda, capacidad o asignación inválida.")
    capacidad_extra = asignacion * config.capacidad
    base_atendida = np.minimum(demanda, base)
    extra = np.minimum(demanda - base_atendida, capacidad_extra)
    atendida = float((base_atendida + extra).sum())
    pendiente = float(demanda.sum() - atendida)
    ociosa = float((capacidad_extra - extra).sum())
    costo = float(asignacion.sum() * config.costo)
    recompensa = config.beneficio * extra.sum() - config.penal_faltante * pendiente - costo - config.penal_ociosa * ociosa
    return {"recompensa": float(recompensa), "demanda": float(demanda.sum()), "atendida": atendida,
            "adicional": float(extra.sum()), "sin_atender": pendiente, "ociosa": ociosa,
            "costo": costo, "vehiculos": int(asignacion.sum())}


class EntornoBandit:
    def __init__(self, matriz, capacidad_base, config):
        self._demanda = np.asarray(matriz, dtype=float).copy()
        self.base = np.asarray(capacidad_base, dtype=float).copy()
        self.config = config
        if (self._demanda.ndim != 2 or not len(self._demanda)
                or self.base.shape != (self._demanda.shape[1],)
                or not np.isfinite(self._demanda).all() or (self._demanda < 0).any()
                or not np.isfinite(self.base).all() or (self.base < 0).any()):
            raise ValueError("Se requieren escenarios completos y capacidades base válidas.")
        self.acciones = alternativas(len(self.base), config.flota)
        self.acciones.setflags(write=False)
        self.ronda = len(self._demanda)

    def reset(self):
        self.ronda = 0
        return {"ronda": self.ronda, "n_acciones": len(self.acciones)}

    def step(self, accion):
        if self.ronda >= len(self._demanda):
            raise RuntimeError("Episodio terminado. Usa reset().")
        if (isinstance(accion, bool) or not isinstance(accion, Integral)
                or not 0 <= accion < len(self.acciones)):
            raise ValueError("Índice de acción inválido.")
        auditoria = consecuencias(self._demanda[self.ronda], self.base, self.acciones[accion], self.config)
        self.ronda += 1
        terminado = self.ronda == len(self._demanda)
        return {"ronda": self.ronda, "n_acciones": len(self.acciones)}, auditoria["recompensa"], terminado, auditoria

class Agente:
    """La decisión usa el conteo, las medias y su generador aleatorio privado."""

    def __init__(self, estrategia, parametro, n_acciones, semilla):
        if estrategia not in ("epsilon", "ucb", "aleatoria"):
            raise ValueError("Estrategia desconocida.")
        if not np.isfinite(parametro) or parametro < 0 or (estrategia == "epsilon" and parametro > 1):
            raise ValueError("Parámetro de exploración inválido.")
        self.estrategia = estrategia
        self.parametro = parametro
        self.rng = np.random.default_rng(semilla)
        self.n = np.zeros(n_acciones, dtype=int)
        self.q = np.zeros(n_acciones)

    def mejor(self):
        exploradas = np.flatnonzero(self.n)
        if not len(exploradas):
            raise RuntimeError("Todavía no se ha observado ningún brazo.")
        return int(exploradas[np.argmax(self.q[exploradas])])

    def elegir(self):
        if self.estrategia == "aleatoria" or (self.estrategia == "epsilon" and self.rng.random() < self.parametro):
            return int(self.rng.integers(len(self.q)))
        pendientes = np.flatnonzero(self.n == 0)
        if self.estrategia == "ucb" and len(pendientes):
            return int(self.rng.choice(pendientes))
        indices = self.q
        if self.estrategia == "ucb":
            indices = self.q + self.parametro * np.sqrt(np.log(self.n.sum() + 1) / self.n)
        return int(self.rng.choice(np.flatnonzero(indices == indices.max())))

    def actualizar(self, accion, recompensa):
        self.n[accion] += 1
        self.q[accion] += (recompensa - self.q[accion]) / self.n[accion]


def tabla_consecuencias(panel, base, config):
    """Referencia externa de evaluación, nunca disponible para elegir durante el ajuste."""
    acciones = alternativas(panel.shape[1], config.flota)
    return [[consecuencias(demanda, base, a, config) for a in acciones] for demanda in np.asarray(panel)]


def episodios(panel, base, config, estrategia, parametro, semilla, rondas=240):
    """Generador de pasos para el cuaderno y la demostración."""
    rng_escenarios = np.random.default_rng(np.random.SeedSequence([semilla, 0]))
    indices = rng_escenarios.integers(len(panel), size=rondas)
    entorno = EntornoBandit(np.asarray(panel)[indices], base, config)
    obs = entorno.reset()
    agente = Agente(estrategia, parametro, obs["n_acciones"], np.random.SeedSequence([semilla, 1]))
    for indice in indices:
        accion = agente.elegir()
        obs, recompensa, terminado, auditoria = entorno.step(accion)
        agente.actualizar(accion, recompensa)
        yield {"ronda": obs["ronda"], "escenario": int(indice), "accion": accion,
               "terminado": terminado, **auditoria, "q": agente.q.copy(), "n": agente.n.copy(),
               "recomendada": agente.mejor()}


def consulta_politica(raiz):
    """Leer la política persistida, sin aprendizaje ni acceso a diciembre."""
    return json.loads((Path(raiz) / "outputs/models/bandit_policy.json").read_text(encoding="utf-8"))


def demostracion(raiz, estrategia="epsilon", parametro=None, config=None, semilla=42, rondas=20):
    politica = consulta_politica(raiz)
    principal = Configuracion(**politica["entorno"])
    config = principal if config is None else config
    if parametro is None:
        if config != principal and estrategia != "aleatoria":
            raise ValueError("Indica un parámetro de exploración para los nuevos supuestos.")
        parametro = politica["hiperparametros"].get(estrategia, 0)
    if isinstance(rondas, bool) or not isinstance(rondas, Integral) or rondas < 1:
        raise ValueError("Rondas debe ser un entero positivo.")
    panel = escenarios(leer_bandit(raiz, "calibration"), politica["rutas"])
    acciones = alternativas(panel.shape[1], config.flota)
    for paso in episodios(panel, politica["capacidad_base"], config, estrategia, parametro, semilla, rondas):
        yield paso | {"asignacion": dict(zip(politica["rutas"], acciones[paso["accion"]].tolist())),
                      "asignacion_recomendada": dict(zip(politica["rutas"], acciones[paso["recomendada"]].tolist()))}
