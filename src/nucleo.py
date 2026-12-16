"""Núcleo matemático del generador y calculadora de contraseñas.

Proyecto de Matemática Discreta I - ESPOCH.
Modelo: clases disjuntas, longitud fija y repetición permitida.
Notación: q = tamaño del alfabeto, n = longitud, N = contraseñas válidas,
V = intentos por segundo.
"""

import math
import secrets
import string
from decimal import Decimal, InvalidOperation, localcontext
from itertools import combinations

CLASES = {
    "minusculas": string.ascii_lowercase,   # 26
    "mayusculas": string.ascii_uppercase,   # 26
    "digitos": string.digits,               # 10
    "simbolos": string.punctuation,         # 32
}

# Velocidades orientativas (intentos por segundo), no son mediciones reales.
PERFILES = {
    "online_limitado": 10,
    "offline_lento": 10 ** 4,
    "offline_rapido": 10 ** 11,
    "cluster": 10 ** 13,
}

SEGUNDOS_POR_ANIO = 31_557_600
LONGITUD_MAXIMA = 1000


# ---------------------------------------------------------------------------
# 1. Validación
# ---------------------------------------------------------------------------

def validar(longitud, nombres, obligatorias):
    """Revisa los datos y devuelve el alfabeto A (unión de las clases)."""
    if type(longitud) is not int or longitud < 1 or longitud > LONGITUD_MAXIMA:
        raise ValueError("La longitud debe ser un entero entre 1 y 1000.")
    if len(nombres) == 0:
        raise ValueError("Debe seleccionar al menos una clase de caracteres.")
    if len(set(nombres)) != len(nombres) or len(set(obligatorias)) != len(obligatorias):
        raise ValueError("No puede repetir una clase.")
    alfabeto = ""
    for nombre in nombres:
        if nombre not in CLASES:
            raise ValueError("Clase no reconocida: " + str(nombre))
        alfabeto += CLASES[nombre]
    for nombre in obligatorias:
        if nombre not in nombres:
            raise ValueError("La clase obligatoria no está seleccionada: " + str(nombre))
    return alfabeto


# ---------------------------------------------------------------------------
# 2. Conteo por inclusión-exclusión (Proposición 1)
#    N = suma sobre J subconjunto de K de (-1)^|J| (q - suma c_j)^n
# ---------------------------------------------------------------------------

def terminos_inclusion_exclusion(longitud, nombres, obligatorias):
    """Lista de (signo, caracteres disponibles) para cada subconjunto J de K."""
    q = len(validar(longitud, nombres, obligatorias))
    terminos = []
    for cantidad in range(len(obligatorias) + 1):
        for subconjunto in combinations(obligatorias, cantidad):
            disponibles = q
            for nombre in subconjunto:
                disponibles -= len(CLASES[nombre])
            signo = 1 if cantidad % 2 == 0 else -1
            terminos.append((signo, disponibles))
    return terminos


def contar_contrasenas(longitud, nombres, obligatorias=()):
    """Número exacto de contraseñas válidas (entero de Python, sin redondeo)."""
    total = 0
    for signo, disponibles in terminos_inclusion_exclusion(longitud, nombres, obligatorias):
        total += signo * disponibles ** longitud
    return total


def expresion_inclusion_exclusion(longitud, nombres, obligatorias=()):
    """Texto de la suma, por ejemplo "62^3 - 36^3 - 52^3 + 26^3"."""
    texto = ""
    for signo, disponibles in terminos_inclusion_exclusion(longitud, nombres, obligatorias):
        if texto == "":
            texto = str(disponibles) + "^" + str(longitud)
        else:
            texto += (" + " if signo > 0 else " - ") + str(disponibles) + "^" + str(longitud)
    return texto


def es_valida(contrasena, nombres, obligatorias=()):
    """Indica si la contraseña usa solo el alfabeto y tiene cada clase obligatoria."""
    alfabeto = validar(max(1, len(contrasena)), nombres, obligatorias)
    if contrasena == "":
        return False
    for caracter in contrasena:
        if caracter not in alfabeto:
            return False
    for nombre in obligatorias:
        encontrada = False
        for caracter in contrasena:
            if caracter in CLASES[nombre]:
                encontrada = True
        if not encontrada:
            return False
    return True


# ---------------------------------------------------------------------------
# 3. Unidad 5: división euclidiana y sesgo modular (Proposición 3)
#    m = 256 valores de un byte, t = tamaño del alfabeto, m = c*t + r
# ---------------------------------------------------------------------------

def division_euclidiana(m, t):
    """Devuelve (c, r) con m = c*t + r y 0 <= r < t."""
    if type(m) is not int or type(t) is not int or m < 1 or t < 1:
        raise ValueError("m y t deben ser enteros positivos.")
    return m // t, m % t


def contar_preimagenes(m, t):
    """Cuántos b en {0..m-1} cumplen b mod t = j: c + 1 si j < r, si no c."""
    c, r = division_euclidiana(m, t)
    preimagenes = []
    for j in range(t):
        preimagenes.append(c + 1 if j < r else c)
    return preimagenes


def indice_uniforme(t):
    """Índice uniforme en {0..t-1} con un byte aleatorio y rechazo (1 <= t <= 256)."""
    if type(t) is not int or not 1 <= t <= 256:
        raise ValueError("t debe estar entre 1 y 256.")   # si t > 256, c = 0
    c, r = division_euclidiana(256, t)
    limite = c * t
    while True:
        b = secrets.randbelow(256)      # un byte: 0..255
        if b < limite:                  # se rechazan los b >= c*t
            return b % t                # cada residuo tiene c preimágenes


def chi_cuadrado(conteos):
    """X^2 = suma de (observado - esperado)^2 / esperado (esperado uniforme)."""
    esperado = sum(conteos) / len(conteos)
    suma = 0.0
    for observado in conteos:
        suma += (observado - esperado) ** 2 / esperado
    return suma


def valor_critico(grados, z=2.326):
    """Percentil 99 aproximado de chi-cuadrado (fórmula de Wilson-Hilferty)."""
    termino = 2 / (9 * grados)
    return grados * (1 - termino + z * math.sqrt(termino)) ** 3


def analizar_sesgo(t, muestras=100_000):
    """Compara b mod t sin rechazo y con rechazo usando bytes aleatorios."""
    if type(t) is not int or t < 2 or t > 256:
        raise ValueError("El tamaño del alfabeto debe estar entre 2 y 256.")
    c, r = division_euclidiana(256, t)
    sin_rechazo = [0] * t
    con_rechazo = [0] * t
    for b in secrets.token_bytes(muestras):
        sin_rechazo[b % t] += 1
        if b < c * t:
            con_rechazo[b % t] += 1
    return {
        "t": t, "c": c, "r": r, "limite": c * t,
        "residuos_con_mas": r,
        "preimagenes": contar_preimagenes(256, t),
        "conteo_sin_rechazo": sin_rechazo, "conteo_con_rechazo": con_rechazo,
        "chi_sin_rechazo": round(chi_cuadrado(sin_rechazo), 2),
        "chi_con_rechazo": round(chi_cuadrado(con_rechazo), 2),
        "valor_critico": round(valor_critico(t - 1), 2),
    }


# ---------------------------------------------------------------------------
# 4. Generación uniforme por rechazo
# ---------------------------------------------------------------------------

def generar_contrasena(longitud, nombres, obligatorias=()):
    """Genera cadenas uniformes de A^n hasta que una cumpla las clases.

    Devuelve (contraseña, cadenas probadas). Cada válida sale con prob. 1/N.
    """
    alfabeto = validar(longitud, nombres, obligatorias)
    if len(obligatorias) > longitud:
        raise ValueError("Configuración imposible: hay más clases obligatorias que posiciones.")
    intentos = 0
    while True:
        intentos += 1
        candidata = ""
        for posicion in range(longitud):
            candidata += alfabeto[indice_uniforme(len(alfabeto))]
        if es_valida(candidata, nombres, obligatorias):
            return candidata, intentos


# ---------------------------------------------------------------------------
# 5. Biyección entre Z_(q^n) y A^n (Proposición 4)
# ---------------------------------------------------------------------------

def cadena_desde_indice(indice, alfabeto, longitud):
    """Escribe el índice en base q; cada cifra es un símbolo del alfabeto."""
    q = len(alfabeto)
    if type(indice) is not int or indice < 0 or indice >= q ** longitud:
        raise ValueError("El índice debe estar entre 0 y q^n - 1.")
    cadena = ""
    for posicion in range(longitud):
        cadena = alfabeto[indice % q] + cadena
        indice = indice // q
    return cadena


# ---------------------------------------------------------------------------
# 6. Entropía y tiempos de ataque (Proposición 2)
# ---------------------------------------------------------------------------

def entropia_bits(total):
    """H = log2(N)."""
    if type(total) is not int or total < 1:
        raise ValueError("Para calcular la entropía debe existir al menos una opción.")
    return math.log2(total)


def clasificar_entropia(h):
    """Etiqueta educativa según los bits de entropía."""
    if h < 40:
        return "Muy débil"
    if h < 60:
        return "Débil"
    if h < 80:
        return "Aceptable"
    if h < 100:
        return "Fuerte"
    return "Muy fuerte"


def leer_velocidad(velocidad):
    """Convierte V a Decimal; rechaza texto no numérico, NaN, infinito y V <= 0."""
    try:
        v = Decimal(str(velocidad))
    except InvalidOperation:
        v = Decimal("NaN")
    if not v.is_finite() or v <= 0:
        raise ValueError("La velocidad debe ser un número mayor que cero.")
    return v


def tiempos_ataque(total, velocidad):
    """Máximo N / V y esperado (N + 1) / (2V), en segundos (Decimal)."""
    v = leer_velocidad(velocidad)
    with localcontext() as contexto:
        contexto.prec = 40
        return Decimal(total) / v, (Decimal(total) + 1) / (2 * v)


def describir_tiempo(segundos):
    """Texto legible: segundos, horas, días o años."""
    unidades = [("años", SEGUNDOS_POR_ANIO), ("días", 86400), ("horas", 3600), ("minutos", 60)]
    for nombre, tamano in unidades:
        if segundos >= tamano:
            return formatear(segundos / tamano) + " " + nombre
    return formatear(segundos) + " segundos"


def formatear(valor):
    """Número con dos decimales o en notación científica si es muy grande."""
    if valor < Decimal("1e6"):
        return format(valor, ".2f").replace(".", ",")
    mantisa, exponente = format(valor, ".2E").split("E")
    return mantisa.replace(".", ",") + " × 10^" + str(int(exponente))


def analizar(longitud, nombres, obligatorias=(), velocidad=10 ** 4):
    """Resultado completo de un escenario. N viaja como texto (JSON y JavaScript).
    La velocidad se valida siempre, aunque N = 0."""
    alfabeto = validar(longitud, nombres, obligatorias)
    leer_velocidad(velocidad)
    total = contar_contrasenas(longitud, nombres, obligatorias)
    resultado = {
        "longitud": longitud,
        "clases": list(nombres),
        "obligatorias": list(obligatorias),
        "q": len(alfabeto),
        "total": str(total),
        "total_sin_restricciones": str(len(alfabeto) ** longitud),
        "expresion": expresion_inclusion_exclusion(longitud, nombres, obligatorias),
        "terminos": [{"signo": "+" if signo > 0 else "-", "disponibles": d, "termino": str(d ** longitud)}
                     for signo, d in terminos_inclusion_exclusion(longitud, nombres, obligatorias)],
        "fraccion_validas": round(total / len(alfabeto) ** longitud, 4),
        "velocidad": str(velocidad),
        "entropia": None, "clasificacion": None,
        "tiempo_maximo": None, "tiempo_esperado": None, "tiempo_esperado_texto": None,
    }
    if total > 0:
        h = entropia_bits(total)
        maximo, esperado = tiempos_ataque(total, velocidad)
        resultado["entropia"] = round(h, 2)
        resultado["clasificacion"] = clasificar_entropia(h)
        resultado["tiempo_maximo"] = format(maximo, ".5E")
        resultado["tiempo_esperado"] = format(esperado, ".5E")
        resultado["tiempo_esperado_texto"] = describir_tiempo(esperado)
    return resultado
