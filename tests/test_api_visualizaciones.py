"""Pruebas de integración de los endpoints nuevos (FastAPI TestClient)."""

import unittest

from fastapi.testclient import TestClient

from src import main

cliente = TestClient(main.app)

TODAS = ["minusculas", "mayusculas", "digitos", "simbolos"]
EJEMPLO_72 = {"longitud": 3, "clases_personalizadas": ["ab", "01", "!", ""],
              "obligatorias": ["C1", "C2"], "velocidad": "1000"}


class PruebasClasesPersonalizadasApi(unittest.TestCase):
    def test_01_calcular_ejemplo_72(self):
        cuerpo = cliente.post("/api/calcular", json=EJEMPLO_72).json()
        self.assertEqual(cuerpo["total_contrasenas"], "72")
        self.assertEqual(cuerpo["total_sin_restricciones"], "125")
        self.assertAlmostEqual(cuerpo["entropia_bits"], 6.1699, places=4)
        self.assertEqual(cuerpo["tiempo_maximo_segundos"], "7.20000E-2")
        self.assertEqual(cuerpo["tiempo_esperado_segundos"], "3.65000E-2")

    def test_generar_con_clases_personalizadas(self):
        datos = {"longitud": 3, "clases_personalizadas": ["ab", "01", "!"], "obligatorias": ["C1", "C2"]}
        respuesta = cliente.post("/api/generar", json=datos)
        self.assertEqual(respuesta.status_code, 200)
        cuerpo = respuesta.json()
        self.assertEqual(len(cuerpo["contrasena"]), 3)
        self.assertEqual(cuerpo["total_contrasenas"], "72")
        self.assertIn("entropia_bits", cuerpo)
        self.assertGreaterEqual(cuerpo["cadenas_probadas"], 1)

    def test_clases_personalizadas_solapadas(self):
        datos = {"longitud": 3, "clases_personalizadas": ["ab", "bc"]}
        respuesta = cliente.post("/api/calcular", json=datos)
        self.assertEqual(respuesta.status_code, 400)

    def test_clases_personalizadas_vacias(self):
        datos = {"longitud": 3, "clases_personalizadas": ["", "", "", ""]}
        respuesta = cliente.post("/api/calcular", json=datos)
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("personalizada", respuesta.json()["detalle"])


class PruebasInclusionExclusionApi(unittest.TestCase):
    def test_desglose_72(self):
        cuerpo = cliente.post("/api/inclusion-exclusion", json=EJEMPLO_72).json()
        self.assertEqual(cuerpo["expresion"], "5^3 - 3^3 - 3^3 + 1^3")
        self.assertEqual(cuerpo["total_contrasenas"], "72")

    def test_enumerar_72(self):
        cuerpo = cliente.post("/api/enumerar", json=EJEMPLO_72).json()
        self.assertEqual(cuerpo["validas"], 72)
        self.assertEqual(len(cuerpo["cadenas"]), 125)

    def test_enumerar_demasiado_grande(self):
        datos = {"longitud": 12, "clases": TODAS}
        respuesta = cliente.post("/api/enumerar", json=datos)
        self.assertEqual(respuesta.status_code, 400)


class PruebasComparadorApi(unittest.TestCase):
    def test_curva_de_entropia(self):
        datos = {
            "escenario_a": {"longitud": 8, "clases": ["minusculas"]},
            "escenario_b": {"longitud": 12, "clases": TODAS, "obligatorias": TODAS},
            "desde": 1,
            "hasta": 16,
        }
        cuerpo = cliente.post("/api/curva-entropia", json=datos).json()
        self.assertEqual(len(cuerpo["escenario_a"]), 16)
        self.assertIsNone(cuerpo["escenario_b"][0]["entropia_bits"])

    def test_curva_demasiado_larga(self):
        datos = {
            "escenario_a": {"longitud": 8, "clases": ["minusculas"]},
            "escenario_b": {"longitud": 8, "clases": ["minusculas"]},
            "hasta": 500,
        }
        self.assertEqual(cliente.post("/api/curva-entropia", json=datos).status_code, 400)

    def test_perfiles_y_referencias(self):
        self.assertEqual(cliente.get("/api/perfiles").json()["cluster"], 10 ** 13)
        marcas = cliente.get("/api/referencias-tiempo").json()
        self.assertEqual(marcas[0]["etiqueta"], "1 segundo")


class PruebasUnidad5Api(unittest.TestCase):
    def test_simular_rechazo(self):
        cuerpo = cliente.get("/api/simular-rechazo?tamano=94&cantidad=20").json()
        self.assertEqual(cuerpo["limite"], 188)
        self.assertEqual(len(cuerpo["pasos"]), 20)

    def test_simular_rechazo_limites(self):
        self.assertEqual(cliente.get("/api/simular-rechazo?cantidad=501").status_code, 400)
        self.assertEqual(cliente.get("/api/simular-rechazo?tamano=1").status_code, 400)

    def test_distribucion_residuos(self):
        cuerpo = cliente.get("/api/distribucion-residuos?tamano=94&cantidad=50000").json()
        self.assertEqual(len(cuerpo["conteo_sin_rechazo"]), 94)
        self.assertEqual(cuerpo["muestras"], 50000)

    def test_distribucion_demasiadas_muestras(self):
        respuesta = cliente.get("/api/distribucion-residuos?cantidad=999999")
        self.assertEqual(respuesta.status_code, 400)


if __name__ == "__main__":
    unittest.main()


class PruebasConexionWindows(unittest.TestCase):
    """PostgreSQL en español puede enviar errores de conexión en otra codificación."""

    def setUp(self):
        self.conectar_original = main.database.psycopg2.connect
        self.url_original = main.database.os.environ.get("DATABASE_URL")
        main.database.os.environ["DATABASE_URL"] = "postgresql://x:x@localhost:5432/x"

        def conexion_con_mensaje_ilegible(*args, **kwargs):
            raise UnicodeDecodeError("utf-8", b"autentificaci\xf3n", 13, 14, "invalid continuation byte")

        main.database.psycopg2.connect = conexion_con_mensaje_ilegible

    def tearDown(self):
        main.database.psycopg2.connect = self.conectar_original
        if self.url_original is None:
            main.database.os.environ.pop("DATABASE_URL", None)
        else:
            main.database.os.environ["DATABASE_URL"] = self.url_original

    def test_error_de_codificacion_se_vuelve_error_de_base(self):
        with self.assertRaises(main.database.psycopg2.OperationalError):
            main.database.conectar()

    def test_historial_responde_503_y_no_400(self):
        tabla_antes = main.tabla_creada
        main.tabla_creada = False
        try:
            respuesta = cliente.get("/api/historial")
        finally:
            main.tabla_creada = tabla_antes
        self.assertEqual(respuesta.status_code, 503)
        self.assertIn("historial no está disponible", respuesta.json()["detalle"])
