"""Pruebas de integración de la API (FastAPI TestClient).

Las pruebas del historial usan PostgreSQL real si DATABASE_URL está
configurada y la base responde; si no, se omiten (skipped).
"""

import unittest
from unittest.mock import patch

import psycopg2
from fastapi.testclient import TestClient

from src import database, main

cliente = TestClient(main.app)

TODAS = ["minusculas", "mayusculas", "digitos", "simbolos"]


def base_de_datos_disponible():
    try:
        conexion = database.conectar()
        conexion.close()
        return True
    except psycopg2.Error:
        return False


class PruebasCalculo(unittest.TestCase):
    def test_pagina_principal(self):
        respuesta = cliente.get("/")
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn("text/html", respuesta.headers["content-type"])

    def test_calcular_caso_94_con_cuatro_obligatorias(self):
        datos = {"longitud": 12, "clases": TODAS, "obligatorias": TODAS, "velocidad": "1e10"}
        respuesta = cliente.post("/api/calcular", json=datos)
        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["total_contrasenas"], "333061772956016262512640")
        self.assertEqual(cuerpo["total_sin_restricciones"], str(94 ** 12))
        self.assertIsInstance(cuerpo["total_contrasenas"], str)
        self.assertEqual(cuerpo["clasificacion_educativa"], "Aceptable")

    def test_calcular_con_perfil(self):
        datos = {"longitud": 8, "clases": ["minusculas"], "perfil": "offline_rapido"}
        cuerpo = cliente.post("/api/calcular", json=datos).json()
        self.assertEqual(cuerpo["velocidad_intentos_segundo"], str(10 ** 11))
        self.assertIn("offline_rapido", cuerpo["perfil_ataque"])

    def test_configuracion_imposible(self):
        datos = {"longitud": 3, "clases": TODAS, "obligatorias": TODAS}
        cuerpo = cliente.post("/api/calcular", json=datos).json()
        self.assertEqual(cuerpo["total_contrasenas"], "0")
        self.assertIsNone(cuerpo["entropia_bits"])

    def test_errores_comprensibles(self):
        casos = [
            {"longitud": 0, "clases": ["minusculas"]},
            {"longitud": 8, "clases": []},
            {"longitud": 8, "clases": ["inventada"]},
            {"longitud": 8, "clases": ["minusculas"], "velocidad": "-5"},
            {"longitud": 8, "clases": ["minusculas"], "velocidad": "0"},
            {"longitud": 8, "clases": ["minusculas"], "obligatorias": ["digitos"]},
            {"longitud": 8, "clases": ["minusculas"], "perfil": "inventado"},
        ]
        for datos in casos:
            respuesta = cliente.post("/api/calcular", json=datos)
            self.assertEqual(respuesta.status_code, 400, datos)
            self.assertIn("detalle", respuesta.json())

    def test_formato_incorrecto(self):
        respuesta = cliente.post("/api/calcular", json={"longitud": "doce"})
        self.assertEqual(respuesta.status_code, 422)
        self.assertIn("longitud", respuesta.json()["detalle"])

    def test_comparar_usa_el_mismo_analisis(self):
        datos = {
            "escenario_a": {"longitud": 8, "clases": ["minusculas"]},
            "escenario_b": {"longitud": 12, "clases": TODAS, "obligatorias": TODAS},
        }
        cuerpo = cliente.post("/api/comparar", json=datos).json()
        self.assertEqual(cuerpo["escenario_a"]["total_contrasenas"], str(26 ** 8))
        self.assertEqual(cuerpo["escenario_b"]["total_contrasenas"], "333061772956016262512640")


class PruebasGeneracion(unittest.TestCase):
    def test_generar_contrasena_valida(self):
        datos = {"longitud": 12, "clases": TODAS, "obligatorias": TODAS}
        respuesta = cliente.post("/api/generar", json=datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.headers["cache-control"], "no-store")
        contrasena = respuesta.json()["contrasena"]
        clases = main.nucleo.elegir_clases(TODAS)
        self.assertEqual(len(contrasena), 12)
        self.assertTrue(main.nucleo.es_valida(contrasena, clases, TODAS))

    def test_generar_imposible(self):
        datos = {"longitud": 3, "clases": TODAS, "obligatorias": TODAS}
        respuesta = cliente.post("/api/generar", json=datos)
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("imposible", respuesta.json()["detalle"])


class PruebasSesgoModular(unittest.TestCase):
    def test_sesgo_rango_invalido(self):
        self.assertEqual(cliente.get("/api/sesgo-modular?tamano=300").status_code, 400)

    def test_sesgo_94(self):
        respuesta = cliente.get("/api/sesgo-modular?tamano=94")
        if respuesta.status_code == 501:
            self.skipTest("Unidad 5 pendiente de implementar por el equipo")
        self.assertEqual(respuesta.json()["limite"], 188)


class PruebasHistorialSinBase(unittest.TestCase):
    def test_historial_no_disponible_no_rompe_la_app(self):
        error = psycopg2.OperationalError("sin conexión")
        with patch("src.database.conectar", side_effect=error):
            main.tabla_creada = False
            respuesta = cliente.get("/api/historial")
            self.assertEqual(respuesta.status_code, 503)
            self.assertIn("no está disponible", respuesta.json()["detalle"])
            # El cálculo sigue funcionando aunque PostgreSQL falle.
            datos = {"longitud": 8, "clases": ["minusculas"]}
            self.assertEqual(cliente.post("/api/calcular", json=datos).status_code, 200)


@unittest.skipUnless(base_de_datos_disponible(), "PostgreSQL no configurado (DATABASE_URL)")
class PruebasHistorialConPostgreSQL(unittest.TestCase):
    def test_guardar_listar_y_eliminar_conserva_exactitud(self):
        main.tabla_creada = False
        datos = {"longitud": 1000, "clases": TODAS, "obligatorias": TODAS, "velocidad": "1e11"}
        guardado = cliente.post("/api/historial", json=datos)
        self.assertEqual(guardado.status_code, 200)
        nuevo_id = guardado.json()["id"]

        lista = cliente.get("/api/historial").json()
        registro = None
        for fila in lista:
            if fila["id"] == nuevo_id:
                registro = fila
        self.assertIsNotNone(registro)
        # El conteo de casi 2000 dígitos vuelve exactamente igual.
        clases = main.nucleo.elegir_clases(TODAS)
        esperado = main.nucleo.contar_contrasenas(1000, clases, TODAS)
        self.assertEqual(registro["total_contrasenas"], str(esperado))
        self.assertNotIn("contrasena", registro)

        self.assertEqual(cliente.delete("/api/historial/" + str(nuevo_id)).status_code, 200)
        self.assertEqual(cliente.delete("/api/historial/" + str(nuevo_id)).status_code, 404)

    def test_guardar_configuracion_imposible(self):
        datos = {"longitud": 3, "clases": TODAS, "obligatorias": TODAS}
        guardado = cliente.post("/api/historial", json=datos)
        self.assertEqual(guardado.status_code, 200)
        cliente.delete("/api/historial/" + str(guardado.json()["id"]))


if __name__ == "__main__":
    unittest.main()
