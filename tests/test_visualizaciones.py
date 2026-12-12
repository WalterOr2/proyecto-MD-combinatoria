"""Pruebas de las funciones nuevas del núcleo usadas por las visualizaciones.

- Inclusión-exclusión paso a paso (Proposición 1 desglosada).
- Biyección entre A^n y Z_(q^n) por representación en base q (Proposición 4,
  demostrada por inducción sobre n).
- Curva de entropía y escala logarítmica.
- Simulación del rechazo byte por byte y distribución de residuos (Unidad 5).

Los valores esperados se calculan a mano o recorriendo los casos de forma
independiente, sin reutilizar la función que se está probando.
"""

import math
import unittest
from itertools import product

from src import nucleo

EJEMPLO_72 = {"C1": "ab", "C2": "01", "C3": "!"}
TODAS = ["minusculas", "mayusculas", "digitos", "simbolos"]


class PruebasClasesPersonalizadas(unittest.TestCase):
    def test_construir_ejemplo_72(self):
        clases = nucleo.construir_clases_personalizadas(["ab", "01", "!", ""])
        self.assertEqual(clases, EJEMPLO_72)

    def test_filas_vacias_conservan_numero(self):
        clases = nucleo.construir_clases_personalizadas(["ab", "", "01"])
        self.assertEqual(clases, {"C1": "ab", "C3": "01"})

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            nucleo.construir_clases_personalizadas("ab")
        with self.assertRaises(ValueError):
            nucleo.construir_clases_personalizadas(["", ""])
        with self.assertRaises(ValueError):
            nucleo.construir_clases_personalizadas(["ab", 5])

    def test_clases_que_se_solapan_se_rechazan_al_contar(self):
        clases = nucleo.construir_clases_personalizadas(["ab", "b1"])
        with self.assertRaises(ValueError):
            nucleo.contar_contrasenas(3, clases, ["C1"])


class PruebasDesgloseInclusionExclusion(unittest.TestCase):
    def test_01_desglose_del_ejemplo_72(self):
        """5^3 - 3^3 - 3^3 + 1^3 = 125 - 27 - 27 + 1 = 72 (cálculo a mano)."""
        d = nucleo.desglose_inclusion_exclusion(3, EJEMPLO_72, ["C1", "C2"])
        self.assertEqual(d["expresion"], "5^3 - 3^3 - 3^3 + 1^3")
        self.assertEqual(d["cantidad_subconjuntos"], 4)
        terminos = []
        signos = []
        acumulados = []
        for paso in d["pasos"]:
            terminos.append(paso["termino"])
            signos.append(paso["signo"])
            acumulados.append(paso["acumulado"])
        self.assertEqual(terminos, ["125", "27", "27", "1"])
        self.assertEqual(signos, ["+", "-", "-", "+"])
        self.assertEqual(acumulados, ["125", "98", "71", "72"])
        self.assertEqual(d["total_contrasenas"], "72")
        self.assertEqual(d["total_descartadas"], "53")
        self.assertAlmostEqual(d["fraccion_validas"], 72 / 125)

    def test_desglose_coincide_con_conteo_en_casos_variados(self):
        clases = nucleo.elegir_clases(TODAS)
        for longitud in [1, 3, 4, 8, 12, 40]:
            d = nucleo.desglose_inclusion_exclusion(longitud, clases, TODAS)
            esperado = nucleo.contar_contrasenas(longitud, clases, TODAS)
            self.assertEqual(d["total_contrasenas"], str(esperado))
            self.assertEqual(len(d["pasos"]), 16)          # 2^4 subconjuntos

    def test_signo_depende_de_la_paridad_de_J(self):
        clases = nucleo.elegir_clases(TODAS)
        d = nucleo.desglose_inclusion_exclusion(6, clases, TODAS)
        for paso in d["pasos"]:
            if paso["tamano_subconjunto"] % 2 == 0:
                self.assertEqual(paso["signo"], "+")
            else:
                self.assertEqual(paso["signo"], "-")
            self.assertEqual(paso["caracteres_disponibles"], 94 - paso["caracteres_prohibidos"])

    def test_sin_obligatorias_un_solo_termino(self):
        d = nucleo.desglose_inclusion_exclusion(3, EJEMPLO_72, [])
        self.assertEqual(d["expresion"], "5^3")
        self.assertEqual(d["total_contrasenas"], "125")

    def test_caso_imposible_suma_cero(self):
        clases = nucleo.elegir_clases(TODAS)
        d = nucleo.desglose_inclusion_exclusion(3, clases, TODAS)
        self.assertEqual(d["total_contrasenas"], "0")


class PruebasBiyeccionBaseQ(unittest.TestCase):
    """Proposición 4: k -> cadena en base q es una biyección de Z_(q^n) en A^n."""

    def test_proposicion_4_ejemplo_a_mano(self):
        # 7 = 0*25 + 1*5 + 2  -> cifras (0, 1, 2) -> "a", "b", "0"
        self.assertEqual(nucleo.cadena_desde_indice(7, "ab01!", 3), "ab0")
        self.assertEqual(nucleo.cadena_desde_indice(0, "ab01!", 3), "aaa")
        self.assertEqual(nucleo.cadena_desde_indice(124, "ab01!", 3), "!!!")

    def test_proposicion_4_es_biyectiva_para_varias_longitudes(self):
        for longitud in range(1, 5):
            vistas = set()
            for k in range(3 ** longitud):
                vistas.add(nucleo.cadena_desde_indice(k, "xyz", longitud))
            # Inyectiva: q^n índices producen q^n cadenas distintas.
            self.assertEqual(len(vistas), 3 ** longitud)
            # Sobreyectiva: coinciden con todas las cadenas de A^n.
            todas = set()
            for tupla in product("xyz", repeat=longitud):
                todas.add("".join(tupla))
            self.assertEqual(vistas, todas)

    def test_indice_fuera_de_rango(self):
        with self.assertRaises(ValueError):
            nucleo.cadena_desde_indice(125, "ab01!", 3)
        with self.assertRaises(ValueError):
            nucleo.cadena_desde_indice(-1, "ab01!", 3)


class PruebasEnumeracion(unittest.TestCase):
    def test_enumeracion_del_ejemplo_72(self):
        e = nucleo.enumerar_cadenas(3, EJEMPLO_72, ["C1", "C2"])
        self.assertEqual(e["total_cadenas"], 125)
        self.assertEqual(e["validas"], 72)
        self.assertEqual(e["descartadas"], 53)
        # "aaa" no tiene dígitos: le falta C2.
        self.assertEqual(e["cadenas"][0]["cadena"], "aaa")
        self.assertEqual(e["cadenas"][0]["clases_faltantes"], ["C2"])
        # "!!!" no tiene letras ni dígitos.
        self.assertEqual(e["cadenas"][124]["clases_faltantes"], ["C1", "C2"])

    def test_enumeracion_coincide_con_inclusion_exclusion(self):
        clases = {"x": "ab", "y": "cd", "z": "e"}
        for longitud in range(1, 5):
            for obligatorias in [[], ["x"], ["x", "y"], ["x", "y", "z"]]:
                e = nucleo.enumerar_cadenas(longitud, clases, obligatorias)
                n = nucleo.contar_contrasenas(longitud, clases, obligatorias)
                self.assertEqual(e["validas"], n)

    def test_enumeracion_demasiado_grande(self):
        clases = nucleo.elegir_clases(TODAS)
        with self.assertRaises(ValueError):
            nucleo.enumerar_cadenas(3, clases, TODAS)


class PruebasCurvaYLogaritmos(unittest.TestCase):
    def test_curva_sin_obligatorias_es_recta(self):
        clases = nucleo.elegir_clases(["minusculas"])
        puntos = nucleo.curva_entropia(clases, [], 1, 10)
        self.assertEqual(len(puntos), 10)
        for punto in puntos:
            self.assertAlmostEqual(punto["entropia_bits"], round(punto["longitud"] * math.log2(26), 4), places=4)

    def test_curva_no_definida_si_n_menor_que_k(self):
        clases = nucleo.elegir_clases(TODAS)
        puntos = nucleo.curva_entropia(clases, TODAS, 1, 5)
        self.assertIsNone(puntos[0]["entropia_bits"])     # n = 1
        self.assertIsNone(puntos[2]["entropia_bits"])     # n = 3
        self.assertIsNotNone(puntos[3]["entropia_bits"])  # n = 4: 4! formas mínimas

    def test_curva_parametros_invalidos(self):
        clases = nucleo.elegir_clases(TODAS)
        with self.assertRaises(ValueError):
            nucleo.curva_entropia(clases, [], 10, 5)
        with self.assertRaises(ValueError):
            nucleo.curva_entropia(clases, [], 1, 200)

    def test_logaritmo_de_enteros_enormes(self):
        self.assertAlmostEqual(nucleo.logaritmo_decimal(10 ** 500), 500.0)
        self.assertAlmostEqual(nucleo.logaritmo_decimal(94 ** 1000), 1000 * math.log10(94), places=6)
        with self.assertRaises(ValueError):
            nucleo.logaritmo_decimal(0)

    def test_escala_logaritmica_del_ejemplo_72(self):
        # T_max = 72/1000 = 0,072 s ; E[T] = 73/2000 = 0,0365 s
        log = nucleo.escala_logaritmica(72, 1000)
        self.assertAlmostEqual(log["log10_tiempo_maximo"], math.log10(0.072), places=9)
        self.assertAlmostEqual(log["log10_tiempo_esperado"], math.log10(0.0365), places=9)

    def test_analisis_incluye_campos_logaritmicos(self):
        r = nucleo.analizar_escenario(3, EJEMPLO_72, ["C1", "C2"], 1000)
        self.assertAlmostEqual(r["log10_total"], math.log10(72), places=5)
        self.assertEqual(r["total_descartadas"], "53")
        self.assertEqual(len(r["detalle_clases"]), 3)
        imposible = nucleo.analizar_escenario(3, nucleo.elegir_clases(TODAS), TODAS)
        self.assertIsNone(imposible["log10_total"])

    def test_referencias_de_tiempo(self):
        marcas = nucleo.referencias_tiempo()
        self.assertEqual(marcas[0]["log10_segundos"], 0.0)
        self.assertAlmostEqual(marcas[3]["log10_segundos"], math.log10(31_557_600), places=3)


class PruebasGeneracionConIntentos(unittest.TestCase):
    def test_devuelve_contrasena_valida_y_intentos(self):
        contrasena, intentos = nucleo.generar_con_intentos(3, EJEMPLO_72, ["C1", "C2"])
        self.assertTrue(nucleo.es_valida(contrasena, EJEMPLO_72, ["C1", "C2"]))
        self.assertGreaterEqual(intentos, 1)


class PruebasSimulacionUnidad5(unittest.TestCase):
    def test_simulacion_con_bytes_fijos(self):
        # Límite 188: 0 y 187 se aceptan, 188 y 255 se rechazan.
        s = nucleo.simular_rechazo(94, 4, [0, 187, 188, 255])
        decisiones = []
        for paso in s["pasos"]:
            decisiones.append(paso["aceptado"])
        self.assertEqual(decisiones, [True, True, False, False])
        self.assertEqual(s["aceptados"], 2)
        self.assertEqual(s["rechazados"], 2)
        self.assertEqual(s["pasos"][1]["residuo"], 93)        # 187 = 1*94 + 93
        self.assertEqual(s["pasos"][1]["cociente"], 1)
        self.assertEqual(s["pasos"][0]["caracter"], "a")
        self.assertIsNone(s["pasos"][2]["caracter"])

    def test_simulacion_con_secrets(self):
        s = nucleo.simular_rechazo(94, 50)
        self.assertEqual(len(s["pasos"]), 50)
        self.assertEqual(s["aceptados"] + s["rechazados"], 50)

    def test_alfabeto_mayor_que_demostracion_no_tiene_caracter(self):
        s = nucleo.simular_rechazo(200, 1, [5])
        self.assertIsNone(s["pasos"][0]["caracter"])

    def test_distribucion_con_los_256_bytes(self):
        """Recorriendo cada byte una vez se obtienen exactamente las preimágenes."""
        d = nucleo.distribucion_residuos(94, 256, list(range(256)))
        tres = 0
        dos = 0
        for cantidad in d["conteo_sin_rechazo"]:
            if cantidad == 3:
                tres += 1
            if cantidad == 2:
                dos += 1
        self.assertEqual((tres, dos), (68, 26))
        self.assertEqual(d["conteo_con_rechazo"], [2] * 94)
        self.assertEqual(d["aceptados"], 188)
        self.assertEqual(d["chi_cuadrado_con_rechazo"], 0.0)
        self.assertGreater(d["chi_cuadrado_sin_rechazo"], 0)

    def test_distribucion_aleatoria_detecta_sesgo(self):
        d = nucleo.distribucion_residuos(94, 200_000)
        self.assertGreater(d["chi_cuadrado_sin_rechazo"], d["valor_critico_1_por_ciento"])

    def test_chi_cuadrado_a_mano(self):
        # esperado 5: (2-5)^2/5 + (8-5)^2/5 = 3,6
        self.assertAlmostEqual(nucleo.estadistico_chi_cuadrado([2, 8]), 3.6)
        self.assertEqual(nucleo.estadistico_chi_cuadrado([0, 0]), 0.0)
        with self.assertRaises(ValueError):
            nucleo.estadistico_chi_cuadrado([])

    def test_valor_critico(self):
        # Tabla de chi-cuadrado: percentil 99 con 93 g.l. ≈ 127,6
        self.assertAlmostEqual(nucleo.valor_critico_chi_cuadrado(93), 127.6, delta=0.3)
        with self.assertRaises(ValueError):
            nucleo.valor_critico_chi_cuadrado(0)

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            nucleo.simular_rechazo(1, 5)
        with self.assertRaises(ValueError):
            nucleo.simular_rechazo(300, 5)
        with self.assertRaises(ValueError):
            nucleo.simular_rechazo(94, 0)
        with self.assertRaises(ValueError):
            nucleo.simular_rechazo(94, 2, [1])
        with self.assertRaises(ValueError):
            nucleo.simular_rechazo(94, 1, [256])
        with self.assertRaises(ValueError):
            nucleo.distribucion_residuos(94, 300_000)


if __name__ == "__main__":
    unittest.main()
