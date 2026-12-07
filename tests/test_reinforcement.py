"""Controles de aceptación del simulador y sus resultados congelados."""
import json
import unittest
from hashlib import sha256
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
from PIL import Image

from bandit import (Agente, Configuracion, EntornoBandit, alternativas, consecuencias, consulta_politica,
                    demostracion, dividir_calibracion, episodios, escenarios, leer_bandit, rutas_elegibles,
                    seleccionar_rutas, tabla_consecuencias)

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "outputs/metrics"


class BanditTest(unittest.TestCase):
    def test_entorno_y_recompensa_manual(self):
        config = Configuracion()
        modelo = EntornoBandit([[70, 20, 42]], [40, 20, 40], config)
        self.assertEqual(modelo.reset(), {"ronda": 0, "n_acciones": 10})
        self.assertEqual(len(alternativas(3, 2)), 10)
        self.assertTrue((modelo.acciones.sum(axis=1) <= 2).all())
        for accion in (-1, 10, True, 1.5):
            with self.assertRaises(ValueError):
                modelo.step(accion)
        a = int(np.flatnonzero((modelo.acciones == [1, 0, 0]).all(axis=1))[0])
        obs, r, fin, detalle = modelo.step(a)
        self.assertEqual(obs, {"ronda": 1, "n_acciones": 10})
        self.assertEqual(r, 6)
        self.assertEqual(detalle["atendida"], 130)
        self.assertEqual(detalle["sin_atender"], 2)
        self.assertEqual(detalle["ociosa"], 0)
        self.assertTrue(fin)
        with self.assertRaises(RuntimeError):
            modelo.step(a)
        with self.assertRaises(ValueError):
            consecuencias([70, 20, 42], [40, 20, 40], [1, 1, 1], config)
        sin_faltantes = [1, 2, 3]
        self.assertGreater(consecuencias(sin_faltantes, [5, 5, 5], [0, 0, 0], config)["recompensa"],
                           consecuencias(sin_faltantes, [5, 5, 5], [1, 0, 0], config)["recompensa"])

    def test_agentes_y_semillas(self):
        epsilon = Agente("epsilon", 0.1, 2, 42)
        epsilon.actualizar(0, 2)
        epsilon.actualizar(0, 6)
        epsilon.actualizar(0, 1)
        self.assertEqual(epsilon.q.tolist(), [3, 0])
        ucb = Agente("ucb", 5, 3, 42)
        acciones = []
        for _ in range(3):
            accion = ucb.elegir()
            acciones.append(accion)
            ucb.actualizar(accion, 1)
        self.assertCountEqual(acciones, range(3))
        def registro(algoritmo):
            return list(episodios([[8, 4], [2, 17]], [1, 2], Configuracion(), algoritmo, 0.1, 42, 20))
        uno, dos = registro("epsilon"), registro("epsilon")
        np.testing.assert_array_equal([p["q"] for p in uno], [p["q"] for p in dos])
        self.assertEqual([p["accion"] for p in uno], [p["accion"] for p in dos])
        self.assertEqual([p["escenario"] for p in uno], [p["escenario"] for p in registro("ucb")])
        self.assertTrue(uno[-1]["terminado"])

    def test_calibracion_y_cobertura_sin_imputar(self):
        cal = leer_bandit(RAIZ, "calibration")
        eve = leer_bandit(RAIZ, "evaluation")
        ajuste, valida = dividir_calibracion(cal)
        self.assertLess(ajuste.fecha_apc.max(), valida.fecha_apc.min())
        self.assertLess(cal.fecha_apc.max(), eve.fecha_apc.min())
        self.assertEqual(len(rutas_elegibles(cal)), 39)
        politica = consulta_politica(RAIZ)
        self.assertEqual(politica["rutas"], seleccionar_rutas(ajuste))
        self.assertEqual(politica["capacidad_base"], (escenarios(ajuste, politica["rutas"]).median() * .75).tolist())
        ruta = politica["rutas"][0]
        borrada = eve.drop(eve.loc[eve.ruta.eq(ruta)].index[0])
        completa = escenarios(eve, politica["rutas"])
        incompleta = escenarios(borrada, politica["rutas"], exigir_completos=False)
        self.assertTrue(incompleta[ruta].isna().any())
        self.assertEqual(len(escenarios(borrada, politica["rutas"])), len(completa)-1)

    def test_resultados_congelados_y_metricas(self):
        politica = consulta_politica(RAIZ)
        config = Configuracion(**politica["entorno"])
        panel = escenarios(leer_bandit(RAIZ, "evaluation"), politica["rutas"])
        contrafactual = tabla_consecuencias(panel, politica["capacidad_base"], config)
        detalle = pd.read_csv(SALIDA / "bandit_evaluation_results.csv")
        comparacion = pd.read_csv(SALIDA / "bandit_strategy_comparison.csv").set_index("estrategia")
        self.assertEqual(len(detalle), 5 * len(politica["semillas"]) * len(panel))
        for estrategia, estados in politica["congeladas"].items():
            for estado in estados:
                filas = detalle.loc[detalle.estrategia.eq(estrategia) & detalle.semilla.eq(estado["semilla"])]
                self.assertEqual(filas.accion.unique().tolist(), [estado["accion"]])
        for estrategia, tabla in detalle.groupby("estrategia"):
            self.assertAlmostEqual(tabla.recompensa.mean(), comparacion.loc[estrategia, "recompensa_media"])
            self.assertAlmostEqual(tabla.groupby("semilla").recompensa.sum().mean(),
                                   comparacion.loc[estrategia, "recompensa_acumulada"])
        lookup = {str(fecha.date()): i for i, (fecha, _) in enumerate(panel.index)}
        for fila in detalle.itertuples():
            ref = contrafactual[lookup[fila.fecha]][fila.accion]
            self.assertAlmostEqual(fila.recompensa, ref["recompensa"])
            self.assertLessEqual(fila.atendida, fila.demanda)
            self.assertGreaterEqual(fila.sin_atender, 0)
            self.assertGreaterEqual(fila.regret_dinamico, 0)
        self.assertTrue(detalle.loc[detalle.estrategia.eq("oraculo"), "regret_dinamico"].eq(0).all())
        curvas = pd.read_csv(SALIDA / "bandit_learning_curves.csv")
        final = curvas.loc[curvas.terminado].set_index(["estrategia", "semilla"])
        for (estrategia, semilla), filas in curvas.groupby(["estrategia", "semilla"]):
            self.assertAlmostEqual(filas.recompensa.sum(), final.loc[(estrategia, semilla), "recompensa_acumulada"])

    def test_demostracion_archivos_y_notebook(self):
        resultados = json.loads((SALIDA / "reinforcement_summary.json").read_text(encoding="utf-8"))
        huellas = resultados["huellas_entradas"]
        self.assertEqual(huellas["data/raw/capital_metro_muestra_2021.csv"],
                         "d33b7eaf505424ace66fa9c5571cbbc9fbe51635abcc70f3641c8ed24ff7ef18")
        for p, huella in huellas.items():
            self.assertEqual(sha256((RAIZ / p).read_bytes()).hexdigest(), huella)
        pasos = list(demostracion(RAIZ, rondas=3))
        self.assertEqual([p["ronda"] for p in pasos], [1, 2, 3])
        self.assertTrue(pasos[-1]["terminado"])
        self.assertLessEqual(sum(pasos[-1]["asignacion"].values()), 2)
        with self.assertRaises(ValueError):
            list(demostracion(RAIZ, config=Configuracion(flota=1), rondas=3))
        imagenes = list((RAIZ / "outputs/figures/reinforcement").glob("*.png"))
        self.assertEqual(len(imagenes), 12)
        for p in imagenes:
            with Image.open(p) as img:
                self.assertGreaterEqual(min(img.info["dpi"]), 299)
                img.verify()
        nb = nbformat.read(RAIZ / "notebooks/05_reinforcement_learning.ipynb", as_version=4)
        nbformat.validate(nb)
        codigo = [c for c in nb.cells if c.cell_type == "code"]
        self.assertEqual([c.execution_count for c in codigo], list(range(1, len(codigo)+1)))
        fuente = "\n".join(c.source for c in codigo)
        self.assertLess(fuente.index("ruta_politica.write_text"), fuente.index('leer_bandit(raiz, "evaluation")'))
        self.assertNotIn("actualizar(", fuente[fuente.index('leer_bandit(raiz, "evaluation")'):])
