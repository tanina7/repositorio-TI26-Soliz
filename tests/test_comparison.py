"""Aceptación de la comparación integral, sin reajustar modelos."""
import json
import unittest
from hashlib import sha256
from inspect import signature
from pathlib import Path

import nbformat
import numpy as np
import pandas as pd
from PIL import Image

from bandit import consulta_politica, demostracion
from hierarchical import consultar_ruta, explorar_corte
from supervised import estimar_ascensos

RAIZ = Path(__file__).resolve().parents[1]
METRICAS = RAIZ / "outputs/metrics"


class ComparacionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resumen = json.loads((METRICAS / "model_comparison_summary.json").read_text(encoding="utf-8"))
        cls.tabla = pd.read_csv(METRICAS / "integrated_results.csv")

    def test_integridad_datos_modelos_y_referencias(self):
        huellas = self.resumen["sha256_entradas"]
        self.assertEqual(huellas["data/raw/capital_metro_muestra_2021.csv"],
                         "d33b7eaf505424ace66fa9c5571cbbc9fbe51635abcc70f3641c8ed24ff7ef18")
        self.assertEqual(set(huellas), {
            "data/raw/capital_metro_muestra_2021.csv",
            *{p.relative_to(RAIZ).as_posix() for p in (RAIZ / "data/processed").glob("*.csv")},
            *{p.relative_to(RAIZ).as_posix() for p in (RAIZ / "outputs/models").glob("*.*")},
        })
        for p, huella in huellas.items():
            self.assertEqual(sha256((RAIZ / p).read_bytes()).hexdigest(), huella, p)
        for referencias in self.resumen["fuentes"].values():
            for p in referencias.values() if isinstance(referencias, dict) else [referencias]:
                self.assertTrue((RAIZ / p).is_file(), p)

    def test_tabla_integrada_contra_cada_fuente(self):
        fuentes = {
            "supervisado": ("supervised_model_comparison.csv", ["modelo","conjunto"]),
            "clustering": ("unsupervised_model_comparison.csv", ["metodo","k"]),
            "bandit": ("bandit_strategy_comparison.csv", ["estrategia"]),
        }
        self.assertEqual(set(self.tabla.enfoque), set(fuentes))
        self.assertFalse(self.tabla.duplicated(["enfoque","algoritmo","metrica","contexto","conjunto"]).any())
        self.assertTrue(np.isfinite(self.tabla.valor).all())
        for enfoque,(archivo,llaves) in fuentes.items():
            referencia = pd.read_csv(METRICAS / archivo).set_index(llaves)
            filas = self.tabla.loc[self.tabla.enfoque.eq(enfoque)]
            for fila in filas.itertuples(index=False):
                self.assertEqual(fila.fuente, f"outputs/metrics/{archivo}")
                clave = ((fila.algoritmo, fila.conjunto) if enfoque == "supervisado" else
                         (fila.algoritmo, int(fila.contexto.split()[0])) if enfoque == "clustering" else fila.algoritmo)
                np.testing.assert_allclose(fila.valor, referencia.loc[clave, fila.metrica], rtol=1e-10)
        self.assertEqual(len(self.tabla), 279)
        self.assertNotIn("puntuacion_global", self.resumen)

    def test_figuras_y_notebooks_obligatorios(self):
        referencias = self.resumen["fuentes"]["figuras"]
        self.assertEqual(len(referencias), 10)
        for figura in referencias.values():
            with Image.open(RAIZ / figura) as img:
                self.assertGreaterEqual(min(img.info["dpi"]), 299)
                img.verify()
        archivos = sorted((RAIZ / "notebooks").glob("*.ipynb"))
        self.assertEqual(len(archivos), 6)
        for p in archivos:
            nb = nbformat.read(p, as_version=4)
            nbformat.validate(nb)
            codigo = [c for c in nb.cells if c.cell_type == "code"]
            self.assertTrue(codigo, p)
            self.assertEqual([c.execution_count for c in codigo], list(range(1,len(codigo)+1)), p)
            self.assertFalse(any(o.output_type == "error" for c in codigo for o in c.outputs), p)

    def test_firmas_del_plan_dashboard(self):
        self.assertEqual(list(signature(estimar_ascensos).parameters), ["modelo","ruta","hora","dia_semana","mes"])
        self.assertEqual(list(signature(consultar_ruta).parameters), ["raiz","ruta","vecinos"])
        self.assertEqual(list(signature(explorar_corte).parameters), ["raiz","altura"])
        self.assertEqual(list(signature(consulta_politica).parameters), ["raiz"])
        self.assertEqual(list(signature(demostracion).parameters),
                         ["raiz","estrategia","parametro","config","semilla","rondas"])
