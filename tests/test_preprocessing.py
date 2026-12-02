"""Controles de aceptación de las exportaciones de la Fase 3."""

import json
import unittest
from hashlib import sha256
from pathlib import Path

import pandas as pd


class PreprocesamientoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raiz = Path(__file__).resolve().parents[1]
        cls.archivo = cls.raiz / "data/raw/capital_metro_muestra_2021.csv"
        cls.original = pd.read_csv(cls.archivo)
        cls.resumen = json.loads(
            (cls.raiz / "outputs/metrics/preprocessing_summary.json").read_text(encoding="utf-8")
        )
        cls.tablas = {
            nombre: pd.read_csv(cls.raiz / f"data/processed/{nombre}.csv")
            for nombre in cls.resumen["tablas"]
        }
        cls.clave = ["ruta", "fecha_apc", "bloque_horario"]

    def test_original_y_esquemas(self):
        self.assertEqual(sha256(self.archivo.read_bytes()).hexdigest(),
                         "d33b7eaf505424ace66fa9c5571cbbc9fbe51635abcc70f3641c8ed24ff7ef18")
        self.assertEqual(len(self.tablas), 9)
        for nombre, tabla in self.tablas.items():
            with self.subTest(tabla=nombre):
                self.assertEqual(len(tabla), self.resumen["tablas"][nombre]["filas"])
                self.assertListEqual(list(tabla.columns), self.resumen["tablas"][nombre]["columnas"])

    def test_claves_observadas_y_ascensos_se_reconstruyen_desde_el_csv(self):
        datos = self.original
        excluidos = self.tablas["exclusiones_eventos"]
        self.assertTrue(excluidos.fila_csv.is_unique)
        self.assertTrue(excluidos.motivos.notna().all())
        admitidos = datos.loc[~(datos.index + 2).isin(excluidos.fila_csv)].copy()
        self.assertTrue(admitidos.current_route_id.between(1, 65535).all())
        self.assertTrue(excluidos.current_route_id.eq(0).all())
        self.assertEqual(int(datos.ons.sum()), int(admitidos.ons.sum() + excluidos.ons.sum()))
        fecha = pd.to_datetime(admitidos.apc_date_time.astype(str), format="%Y%m%d%H%M%S")
        esperado = admitidos.assign(
            ruta=admitidos.current_route_id,
            fecha_apc=fecha.dt.normalize().dt.strftime("%Y-%m-%d %H:%M:%S"),
            bloque_horario=fecha.dt.floor("h").dt.strftime("%Y-%m-%d %H:%M:%S"),
        ).groupby(self.clave).ons.agg(passenger_demand="sum", eventos_observados="size")
        for nombre in ("supervised_dataset", "bandit_demand"):
            tabla = self.tablas[nombre]
            self.assertFalse(tabla.duplicated(self.clave).any())
            self.assertTrue(tabla.passenger_demand.ge(0).all())
            pd.testing.assert_frame_equal(
                tabla.set_index(self.clave)[list(esperado.columns)].sort_index(), esperado
            )

    def test_particiones_y_predictores(self):
        tablas = [self.tablas[f"supervised_{p}"] for p in ("train", "validation", "test")]
        fechas = [set(t.fecha_apc) for t in tablas]
        self.assertEqual([len(f) for f in fechas], [17, 3, 4])
        self.assertLess(max(fechas[0]), min(fechas[1]))
        self.assertLess(max(fechas[1]), min(fechas[2]))
        pd.testing.assert_frame_equal(
            pd.concat(tablas).sort_values(self.clave).reset_index(drop=True),
            self.tablas["supervised_dataset"].sort_values(self.clave).reset_index(drop=True),
        )
        self.assertEqual(self.resumen["supervisado"]["predictoras"],
                         ["ruta", "hora", "dia_semana", "mes", "fin_semana"])

    def test_perfiles_y_bandit(self):
        perfiles = self.tablas["clustering_profiles"]
        self.assertTrue(perfiles.ruta.is_unique)
        for hora in ("07", "11", "17", "21"):
            self.assertEqual(perfiles[f"media_{hora}"].isna().tolist(),
                             perfiles[f"bloques_{hora}"].eq(0).tolist())
        claves = self.resumen["clustering"]["caracteristicas_propuestas"]
        self.assertTrue(perfiles.loc[perfiles.elegible_clustering, claves].notna().all().all())
        cal = self.tablas["bandit_calibration"]
        eva = self.tablas["bandit_evaluation"]
        self.assertLess(cal.fecha_apc.max(), eva.fecha_apc.min())
        pd.testing.assert_frame_equal(
            pd.concat([cal, eva]).sort_values(self.clave).reset_index(drop=True),
            self.tablas["bandit_demand"].sort_values(self.clave).reset_index(drop=True),
        )
        elegibles = cal.loc[cal.elegible_bandit].groupby("ruta")
        self.assertTrue(elegibles.size().ge(12).all())
        self.assertTrue(elegibles.hora.value_counts().unstack(fill_value=0).ge(2).all().all())
        self.assertTrue(elegibles.fin_semana.value_counts().unstack(fill_value=0).ge(2).all().all())
        self.assertEqual(set(eva.loc[eva.elegible_bandit].ruta) - set(elegibles.groups), set())
