"""Pruebas de aceptación para los resultados supervisados."""

import json
import unittest
from hashlib import sha256
from pathlib import Path

import joblib
import nbformat
import numpy as np
import pandas as pd
from PIL import Image

from supervised import (
    CLAVE, OBJETIVO, PREDICTORES, ajustar_referencias, estimar_ascensos,
    leer_particion, metricas, predecir_referencias,
)


class SupervisadoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raiz = Path(__file__).resolve().parents[1]
        cls.salida = cls.raiz / "outputs/metrics"
        cls.resumen = json.loads((cls.salida / "supervised_summary.json").read_text(encoding="utf-8"))
        cls.seleccion = json.loads((cls.salida / "supervised_selection.json").read_text(encoding="utf-8"))
        cls.partes = {n: leer_particion(cls.raiz, n) for n in ["train", "validation", "test"]}
        cls.modelo = joblib.load(cls.raiz / "outputs/models/decision_tree_pipeline.joblib")
        cls.pred = pd.read_csv(cls.salida / "supervised_test_predictions.csv", parse_dates=["fecha_apc"])

    def test_hash_y_particiones(self):
        csv = self.raiz / "data/raw/capital_metro_muestra_2021.csv"
        self.assertEqual(sha256(csv.read_bytes()).hexdigest(),
                         "d33b7eaf505424ace66fa9c5571cbbc9fbe51635abcc70f3641c8ed24ff7ef18")
        train, val, test = self.partes.values()
        self.assertLess(train.fecha_apc.max(), val.fecha_apc.min())
        self.assertLess(val.fecha_apc.max(), test.fecha_apc.min())
        self.assertFalse(pd.concat(self.partes.values()).duplicated(CLAVE).any())
        self.assertEqual(list(self.modelo.feature_names_in_), PREDICTORES)
        self.assertEqual(self.resumen["predictores"], PREDICTORES)
        self.assertNotIn(OBJETIVO, self.modelo.feature_names_in_)
        fechas = self.resumen["particiones"]["ajuste_final"]["fechas"]
        self.assertEqual(fechas, sorted(set(pd.concat([train, val]).fecha_apc.dt.strftime("%Y-%m-%d"))))
        self.assertEqual(self.modelo.named_steps["arbol"].tree_.n_node_samples[0], len(train) + len(val))

    def test_seleccion_y_flujo_sin_prueba(self):
        for nombre, llave in [("train", "fechas_ajuste_busqueda"),
                              ("validation", "fechas_validacion_busqueda")]:
            esperado = sorted(set(self.partes[nombre].fecha_apc.dt.strftime("%Y-%m-%d")))
            self.assertEqual(sorted(self.seleccion[llave]), esperado)
        busqueda = pd.read_csv(self.salida / "supervised_hyperparameter_search.csv")
        self.assertEqual(len(busqueda), self.seleccion["candidatos"])
        self.assertFalse(any("test" in c for c in busqueda.columns))
        self.assertAlmostEqual(busqueda.validation_MAE.min(), self.seleccion["resultados_seleccionados"]["validation_MAE"])
        self.assertEqual(self.resumen["parametros_seleccionados"], self.seleccion["parametros"])
        for k, v in self.seleccion["parametros"].items():
            self.assertEqual(self.modelo.named_steps["arbol"].get_params()[k], v)
        fuente = self.raiz / "notebooks/03_supervised_model.ipynb"
        nb = nbformat.read(fuente, as_version=4)
        codigo = "\n".join(c.source for c in nb.cells if c.cell_type == "code")
        puntos = [codigo.index(x) for x in [
            "ajustar_arbol(train, **parametros)", "assert seleccion == seleccion_congelada",
            "ajustar_arbol(ajuste_final, **seleccion)", 'leer_particion(raiz, "test")']]
        self.assertEqual(puntos, sorted(puntos))
        self.assertNotIn("ajustar_arbol(prueba", codigo)

    def test_predicciones_y_metricas(self):
        test = self.partes["test"]
        pd.testing.assert_frame_equal(self.pred[["ruta", "fecha_apc", "hora"]],
                                      test[["ruta", "fecha_apc", "hora"]])
        np.testing.assert_array_equal(self.pred.demanda_real, test[OBJETIVO])
        predicha = self.modelo.predict(test[PREDICTORES])
        self.assertTrue(np.isfinite(predicha).all() and (predicha >= 0).all())
        np.testing.assert_allclose(predicha, self.pred.demanda_predicha, atol=1e-8)
        np.testing.assert_allclose(test[OBJETIVO] - predicha, self.pred.residuo, atol=1e-8)
        ajuste = pd.concat([self.partes["train"], self.partes["validation"]])
        referencias = predecir_referencias(ajustar_referencias(ajuste), test)
        for nombre, valores in referencias.items():
            np.testing.assert_allclose(valores, self.pred[f"pred_{nombre}"], atol=1e-8)
        metricas_guardadas = {f["modelo"]: f for f in self.resumen["metricas"] if f["conjunto"] == "prueba"}
        for nombre, valores in {**referencias, "arbol_final": self.pred.demanda_predicha}.items():
            for clave, valor in metricas(self.pred.demanda_real, valores).items():
                self.assertAlmostEqual(valor, metricas_guardadas[nombre][clave], places=7)

    def test_desconocidas_y_demostracion(self):
        fila = self.partes["test"][PREDICTORES].iloc[[0]].assign(ruta=99999, dia_semana=2)
        self.assertTrue(np.isfinite(self.modelo.predict(fila)).all())
        ejemplo = estimar_ascensos(self.modelo, 300, 7, 2, 12)
        self.assertEqual(ejemplo["fin_semana"], 0)
        self.assertEqual(ejemplo["bloques_historicos"], 0)
        self.assertEqual(len(ejemplo["avisos"]), 3)
        self.assertEqual(estimar_ascensos(self.modelo, 300, 7, 6, 12)["fin_semana"], 1)
        for entrada in [(99999, 7, 2, 12), (300, 8, 2, 12), (300, 7, 7, 12),
                        (300, 7, 2, 6), (300, True, 2, 12), ("300", 7, 2, 12)]:
            with self.subTest(entrada=entrada), self.assertRaises(ValueError):
                estimar_ascensos(self.modelo, *entrada)

    def test_graficos_y_cuaderno_ejecutado(self):
        imagenes = list((self.raiz / "outputs/figures/supervised").glob("*.png"))
        self.assertEqual(len(imagenes), 10)
        for imagen in imagenes:
            with Image.open(imagen) as archivo:
                self.assertGreaterEqual(min(archivo.info["dpi"]), 299)
                archivo.verify()
        nb = nbformat.read(self.raiz / "notebooks/03_supervised_model.ipynb", as_version=4)
        nbformat.validate(nb)
        celdas = [c for c in nb.cells if c.cell_type == "code"]
        self.assertEqual([c.execution_count for c in celdas], list(range(1, len(celdas) + 1)))
        self.assertFalse(any(o.output_type == "error" for c in celdas for o in c.outputs))
