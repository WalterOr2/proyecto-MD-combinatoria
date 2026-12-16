"""Prueba chi-cuadrado de uniformidad con 10^6 muestras (aparte de pytest).

Compara el índice del núcleo (con rechazo) contra b mod 94 sin rechazo.
Uso (desde la raíz):  python scripts/prueba_chi_cuadrado.py
"""

import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import nucleo  # noqa: E402

MUESTRAS = 1_000_000
T = 94

con_rechazo = [0] * T
for muestra in range(MUESTRAS):
    con_rechazo[nucleo.indice_uniforme(T)] += 1

sin_rechazo = [0] * T
for b in secrets.token_bytes(MUESTRAS):
    sin_rechazo[b % T] += 1

critico = nucleo.valor_critico(T - 1)
print("t =", T, "| muestras =", MUESTRAS, "| valor crítico (alfa = 0,01):", round(critico, 2))
for nombre, conteos in (("núcleo con rechazo", con_rechazo), ("b mod t sin rechazo", sin_rechazo)):
    x = nucleo.chi_cuadrado(conteos)
    print(nombre + ": X^2 =", round(x, 2), "->", "no se rechaza la uniformidad" if x < critico else "se rechaza la uniformidad")
