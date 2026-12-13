"""Prueba estadística de uniformidad (chi-cuadrado). NO es parte de pytest.

Es lenta y aleatoria, por eso se ejecuta aparte. Compara:
  1. elegir_caracter() del núcleo (debe parecer uniforme).
  2. b mod 94 SIN rechazo (tiene sesgo: debe detectarse).

Chi-cuadrado: X^2 = suma de (observado - esperado)^2 / esperado.
Con t categorías hay t-1 grados de libertad. El valor crítico al 1 %
se aproxima con la fórmula de Wilson-Hilferty (z = 2,326).
Uso (desde la raíz):  python scripts/prueba_chi_cuadrado.py
"""

import math
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import nucleo  # noqa: E402

MUESTRAS = 1_000_000


def chi_cuadrado(conteos, muestras):
    esperado = muestras / len(conteos)
    suma = 0
    for observado in conteos:
        suma += (observado - esperado) ** 2 / esperado
    return suma


def valor_critico(grados, z=2.326):
    """Aproximación de Wilson-Hilferty del percentil 99 de chi-cuadrado."""
    termino = 2 / (9 * grados)
    return grados * (1 - termino + z * math.sqrt(termino)) ** 3


def main():
    clases = nucleo.elegir_clases(["minusculas", "mayusculas", "digitos", "simbolos"])
    alfabeto, obligatorias = nucleo.validar_clases(clases)
    t = len(alfabeto)
    posicion = {}
    for indice in range(t):
        posicion[alfabeto[indice]] = indice

    conteo_nucleo = [0] * t
    for muestra in range(MUESTRAS):
        conteo_nucleo[posicion[nucleo.elegir_caracter(alfabeto)]] += 1

    conteo_modulo = [0] * t
    datos = secrets.token_bytes(MUESTRAS)
    for b in datos:
        conteo_modulo[b % t] += 1

    critico = valor_critico(t - 1)
    x_nucleo = chi_cuadrado(conteo_nucleo, MUESTRAS)
    x_modulo = chi_cuadrado(conteo_modulo, MUESTRAS)

    print("Alfabeto t =", t, "| muestras =", MUESTRAS, "| grados de libertad =", t - 1)
    print("Valor crítico aproximado (alfa = 0,01):", round(critico, 2))
    print("1. elegir_caracter() del núcleo: X^2 =", round(x_nucleo, 2),
          "->", "NO se rechaza uniformidad" if x_nucleo < critico else "SE RECHAZA uniformidad")
    print("2. b mod t sin rechazo:          X^2 =", round(x_modulo, 2),
          "->", "NO se rechaza uniformidad" if x_modulo < critico else "SE RECHAZA uniformidad")


if __name__ == "__main__":
    main()
