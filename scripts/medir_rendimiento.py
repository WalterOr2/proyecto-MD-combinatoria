"""Tiempo REAL que tarda el código (no el tiempo teórico de un ataque).

Uso (desde la raíz):  python scripts/medir_rendimiento.py
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import nucleo  # noqa: E402

REPETICIONES = 200
TODAS = ["minusculas", "mayusculas", "digitos", "simbolos"]


def medir(funcion, *argumentos):
    inicio = time.perf_counter()
    for repeticion in range(REPETICIONES):
        funcion(*argumentos)
    return (time.perf_counter() - inicio) * 1000 / REPETICIONES


print("| n | k | Dígitos de N | contar (ms) | analizar (ms) | generar (ms) |")
for n, obligatorias in [(8, []), (12, TODAS), (64, TODAS), (256, TODAS), (1000, TODAS)]:
    digitos = len(str(nucleo.contar_contrasenas(n, TODAS, obligatorias)))
    print("|", n, "|", len(obligatorias), "|", digitos, "|",
          round(medir(nucleo.contar_contrasenas, n, TODAS, obligatorias), 4), "|",
          round(medir(nucleo.analizar, n, TODAS, obligatorias), 4), "|",
          round(medir(nucleo.generar_contrasena, n, TODAS, obligatorias), 4), "|")
