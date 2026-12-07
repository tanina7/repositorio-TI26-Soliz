"""Pruebas de aceptación del clustering jerárquico de rutas."""

import json
import unittest
from hashlib import sha256
from pathlib import Path

import joblib
import nbformat
import numpy as np
import pandas as pd
from PIL import Image
from scipy.cluster.hierarchy import cut_tree, is_valid_linkage
from scipy.spatial.distance import pdist, squareform
from sklearn.metrics import (
    adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score, silhouette_score,
)

from hierarchical import PRINCIPALES, consultar_ruta, elegibilidad, explorar_corte


class ClusteringTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raiz = Path(__file__).resolve().parents[1]
        salida = cls.raiz / "outputs/metrics"
        modelos = cls.raiz / "outputs/models"
        cls.resumen = json.loads((salida / "unsupervised_summary.json").read_text(encoding="utf-8"))
        cls.perfiles = pd.read_csv(cls.raiz / "data/processed/clustering_profiles.csv").set_index("ruta")
        cls.asignaciones = pd.read_csv(salida / "clustering_assignments.csv").set_index("ruta")
        cls.grupos = pd.read_csv(salida / "cluster_profiles.csv").set_index("grupo")
        cls.comparacion = pd.read_csv(salida / "unsupervised_model_comparison.csv")
        cls.estabilidad = pd.read_csv(salida / "clustering_stability.csv")
        cls.escalador = joblib.load(modelos / "clustering_scaler.joblib")
        cls.enlace = np.load(modelos / "hierarchical_linkage.npy", allow_pickle=False)

    def test_integridad_de_las_entradas(self):
        huellas = self.resumen["huellas_entradas"]
        self.assertEqual(huellas["data/raw/capital_metro_muestra_2021.csv"],
                         "d33b7eaf505424ace66fa9c5571cbbc9fbe51635abcc70f3641c8ed24ff7ef18")
        for ruta, huella in huellas.items():
            with self.subTest(ruta=ruta):
                self.assertEqual(sha256((self.raiz / ruta).read_bytes()).hexdigest(), huella)

    def test_asignaciones_y_perfiles(self):
        self.assertTrue(self.asignaciones.index.is_unique)
        self.assertEqual(set(self.asignaciones.index), set(self.perfiles.index))
        elegibles = self.perfiles.index[elegibilidad(self.perfiles)]
        agrupadas = self.asignaciones.grupo.dropna().astype(int)
        self.assertEqual(len(agrupadas), 39)
        self.assertEqual(set(elegibles), set(agrupadas.index))
        self.assertEqual(agrupadas.nunique(), self.resumen["k"])
        excluidas = self.asignaciones.loc[self.asignaciones.grupo.isna()]
        self.assertTrue(excluidas.motivo_cobertura.notna().all())
        self.assertEqual(len(excluidas), 28)
        for grupo, fila in self.grupos.iterrows():
            rutas = agrupadas.index[agrupadas.eq(grupo)]
            self.assertEqual(len(rutas), fila.rutas)
            self.assertEqual(set(map(int, str(fila.integrantes).split("|"))), set(rutas))
            for columna in ("demanda_media", "demanda_desviacion", "media_07", "media_fin_semana"):
                self.assertAlmostEqual(self.perfiles.loc[rutas, columna].mean(), fila[columna], places=7)

    def test_escalador_distancias_enlace_y_metricas(self):
        orden = self.resumen["orden_rutas"]
        caracteristicas = self.resumen["caracteristicas"]
        self.assertEqual(caracteristicas, PRINCIPALES)
        self.assertListEqual(list(self.escalador.feature_names_in_), PRINCIPALES)
        x = self.escalador.transform(self.perfiles.loc[orden, caracteristicas])
        self.assertTrue(np.isfinite(x).all())
        np.testing.assert_allclose(x.mean(axis=0), 0, atol=1e-12)
        np.testing.assert_allclose(x.std(axis=0), 1, atol=1e-12)
        matriz = squareform(pdist(x))
        self.assertTrue((matriz >= 0).all())
        np.testing.assert_allclose(matriz, matriz.T)
        np.testing.assert_allclose(np.diag(matriz), 0)
        self.assertEqual(self.enlace.shape, (len(orden) - 1, 4))
        self.assertTrue(is_valid_linkage(self.enlace))
        y = self.asignaciones.loc[orden, "grupo"].astype(int)
        z = cut_tree(self.enlace, n_clusters=self.resumen["k"]).ravel()
        self.assertEqual(adjusted_rand_score(y, z), 1)
        for nombre, valor in [
            ("silhouette", silhouette_score(x, y)),
            ("davies_bouldin", davies_bouldin_score(x, y)),
            ("calinski_harabasz", calinski_harabasz_score(x, y)),
        ]:
            self.assertAlmostEqual(valor, self.resumen["metricas"][nombre])
        self.assertEqual(len(self.comparacion), 28)
        self.assertEqual(len(self.estabilidad.loc[self.estabilidad.familia.eq("sin una fecha")]), 24)

    def test_demostracion(self):
        orden = self.resumen["orden_rutas"]
        ejemplo = consultar_ruta(self.raiz, orden[0])
        self.assertEqual(ejemplo["grupo"], self.asignaciones.loc[orden[0], "grupo"])
        self.assertIn(orden[0], ejemplo["integrantes"])
        self.assertEqual(ejemplo["perfil_horario"].shape, (4, 2))
        self.assertNotIn(orden[0], ejemplo["vecinos"].index)
        self.assertTrue(ejemplo["vecinos"].is_monotonic_increasing)
        for ruta in (True, "1", 99999, self.asignaciones.index[self.asignaciones.grupo.isna()][0]):
            with self.subTest(ruta=ruta), self.assertRaises(ValueError):
                consultar_ruta(self.raiz, ruta)
        with self.assertRaises(ValueError):
            consultar_ruta(self.raiz, orden[0], 0)
        for altura in (-1, np.nan, np.inf, True, "2"):
            with self.subTest(altura=altura), self.assertRaises(ValueError):
                explorar_corte(self.raiz, altura)
        if self.resumen["altura"] is not None:
            corte = explorar_corte(self.raiz, self.resumen["altura"])
            self.assertEqual(corte["cantidad_grupos"], self.resumen["k"])
            self.assertEqual(adjusted_rand_score(corte["asignaciones_exploratorias"],
                                                 self.asignaciones.loc[orden, "grupo"]), 1)

    def test_graficos_y_cuaderno(self):
        rutas = sorted((self.raiz / "outputs/figures/unsupervised").glob("*.png"))
        self.assertEqual(len(rutas), 12)
        for ruta in rutas:
            with Image.open(ruta) as imagen:
                self.assertGreaterEqual(min(imagen.info["dpi"]), 299)
                imagen.verify()
        nb = nbformat.read(self.raiz / "notebooks/04_unsupervised_model.ipynb", as_version=4)
        nbformat.validate(nb)
        celdas = [c for c in nb.cells if c.cell_type == "code"]
        self.assertEqual([c.execution_count for c in celdas], list(range(1, len(celdas) + 1)))
        self.assertFalse(any(o.output_type == "error" for c in celdas for o in c.outputs))
