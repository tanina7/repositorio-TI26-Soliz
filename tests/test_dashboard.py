"""Pruebas funcionales del dashboard local."""
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import joblib
from streamlit.testing.v1 import AppTest

from dashboard.components import formato
from dashboard.loaders import metrica
from dashboard.views.dataset import datos_dashboard, filtrar
from hierarchical import consultar_ruta
from supervised import estimar_ascensos

RAIZ = Path(__file__).resolve().parents[1]


class DashboardTest(unittest.TestCase):
    def abrir(self, pagina="Inicio"):
        app = AppTest.from_file(RAIZ / "app.py", default_timeout=60).run()
        if pagina != "Inicio":
            app.sidebar.radio[0].set_value(pagina).run()
        self.assertFalse(list(app.exception))
        self.assertFalse(list(app.error))
        return app

    def test_seis_paginas_y_modo_exposicion(self):
        app = self.abrir()
        traza = metrica("model_comparison_summary")["trazabilidad"]
        normal = {m.label: m.value for m in app.metric}
        self.assertEqual(normal["Eventos originales"], formato(traza["eventos_originales"]))
        app.sidebar.toggle[0].set_value(True).run()
        self.assertEqual(normal, {m.label: m.value for m in app.metric})
        for opcion in app.sidebar.radio[0].options[1:]:
            pagina = opcion.split(maxsplit=1)[-1]
            with self.subTest(pagina=pagina):
                app.sidebar.radio[0].set_value(pagina).run()
                self.assertFalse(list(app.exception))
                self.assertFalse(list(app.error))

    def test_filtros_y_combinacion_ausente(self):
        datos = datos_dashboard()
        self.assertTrue(filtrar(datos, {"ruta":[300]}).ruta.eq(300).all())
        self.assertTrue(filtrar(datos, {"hora":[0]}).empty)
        app = self.abrir("Dataset y análisis exploratorio")
        app.multiselect(key="exploracion_mes").set_value([7])
        fecha = next(f for f in app.multiselect(key="exploracion_fecha_apc").options if f.startswith("2021-12"))
        app.multiselect(key="exploracion_fecha_apc").set_value([fecha]).run()
        self.assertTrue(any("No hay observaciones" in i.value for i in app.info))
        app.button(key="restablecer_exploracion").click().run()
        self.assertEqual(app.multiselect(key="exploracion_mes").value, [])
        self.assertEqual(app.multiselect(key="exploracion_fecha_apc").value, [])

    def test_prediccion_y_consulta(self):
        app = self.abrir("Predicción de demanda")
        next(s for s in app.selectbox if s.label=="Ruta").set_value(300)
        next(s for s in app.selectbox if s.label=="Día de la semana").set_value(2)
        next(s for s in app.selectbox if s.label=="Mes").set_value(12)
        next(b for b in app.button if b.label=="Estimar demanda").click().run()
        modelo=joblib.load(RAIZ/"outputs/models/decision_tree_pipeline.joblib")
        esperado=estimar_ascensos(modelo,300,7,2,12)
        self.assertEqual(app.session_state.prediccion_resultado[2],esperado)
        with self.assertRaises(ValueError):
            estimar_ascensos(modelo,99999,7,2,12)
        app.sidebar.radio[0].set_value("Clustering de rutas").run()
        asignaciones=RAIZ/"outputs/metrics/clustering_assignments.csv"
        antes=sha256(asignaciones.read_bytes()).hexdigest()
        self.assertEqual(next(m for m in app.metric if m.label=="Grupo").value,str(consultar_ruta(RAIZ,17)["grupo"]))
        next(s for s in app.slider if s.label=="Altura de corte").set_value(0.0).run()
        self.assertEqual(antes,sha256(asignaciones.read_bytes()).hexdigest())

    def test_simulacion_progreso_reinicio_y_flota(self):
        app=self.abrir("Simulación Multi-Armed Bandits")
        def boton(texto):
            return next(b for b in app.button if b.label==texto)
        def entrada(texto):
            return next(n for n in app.number_input if n.label==texto)
        entrada("Rondas").set_value(3).run()
        boton("Iniciar nueva simulación").click().run()
        boton("Avanzar una ronda").click().run()
        self.assertEqual(len(app.session_state["simulacion_bandit"]["historial"]),1)
        app.sidebar.toggle[0].set_value(True).run()
        self.assertEqual(len(app.session_state["simulacion_bandit"]["historial"]),1)
        entrada("Semilla").set_value(99).run()
        self.assertTrue(boton("Avanzar una ronda").disabled)
        entrada("Semilla").set_value(42).run()
        boton("Ejecutar rondas restantes").click().run()
        pasos=app.session_state["simulacion_bandit"]["historial"]
        self.assertEqual(len(pasos),3)
        self.assertTrue(all(sum(p["asignacion"].values())<=2 for p in pasos))
        self.assertTrue(boton("Avanzar una ronda").disabled)
        boton("Reiniciar").click().run()
        self.assertNotIn("simulacion_bandit",app.session_state)
        next(s for s in app.slider if s.label=="Flota adicional").set_value(0).run()
        self.assertTrue(boton("Iniciar nueva simulación").disabled)
        next(c for c in app.checkbox if "Confirmo" in c.label).check().run()
        boton("Iniciar nueva simulación").click().run()
        boton("Avanzar una ronda").click().run()
        self.assertEqual(app.session_state["simulacion_bandit"]["historial"][0]["vehiculos"],0)
        self.assertFalse(list(app.exception))
        self.assertFalse(list(app.error))

    def test_artefacto_ausente_e_integridad(self):
        with patch("dashboard.views.home.metrica",side_effect=FileNotFoundError("artefacto de prueba")):
            app=AppTest.from_file(RAIZ/"app.py",default_timeout=45).run()
            self.assertFalse(list(app.exception))
            self.assertTrue(any("Falta el archivo local" in e.value for e in app.error))
        for p, huella in metrica("model_comparison_summary")["sha256_entradas"].items():
            self.assertEqual(sha256((RAIZ/p).read_bytes()).hexdigest(),huella,p)
