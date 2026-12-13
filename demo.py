"""Pequeña demostración por consola para la Fase 4 (sin frontend ni API)."""

import json

from src.nucleo import (
    analizar_escenario,
    contar_frases,
    desglose_inclusion_exclusion,
    elegir_clases,
    enumerar_cadenas,
    entropia_bits,
    generar_contrasena,
    probabilidad_exito,
)


def mostrar(titulo, datos):
    print("\n" + titulo)
    print(json.dumps(datos, indent=2, ensure_ascii=False))


def main():
    # Caso 1: 2 letras, 2 dígitos y 1 símbolo opcional, 3 posiciones.
    clases = {"letras": "ab", "digitos": "01", "simbolos": "!"}
    resultado = analizar_escenario(3, clases, ["letras", "digitos"], 1000)
    mostrar("EJEMPLO MATEMÁTICO: 72 CONTRASEÑAS VÁLIDAS", resultado)
    print("Una contraseña válida generada:", generar_contrasena(3, clases, ["letras", "digitos"]))

    # Desglose de la inclusión-exclusión, término por término.
    desglose = desglose_inclusion_exclusion(3, clases, ["letras", "digitos"])
    print("\nINCLUSIÓN-EXCLUSIÓN PASO A PASO")
    for paso in desglose["pasos"]:
        print("  J =", paso["subconjunto"], "| signo", paso["signo"],
              "|", paso["caracteres_disponibles"], "^ 3 =", paso["termino"],
              "| acumulado:", paso["acumulado"])
    print("  N =", desglose["expresion"], "=", desglose["total_contrasenas"])

    # Comprobación independiente: recorrer las 125 cadenas de A^3.
    enumeracion = enumerar_cadenas(3, clases, ["letras", "digitos"])
    print("  Enumeración exhaustiva:", enumeracion["validas"], "válidas de",
          enumeracion["total_cadenas"])

    # Caso 2: alfabeto ASCII habitual y 4 clases obligatorias.
    completas = elegir_clases(["minusculas", "mayusculas", "digitos", "simbolos"])
    resultado = analizar_escenario(12, completas, list(completas), "1e10")
    mostrar("ALFABETO DE 94 CARACTERES: 4 CLASES OBLIGATORIAS", resultado)

    # Caso 3: configuración imposible (4 clases obligatorias, longitud 3).
    mostrar("CASO IMPOSIBLE", analizar_escenario(3, completas, list(completas), 1000))

    # Operaciones adicionales del documento matemático.
    total_frases = contar_frases(6, 7776)
    print("\nPassphrase de 6 palabras: entropía =", round(entropia_bits(total_frases), 2), "bits")
    print("Probabilidad teórica de éxito en 1 s (caso 72, V=10):",
          probabilidad_exito(72, 10, 1))


if __name__ == "__main__":
    main()
