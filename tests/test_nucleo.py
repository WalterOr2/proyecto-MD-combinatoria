"""Pruebas unitarias independientes del frontend y de la base de datos.

Ejecutar desde la raíz del repositorio:
    python -m pytest tests --cov=src.nucleo --cov-branch --cov-report=term-missing
"""

import json
import math
import unittest
from decimal import Decimal
from itertools import product

from itertools import permutations

from src.nucleo import (
    analizar_escenario, analizar_con_perfil, clasificar_entropia, contar_contrasenas, contar_frases,
    convertir_positivo, describir_tiempo, elegir_clases, entropia_bits, es_valida,
    formatear_numero, generar_contrasena, longitud_minima, probabilidad_exito,
    suma_inclusion_exclusion, tiempos_ataque, validar_parametros, velocidad_por_perfil,
)


class PruebasProposiciones(unittest.TestCase):
    """Primero: el ejemplo mínimo de la Fase I y una prueba por proposición."""

    def test_01_ejemplo_minimo_anteproyecto_72(self):
        # A = {a, b, 0, 1, !}, n = 3, obligatorias {a,b} y {0,1}
        # Cálculo a mano: 5^3 - 3^3 - 3^3 + 1^3 = 125 - 27 - 27 + 1 = 72
        clases = {"letras": "ab", "digitos": "01", "simbolos": "!"}
        self.assertEqual(contar_contrasenas(3, clases, ["letras", "digitos"]), 72)
        self.assertAlmostEqual(entropia_bits(72), 6.169925, places=6)
        tiempos = tiempos_ataque(72, 1000)
        self.assertEqual(tiempos["maximo_segundos"], Decimal("0.072"))
        self.assertEqual(tiempos["esperado_segundos"], Decimal("0.0365"))

    def test_proposicion_1_inclusion_exclusion_contra_enumeracion(self):
        # Se filtran TODAS las secuencias de A^n sin usar la función evaluada.
        clases = {"letras": "ab", "digitos": "01", "simbolos": "!"}
        alfabeto = "ab01!"
        for n in range(1, 6):
            esperadas = 0
            for tupla in product(alfabeto, repeat=n):
                tiene_letra = False
                tiene_digito = False
                for x in tupla:
                    if x in "ab":
                        tiene_letra = True
                    if x in "01":
                        tiene_digito = True
                if tiene_letra and tiene_digito:
                    esperadas += 1
            self.assertEqual(contar_contrasenas(n, clases, ["letras", "digitos"]), esperadas)

    def test_proposicion_1_suma_completa_da_cero_sin_atajo(self):
        # Con k > n la fórmula, sin el atajo "return 0", también vale 0.
        clases = {"a": "a", "b": "b", "c": "c", "d": "d"}
        self.assertEqual(suma_inclusion_exclusion(3, clases, ("a", "b", "c", "d"), 4), 0)
        completas = elegir_clases(["minusculas", "mayusculas", "digitos", "simbolos"])
        self.assertEqual(suma_inclusion_exclusion(3, completas, tuple(completas), 94), 0)

    def test_proposicion_2_media_de_intentos_es_n_mas_1_sobre_2(self):
        # Para N = 4 candidatos se recorren TODOS los órdenes posibles (4! = 24)
        # y todas las contraseñas objetivo; la posición media debe ser (N+1)/2.
        candidatos = ["w", "x", "y", "z"]
        n_total = len(candidatos)
        suma_posiciones = 0
        casos = 0
        for orden in permutations(candidatos):
            for objetivo in candidatos:
                posicion = orden.index(objetivo) + 1
                suma_posiciones += posicion
                casos += 1
        media = Decimal(suma_posiciones) / Decimal(casos)
        self.assertEqual(media, Decimal(n_total + 1) / 2)
        # El tiempo esperado del núcleo coincide con media / V.
        self.assertEqual(tiempos_ataque(n_total, 1)["esperado_segundos"], media)
        self.assertEqual(tiempos_ataque(n_total, 1)["maximo_segundos"], n_total)


class PruebasConteo(unittest.TestCase):
    def test_producto_sin_obligatorias(self):
        self.assertEqual(contar_contrasenas(3, {"letras": "ab", "num": "01"}), 64)

    def test_un_solo_caracter(self):
        self.assertEqual(contar_contrasenas(8, {"letras": "a"}), 1)

    def test_ejemplo_fase_tres(self):
        clases = {"letras": "ab", "num": "01", "simbolo": "!"}
        self.assertEqual(contar_contrasenas(3, clases, ["letras", "num"]), 72)

    def test_cuatro_clases_en_tres_posiciones(self):
        clases = {"a": "a", "b": "b", "c": "c", "d": "d"}
        self.assertEqual(contar_contrasenas(3, clases, list(clases)), 0)

    def test_cuatro_clases_en_cuatro_posiciones(self):
        clases = {"a": "a", "b": "b", "c": "c", "d": "d"}
        self.assertEqual(contar_contrasenas(4, clases, list(clases)), 24)

    def test_caso_grande_del_matematico(self):
        clases = elegir_clases(["minusculas", "mayusculas", "digitos", "simbolos"])
        self.assertEqual(contar_contrasenas(12, clases, list(clases)),
                         333061772956016262512640)

    def test_enumeracion_independiente(self):
        # Comparamos la fórmula con TODAS las cadenas pequeñas, sin usar es_valida.
        clases = {"letras": "ab", "digitos": "01", "simbolos": "!"}
        alfabeto = "ab01!"
        esperadas = 0
        for tupla in product(alfabeto, repeat=4):
            tiene_letras = any(x in "ab" for x in tupla)
            tiene_digitos = any(x in "01" for x in tupla)
            tiene_simbolo = any(x in "!" for x in tupla)
            if tiene_letras and tiene_digitos and tiene_simbolo:
                esperadas += 1
        self.assertEqual(contar_contrasenas(4, clases, list(clases)), esperadas)

    def test_clases_predefinidas(self):
        clases = elegir_clases(["minusculas", "digitos"])
        self.assertEqual(len(clases["minusculas"]), 26)
        self.assertEqual(len(clases["digitos"]), 10)

    def test_obligatoria_desconocida(self):
        with self.assertRaises(ValueError):
            contar_contrasenas(3, {"letras": "ab"}, ["digitos"])

    def test_clases_solapadas(self):
        with self.assertRaises(ValueError):
            contar_contrasenas(3, {"a": "ab", "b": "bc"})

    def test_duplicados_dentro_de_clase(self):
        with self.assertRaises(ValueError):
            contar_contrasenas(2, {"letras": "aab"})

    def test_longitudes_incorrectas(self):
        for n in [0, 1001, -2, 1.5, True]:
            with self.assertRaises(ValueError):
                contar_contrasenas(n, {"a": "ab"})

    def test_entradas_vacias_y_nombre(self):
        with self.assertRaises(ValueError):
            elegir_clases([])
        with self.assertRaises(ValueError):
            elegir_clases(["inventada"])
        with self.assertRaises(ValueError):
            elegir_clases(["digitos", "digitos"])
        with self.assertRaises(ValueError):
            validar_parametros(3, {})
        with self.assertRaises(ValueError):
            validar_parametros(3, {"": "a"})
        with self.assertRaises(ValueError):
            validar_parametros(3, {"a": ""})
        with self.assertRaises(ValueError):
            validar_parametros(3, {"a": "a"}, ["a", "a"])
        with self.assertRaises(ValueError):
            validar_parametros(3, {"a": "a"}, "a")


class PruebasGeneracion(unittest.TestCase):
    def test_solo_caracteres_permitidos(self):
        clases = {"letras": "ab", "digitos": "01", "simbolos": "!"}
        for _ in range(50):
            contrasena = generar_contrasena(5, clases, ["letras", "digitos"])
            self.assertTrue(es_valida(contrasena, clases, ["letras", "digitos"]))
            self.assertEqual(len(contrasena), 5)

    def test_generar_sin_obligatorias(self):
        self.assertEqual(generar_contrasena(3, {"a": "x"}), "xxx")

    def test_configuracion_imposible(self):
        clases = {"a": "a", "b": "b", "c": "c", "d": "d"}
        with self.assertRaises(ValueError):
            generar_contrasena(3, clases, list(clases))

    def test_contrasena_invalida(self):
        clases = {"a": "ab", "b": "01"}
        self.assertFalse(es_valida("aaz", clases, ()))
        self.assertFalse(es_valida("aaa", clases, ["b"]))

    def test_max_intentos_incorrecto(self):
        with self.assertRaises(ValueError):
            generar_contrasena(1, {"a": "a"}, max_intentos=0)

    def test_fallo_intentos_limitados(self):
        # Forzamos una propuesta inválida para cubrir el límite sin azar.
        from unittest.mock import patch
        with patch("src.nucleo.elegir_caracter", return_value="a"):
            with self.assertRaises(RuntimeError):
                generar_contrasena(2, {"letras": "a", "num": "0"}, ["num"], max_intentos=2)


class PruebasEntropiaTiempo(unittest.TestCase):
    def test_entropia_del_ejemplo(self):
        self.assertAlmostEqual(entropia_bits(72), 6.1699250014, places=7)

    def test_entropia_casos_basicos(self):
        self.assertEqual(entropia_bits(1), 0)
        for n in [0, -1, 2.2]:
            with self.assertRaises(ValueError):
                entropia_bits(n)

    def test_94_caracteres_12_posiciones(self):
        self.assertAlmostEqual(entropia_bits(94 ** 12), 78.65506622, places=7)

    def test_tiempos_exactos(self):
        t = tiempos_ataque(72, 1000)
        self.assertEqual(t["maximo_segundos"], Decimal("0.072"))
        self.assertEqual(t["esperado_segundos"], Decimal("0.0365"))
        self.assertEqual(t["maximo_anios"] * Decimal(31_557_600), t["maximo_segundos"])

    def test_tiempos_de_miles_de_bits_sin_overflow(self):
        t = tiempos_ataque(94 ** 1000, "1e11")
        self.assertTrue(t["maximo_segundos"] > 0)
        self.assertTrue(t["esperado_anios"] > Decimal("1e100"))

    def test_tiempos_invalidos(self):
        with self.assertRaises(ValueError):
            tiempos_ataque(0, 1000)
        for v in [0, -1, "inf", "nan", "texto"]:
            with self.assertRaises(ValueError):
                tiempos_ataque(72, v)

    def test_probabilidad_exito(self):
        self.assertAlmostEqual(float(probabilidad_exito(72, 10, 1)), 10 / 72, places=12)
        self.assertEqual(probabilidad_exito(72, 1000, 1), 1)
        self.assertEqual(probabilidad_exito(72, 10, 0), 0)

    def test_probabilidad_incorrecta(self):
        with self.assertRaises(ValueError):
            probabilidad_exito(0, 10, 1)
        for tiempo in [-1, "texto", "inf"]:
            with self.assertRaises(ValueError):
                probabilidad_exito(72, 10, tiempo)

    def test_longitud_minima(self):
        self.assertEqual(longitud_minima(80, 62), 14)
        self.assertEqual(longitud_minima(40, 26), 9)
        with self.assertRaises(ValueError):
            longitud_minima(40, 1)
        with self.assertRaises(ValueError):
            longitud_minima(0, 26)

    def test_passphrases(self):
        self.assertAlmostEqual(entropia_bits(contar_frases(6, 7776)), 77.548875, places=4)
        with self.assertRaises(ValueError):
            contar_frases(0, 7776)
        with self.assertRaises(ValueError):
            contar_frases(6, 1)

    def test_clasificacion_educativa(self):
        valores = [(10, "Muy débil"), (40, "Débil"), (60, "Aceptable"),
                   (80, "Fuerte"), (100, "Muy fuerte")]
        for h, resultado in valores:
            self.assertEqual(clasificar_entropia(h), resultado)
        with self.assertRaises(ValueError):
            clasificar_entropia(-1)


class PruebasRevisionEtapa2(unittest.TestCase):
    def test_es_valida_cadena_vacia_o_larga(self):
        self.assertFalse(es_valida("", {"a": "ab"}))
        self.assertTrue(es_valida("a" * 1500, {"a": "ab"}))
        self.assertFalse(es_valida(None, {"a": "ab"}))

    def test_validar_parametros_obligatorias_none(self):
        alfabeto, obligatorias = validar_parametros(3, {"a": "ab"}, None)
        self.assertEqual(alfabeto, "ab")
        self.assertEqual(obligatorias, ())

    def test_clasificacion_rechaza_booleanos(self):
        with self.assertRaises(ValueError):
            clasificar_entropia(True)
        with self.assertRaises(ValueError):
            clasificar_entropia("50")
        with self.assertRaises(ValueError):
            convertir_positivo(True, "La velocidad")

    def test_total_sin_restricciones(self):
        clases = {"letras": "ab", "digitos": "01", "simbolos": "!"}
        salida = analizar_escenario(3, clases, ["letras", "digitos"], 1000)
        self.assertEqual(salida["total_sin_restricciones"], "125")
        self.assertEqual(salida["total_contrasenas"], "72")
        self.assertEqual(salida["clases_seleccionadas"], ["letras", "digitos", "simbolos"])

    def test_formato_de_numeros(self):
        self.assertEqual(formatear_numero(0), "0")
        self.assertEqual(formatear_numero(Decimal("0.0365")), "0,0365")
        self.assertEqual(formatear_numero(Decimal("12.5")), "12,50")
        self.assertEqual(formatear_numero(Decimal("7540502")), "7,54 × 10^6")
        self.assertEqual(formatear_numero(Decimal("0.00001")), "1,00 × 10^-5")

    def test_tiempo_legible_por_unidades(self):
        self.assertEqual(describir_tiempo(Decimal("0.072")), "0,0720 segundos")
        self.assertEqual(describir_tiempo(120), "2,00 minutos")
        self.assertEqual(describir_tiempo(7200), "2,00 horas")
        self.assertEqual(describir_tiempo(172800), "2,00 días")
        self.assertEqual(describir_tiempo(31_557_600 * 3), "3,00 años")
        self.assertIn("edad del universo", describir_tiempo(Decimal("1e30")))

    def test_caso_5_del_fundamento_en_anios(self):
        # 94^12 sin restricciones, V = 10^10: ≈ 7,5 × 10^5 años
        t = tiempos_ataque(94 ** 12, "1e10")
        self.assertEqual(describir_tiempo(t["esperado_segundos"]), "754050,24 años")

    def test_margen_velocidad_por_100(self):
        salida = analizar_escenario(12, elegir_clases(["minusculas"]), [], 1000)
        self.assertIsNotNone(salida["tiempo_esperado_v100_legible"])


class PruebasIntegracion(unittest.TestCase):
    def test_salida_lista_para_json(self):
        clases = {"letras": "ab", "num": "01", "simbolos": "!"}
        salida = analizar_escenario(3, clases, ["letras", "num"], 1000)
        self.assertEqual(salida["total_contrasenas"], "72")
        self.assertEqual(salida["tamano_alfabeto"], 5)
        self.assertAlmostEqual(salida["entropia_bits"], math.log2(72), places=4)
        self.assertEqual(salida["tiempo_maximo_segundos"], "7.20000E-2")
        json.dumps(salida)

    def test_salida_para_configuracion_imposible(self):
        clases = {"a": "a", "b": "b", "c": "c", "d": "d"}
        salida = analizar_escenario(3, clases, list(clases), 100)
        self.assertEqual(salida["total_contrasenas"], "0")
        self.assertIsNone(salida["entropia_bits"])
        self.assertIsNone(salida["tiempo_maximo_segundos"])
        json.dumps(salida)

    def test_perfiles_de_ataque(self):
        self.assertEqual(velocidad_por_perfil("offline_rapido"), 10 ** 11)
        with self.assertRaises(ValueError):
            velocidad_por_perfil("perfil_desconocido")

    def test_analisis_con_perfil(self):
        resultado = analizar_con_perfil(3, {"a": "ab"}, perfil="online_limitado")
        self.assertEqual(resultado["velocidad_intentos_segundo"], "10")
        self.assertIn("online_limitado", resultado["perfil_ataque"])

    def test_analisis_valida_velocidad_sin_candidatos(self):
        clases = {"a": "a", "b": "b", "c": "c", "d": "d"}
        with self.assertRaises(ValueError):
            analizar_escenario(3, clases, list(clases), 0)


if __name__ == "__main__":
    unittest.main()
