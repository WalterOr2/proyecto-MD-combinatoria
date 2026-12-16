"""Pruebas del núcleo matemático: una o más por proposición y casos de borde."""

from decimal import Decimal
from itertools import permutations

import pytest

from src import nucleo

TODAS = ["minusculas", "mayusculas", "digitos", "simbolos"]


# --- Proposición 1: conteo por inclusión-exclusión ---

def test_ejemplo_minimo_72_con_clases_pequenas(monkeypatch):
    # Ejemplo del anteproyecto: A = {a,b,0,1,!}, n = 3, K = {C1, C2} -> 5^3 - 3^3 - 3^3 + 1^3 = 72
    monkeypatch.setattr(nucleo, "CLASES", {"C1": "ab", "C2": "01", "C3": "!"})
    assert nucleo.contar_contrasenas(3, ["C1", "C2", "C3"], ["C1", "C2"]) == 72
    assert nucleo.expresion_inclusion_exclusion(3, ["C1", "C2", "C3"], ["C1", "C2"]) == "5^3 - 3^3 - 3^3 + 1^3"


def test_sin_obligatorias_es_q_a_la_n():
    assert nucleo.contar_contrasenas(8, ["minusculas"]) == 26 ** 8
    assert nucleo.contar_contrasenas(12, TODAS) == 94 ** 12


def test_cuatro_clases_obligatorias_n_12():
    assert nucleo.contar_contrasenas(12, TODAS, TODAS) == 333061772956016262512640


def test_conteo_coincide_con_enumeracion_exhaustiva(monkeypatch):
    # Se recorren todas las cadenas con la biyección de la Proposición 4.
    monkeypatch.setattr(nucleo, "CLASES", {"C1": "ab", "C2": "01", "C3": "!"})
    alfabeto = "ab01!"
    for n in range(1, 5):
        validas = 0
        for k in range(5 ** n):
            if nucleo.es_valida(nucleo.cadena_desde_indice(k, alfabeto, n), ["C1", "C2", "C3"], ["C1", "C2"]):
                validas += 1
        assert validas == nucleo.contar_contrasenas(n, ["C1", "C2", "C3"], ["C1", "C2"])


def test_mas_obligatorias_que_posiciones_da_cero():
    # Principio del palomar: con n = 3 no caben 4 clases obligatorias.
    assert nucleo.contar_contrasenas(3, TODAS, TODAS) == 0
    resultado = nucleo.analizar(3, TODAS, TODAS)
    assert resultado["total"] == "0" and resultado["entropia"] is None
    with pytest.raises(ValueError, match="imposible"):
        nucleo.generar_contrasena(3, TODAS, TODAS)


# --- Proposición 2: tiempo esperado (N + 1) / 2 ---

def test_media_de_posiciones_es_n_mas_1_sobre_2():
    # Promedio exacto de la posición de la contraseña en los 4! órdenes posibles.
    suma = 0
    ordenes = list(permutations(range(4)))
    for orden in ordenes:
        suma += orden.index(0) + 1
    assert Decimal(suma) / len(ordenes) == Decimal(5) / 2


def test_tiempos_y_entropia():
    maximo, esperado = nucleo.tiempos_ataque(100, 10)
    assert maximo == 10 and esperado == Decimal("5.05")
    assert nucleo.entropia_bits(1024) == 10
    with pytest.raises(ValueError):
        nucleo.tiempos_ataque(100, 0)
    with pytest.raises(ValueError):
        nucleo.entropia_bits(0)


def test_clasificacion_y_textos():
    assert [nucleo.clasificar_entropia(h) for h in (10, 50, 70, 90, 120)] == [
        "Muy débil", "Débil", "Aceptable", "Fuerte", "Muy fuerte"]
    assert nucleo.describir_tiempo(Decimal(30)) == "30,00 segundos"
    assert nucleo.describir_tiempo(Decimal(7200)) == "2,00 horas"
    assert nucleo.describir_tiempo(Decimal(10) ** 30).endswith("× 10^22 años")


def test_analizar_escenario_completo():
    r = nucleo.analizar(12, TODAS, TODAS, "1e13")
    assert r["q"] == 94 and r["entropia"] == 78.14
    assert r["expresion"].startswith("94^12 - 68^12")
    assert r["tiempo_esperado_texto"].endswith("años")
    assert len(r["terminos"]) == 16 and r["terminos"][1] == {"signo": "-", "disponibles": 68, "termino": str(68 ** 12)}
    assert r["fraccion_validas"] == 0.6998


# --- Proposición 3: división euclidiana y sesgo modular ---

def test_division_y_preimagenes_256_entre_94():
    assert nucleo.division_euclidiana(256, 94) == (2, 68)
    preimagenes = nucleo.contar_preimagenes(256, 94)
    assert preimagenes.count(3) == 68 and preimagenes.count(2) == 26
    # Coincide con recorrer los 256 bytes uno por uno.
    for j in range(94):
        assert preimagenes[j] == len([b for b in range(256) if b % 94 == j])
    with pytest.raises(ValueError):
        nucleo.division_euclidiana(256, 0)


def test_indice_uniforme_nunca_usa_bytes_rechazados(monkeypatch):
    bytes_simulados = iter([200, 190, 188, 5])       # 200, 190 y 188 son >= 188
    monkeypatch.setattr(nucleo.secrets, "randbelow", lambda m: next(bytes_simulados))
    assert nucleo.indice_uniforme(94) == 5


def test_rangos_de_indice_uniforme_y_velocidad():
    assert nucleo.indice_uniforme(1) == 0 and 0 <= nucleo.indice_uniforme(256) <= 255
    for t in (0, 257, 94.0, "94"):                  # con t = 257 el bucle nunca terminaría
        with pytest.raises(ValueError):
            nucleo.indice_uniforme(t)
    for v in ("abc", "NaN", "Infinity", 0, -5):
        with pytest.raises(ValueError):
            nucleo.tiempos_ataque(10, v)
        with pytest.raises(ValueError):
            nucleo.analizar(3, TODAS, TODAS, v)      # se valida aunque N = 0


def test_analisis_de_sesgo_detecta_el_sesgo():
    s = nucleo.analizar_sesgo(94)
    assert (s["c"], s["r"], s["limite"]) == (2, 68, 188)
    assert s["chi_sin_rechazo"] > s["valor_critico"]
    assert sum(s["conteo_sin_rechazo"]) == 100_000 and len(s["conteo_con_rechazo"]) == 94
    assert s["preimagenes"].count(3) == 68
    with pytest.raises(ValueError):
        nucleo.analizar_sesgo(1)


def test_chi_cuadrado():
    assert nucleo.chi_cuadrado([10, 10, 10]) == 0
    assert nucleo.chi_cuadrado([20, 0]) == 20
    assert round(nucleo.valor_critico(93), 2) == 127.64


# --- Proposición 4: biyección en base q ---

def test_biyeccion_base_q():
    assert nucleo.cadena_desde_indice(7, "ab01!", 3) == "ab0"
    cadenas = {nucleo.cadena_desde_indice(k, "xyz", 3) for k in range(27)}
    assert len(cadenas) == 27                      # inyectiva y, por tamaño, biyectiva
    with pytest.raises(ValueError):
        nucleo.cadena_desde_indice(27, "xyz", 3)


# --- Generación y validación ---

def test_generar_cumple_las_clases():
    for n in (4, 12, 40):
        contrasena, intentos = nucleo.generar_contrasena(n, TODAS, TODAS)
        assert len(contrasena) == n and intentos >= 1
        assert nucleo.es_valida(contrasena, TODAS, TODAS)


def test_es_valida_rechaza_cadenas_incorrectas():
    assert not nucleo.es_valida("", TODAS)
    assert not nucleo.es_valida("abc ", TODAS)               # el espacio no está en A
    assert not nucleo.es_valida("abcdef", TODAS, ["digitos"])
    assert nucleo.es_valida("abc1", ["minusculas", "digitos"], ["digitos"])


@pytest.mark.parametrize("longitud, clases, obligatorias", [
    (0, TODAS, []), (1001, TODAS, []), (True, TODAS, []), (8, [], []),
    (8, ["minusculas", "minusculas"], []), (8, ["emojis"], []), (8, ["minusculas"], ["digitos"]),
])
def test_entradas_invalidas(longitud, clases, obligatorias):
    with pytest.raises(ValueError):
        nucleo.contar_contrasenas(longitud, clases, obligatorias)


def test_longitud_maxima_exacta():
    assert len(nucleo.analizar(1000, TODAS, TODAS)["total"]) == 1974
