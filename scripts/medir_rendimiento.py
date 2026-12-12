"""Mide el tiempo REAL que tarda el programa en calcular y generar.

No confundir con los tiempos teóricos de fuerza bruta: aquí se mide
cuánto tarda nuestro código en ejecutarse en esta computadora.
Uso (desde la raíz):  python scripts/medir_rendimiento.py
"""

import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import nucleo  # noqa: E402

REPETICIONES = 200


def medir(funcion, *argumentos):
    """Promedio en milisegundos de REPETICIONES ejecuciones."""
    inicio = time.perf_counter()
    for repeticion in range(REPETICIONES):
        funcion(*argumentos)
    fin = time.perf_counter()
    return (fin - inicio) * 1000 / REPETICIONES


def main():
    todas = ["minusculas", "mayusculas", "digitos", "simbolos"]
    clases = nucleo.elegir_clases(todas)
    escenarios = [
        (8, []),
        (12, []),
        (12, ["minusculas", "digitos"]),
        (12, todas),
        (16, todas),
        (64, todas),
        (256, todas),
        (1000, todas),
    ]

    print("Equipo:", platform.processor() or platform.machine(), "| Python", platform.python_version())
    print("Promedio de", REPETICIONES, "ejecuciones por celda (milisegundos)\n")
    print("| n | Obligatorias (k) | Dígitos de N | contar_contrasenas | analizar_escenario | generar_contrasena |")
    print("|---:|---:|---:|---:|---:|---:|")
    for longitud, obligatorias in escenarios:
        total = nucleo.contar_contrasenas(longitud, clases, obligatorias)
        t_contar = medir(nucleo.contar_contrasenas, longitud, clases, obligatorias)
        t_analizar = medir(nucleo.analizar_escenario, longitud, clases, obligatorias, "1e10")
        t_generar = medir(nucleo.generar_contrasena, longitud, clases, obligatorias)
        print("|", longitud, "|", len(obligatorias), "|", len(str(total)), "|",
              round(t_contar, 4), "|", round(t_analizar, 4), "|", round(t_generar, 4), "|")


if __name__ == "__main__":
    main()
