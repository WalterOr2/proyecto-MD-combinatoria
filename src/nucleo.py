"""Núcleo matemático del generador y calculadora de contraseñas.

Proyecto de Matemática Discreta I - ESPOCH.
Implementación propia del principio del producto y de inclusión-exclusión.
Modelo aprobado: clases disjuntas, longitud fija y repetición permitida.
Este archivo no necesita FastAPI, PostgreSQL ni bibliotecas externas.

Notación (igual que la investigación formativa):
    q = tamaño del alfabeto, n = longitud, N = contraseñas válidas, V = velocidad.
"""

import math
import secrets
import string
from decimal import Decimal, InvalidOperation, localcontext
from itertools import combinations


# Clases habituales. Se pueden sustituir por clases personalizadas.
CLASES_PREDEFINIDAS = {
    "minusculas": string.ascii_lowercase,   # 26
    "mayusculas": string.ascii_uppercase,   # 26
    "digitos": string.digits,               # 10
    "simbolos": string.punctuation,         # 32
}

SEGUNDOS_POR_ANIO = 31_557_600          # año juliano
EDAD_UNIVERSO_ANIOS = Decimal("1.38e10")
LONGITUD_MAXIMA = 1000

# Valores ORIENTATIVOS del documento del matemático, no mediciones reales.
PERFILES_ATAQUE = {
    "online_limitado": 10,
    "offline_lento": 10 ** 4,
    "offline_rapido": 10 ** 11,
    "cluster": 10 ** 13,
}


# ---------------------------------------------------------------------------
# 1. Validación del modelo (alfabeto A, clases C_i, obligatorias K)
# ---------------------------------------------------------------------------

def elegir_clases(nombres):
    """Construye las clases seleccionadas a partir de sus nombres.

    Ejemplo: elegir_clases(["minusculas", "digitos"])
    """
    if not nombres:
        raise ValueError("Debe seleccionar al menos una clase de caracteres.")

    clases = {}
    for nombre in nombres:
        if nombre not in CLASES_PREDEFINIDAS:
            raise ValueError("Clase no reconocida: " + str(nombre))
        if nombre in clases:
            raise ValueError("No puede repetir una misma clase.")
        clases[nombre] = CLASES_PREDEFINIDAS[nombre]
    return clases


def validar_longitud(longitud):
    """La longitud n debe ser un entero entre 1 y LONGITUD_MAXIMA."""
    # type(...) is int descarta True/False y números decimales como 1.5
    if type(longitud) is not int or longitud < 1 or longitud > LONGITUD_MAXIMA:
        raise ValueError("La longitud debe ser un entero entre 1 y "
                         + str(LONGITUD_MAXIMA) + ".")


def validar_clases(clases, obligatorias=()):
    """Comprueba que las clases sean disjuntas y devuelve (alfabeto, obligatorias).

    El alfabeto A es la unión de las clases. Como las clases no comparten
    caracteres, |A| es la suma de los tamaños de las clases.
    """
    if not isinstance(clases, dict) or not clases:
        raise ValueError("Debe proporcionar clases de caracteres en un diccionario.")

    alfabeto = ""
    for nombre, caracteres in clases.items():
        if not isinstance(nombre, str) or not nombre:
            raise ValueError("Los nombres de clase deben ser textos no vacíos.")
        if not isinstance(caracteres, str) or not caracteres:
            raise ValueError("Cada clase debe contener al menos un carácter.")
        if len(set(caracteres)) != len(caracteres):
            raise ValueError("No puede haber caracteres repetidos dentro de una clase.")
        for caracter in caracteres:
            if caracter in alfabeto:
                raise ValueError("Las clases no deben compartir caracteres.")
        alfabeto += caracteres

    if obligatorias is None:
        obligatorias = ()
    if not isinstance(obligatorias, (tuple, list, set)):
        raise ValueError("Las clases obligatorias deben ser una lista, tupla o conjunto.")
    obligatorias = tuple(obligatorias)
    if len(set(obligatorias)) != len(obligatorias):
        raise ValueError("No repita clases obligatorias.")
    for nombre in obligatorias:
        if nombre not in clases:
            raise ValueError("La clase obligatoria no está seleccionada: " + str(nombre))

    return alfabeto, obligatorias


def validar_parametros(longitud, clases, obligatorias=()):
    """Valida longitud y clases a la vez. Devuelve (alfabeto, obligatorias)."""
    validar_longitud(longitud)
    return validar_clases(clases, obligatorias)


# ---------------------------------------------------------------------------
# 2. Conteo: principio del producto e inclusión-exclusión (Proposición 1)
# ---------------------------------------------------------------------------

def contar_contrasenas(longitud, clases, obligatorias=()):
    """Cuenta cadenas válidas por inclusión-exclusión, con enteros exactos.

    N = suma sobre J subconjunto de K de (-1)^|J| * (q - suma_{j en J} c_j)^n

    Si no hay clases obligatorias, solo queda J = vacío y N = q^n.
    itertools.combinations SOLO ayuda a recorrer subconjuntos; nosotros
    implementamos los términos y los signos de la fórmula matemática.
    """
    alfabeto, obligatorias = validar_parametros(longitud, clases, obligatorias)
    q = len(alfabeto)
    k = len(obligatorias)

    # Atajo: con más clases obligatorias que posiciones no hay solución.
    # La suma completa también da 0 (ver la prueba correspondiente).
    if k > longitud:
        return 0
    if k == 0:
        return q ** longitud

    return suma_inclusion_exclusion(longitud, clases, obligatorias, q)


def suma_inclusion_exclusion(longitud, clases, obligatorias, q):
    """Calcula la suma de inclusión-exclusión sin atajos."""
    total = 0
    for cantidad in range(len(obligatorias) + 1):
        for subconjunto in combinations(obligatorias, cantidad):
            # Caracteres que quedan al prohibir las clases del subconjunto J
            disponibles = q
            for nombre in subconjunto:
                disponibles -= len(clases[nombre])

            termino = disponibles ** longitud
            if cantidad % 2 == 0:
                total += termino
            else:
                total -= termino
    return total


def cumple_clases(contrasena, alfabeto, clases, obligatorias):
    """Comprobación interna, sin volver a validar el escenario."""
    for caracter in contrasena:
        if caracter not in alfabeto:
            return False

    for nombre in obligatorias:
        encontrado = False
        for caracter in contrasena:
            if caracter in clases[nombre]:
                encontrado = True
                break
        if not encontrado:
            return False
    return True


def es_valida(contrasena, clases, obligatorias=()):
    """Indica si una contraseña pertenece al conjunto válido S_n."""
    alfabeto, obligatorias = validar_clases(clases, obligatorias)
    if not isinstance(contrasena, str) or len(contrasena) == 0:
        return False
    return cumple_clases(contrasena, alfabeto, clases, obligatorias)


# ---------------------------------------------------------------------------
# 3. Generación uniforme por rechazo
# ---------------------------------------------------------------------------

def elegir_caracter(alfabeto):
    """Elige un carácter del alfabeto de forma uniforme (Unidad 5: sin sesgo)."""
    return alfabeto[indice_uniforme(len(alfabeto))]


def generar_contrasena(longitud, clases, obligatorias=(), max_intentos=100_000):
    """Genera una contraseña válida por el método de rechazo.

    1. Se elige una cadena completa uniformemente de A^n.
    2. Si no cumple las clases obligatorias, se descarta y se repite.
    Así, todas las cadenas aceptadas tienen la misma probabilidad 1/N.
    """
    alfabeto, obligatorias = validar_parametros(longitud, clases, obligatorias)
    if type(max_intentos) is not int or max_intentos < 1:
        raise ValueError("max_intentos debe ser un entero positivo.")
    if contar_contrasenas(longitud, clases, obligatorias) == 0:
        raise ValueError("Configuración imposible: no hay contraseñas válidas.")

    for intento in range(max_intentos):
        candidata = ""
        for posicion in range(longitud):
            candidata += elegir_caracter(alfabeto)
        if cumple_clases(candidata, alfabeto, clases, obligatorias):
            return candidata

    raise RuntimeError("No se obtuvo una contraseña válida; revise las restricciones.")


# ---------------------------------------------------------------------------
# 4. Unidad 5: división euclidiana y eliminación del sesgo modular
#    (Proposición 3).
#
#    Notación: m = cantidad de valores posibles de la fuente aleatoria
#    (m = 256 para un byte), t = tamaño del alfabeto.
#    División euclidiana: m = c*t + r, con 0 <= r < t.
# ---------------------------------------------------------------------------

def division_euclidiana(m, t):
    """Devuelve (c, r) tales que m = c*t + r y 0 <= r < t.

    Ejemplo: division_euclidiana(256, 94) -> (2, 68) porque 256 = 2*94 + 68.
    """
    if type(m) is not int or type(t) is not int:
        raise ValueError("m y t deben ser números enteros.")
    if m < 1 or t < 1:
        raise ValueError("m y t deben ser enteros positivos.")
    cociente = m // t
    residuo = m % t
    return cociente, residuo


def contar_preimagenes(m, t):
    """Cuántos valores b en {0, ..., m-1} cumplen b mod t = j, para cada j.

    Se usa el TEOREMA (sin recorrer los m valores):
        si j < r  -> c + 1 preimágenes
        si j >= r -> c preimágenes
    """
    cociente, residuo = division_euclidiana(m, t)
    preimagenes = []
    for j in range(t):
        if j < residuo:
            preimagenes.append(cociente + 1)
        else:
            preimagenes.append(cociente)
    return preimagenes


def limite_rechazo(m, t):
    """Primer valor que se rechaza: limite = c*t.

    Se aceptan los valores 0 .. limite-1 y se rechazan limite .. m-1.
    Ejemplo: m = 256, t = 94 -> limite = 2*94 = 188.
    """
    cociente, residuo = division_euclidiana(m, t)
    return cociente * t


def bytes_necesarios(t):
    """Menor cantidad k de bytes tal que 256^k >= t.

    Un byte alcanza para alfabetos de hasta 256 caracteres; si el alfabeto
    es más grande se usan 2 o más bytes (m = 256^k).
    """
    if type(t) is not int or t < 1:
        raise ValueError("El tamaño del alfabeto debe ser un entero positivo.")
    cantidad = 1
    while 256 ** cantidad < t:
        cantidad += 1
    return cantidad


def indice_uniforme(t):
    """Devuelve un índice uniforme en {0, ..., t-1} usando bytes aleatorios.

    1. Se forma un número b con k bytes de secrets (b está entre 0 y m-1).
    2. Si b >= limite se rechaza y se vuelve a intentar.
    3. Si b < limite se devuelve b mod t: cada residuo tiene c preimágenes.
    """
    cantidad = bytes_necesarios(t)
    m = 256 ** cantidad
    limite = limite_rechazo(m, t)

    while True:
        datos = secrets.token_bytes(cantidad)
        # Los bytes son las cifras de b en base 256.
        b = 0
        for byte in datos:
            b = b * 256 + byte
        if b < limite:
            return b % t


def analizar_sesgo_modular(t, m=256):
    """Resumen para la visualización educativa de la Unidad 5 (usa lo anterior)."""
    c, r = division_euclidiana(m, t)
    sin_rechazo = contar_preimagenes(m, t)
    limite = limite_rechazo(m, t)

    # Después del rechazo cada residuo conserva exactamente c preimágenes.
    con_rechazo = []
    for j in range(t):
        con_rechazo.append(c)

    residuos_con_mas = 0
    for cantidad in sin_rechazo:
        if cantidad == c + 1:
            residuos_con_mas += 1

    return {
        "m": m,
        "tamano_alfabeto": t,
        "cociente": c,
        "residuo": r,
        "preimagenes_sin_rechazo": sin_rechazo,
        "preimagenes_con_rechazo": con_rechazo,
        "residuos_con_c_mas_1": residuos_con_mas,
        "residuos_con_c": t - residuos_con_mas,
        "limite": limite,
        "valores_rechazados": m - limite,
        "probabilidad_aceptacion": limite / m,
        "probabilidad_maxima_sin_rechazo": max(sin_rechazo) / m,
        "probabilidad_minima_sin_rechazo": min(sin_rechazo) / m,
        "probabilidad_uniforme": 1 / t,
    }


# ---------------------------------------------------------------------------
# 5. Entropía y tiempos teóricos (Proposición 2)
# ---------------------------------------------------------------------------

def entropia_bits(total):
    """H = log2(N), suponiendo selección uniforme y N >= 1."""
    if type(total) is not int or total < 1:
        raise ValueError("Para calcular la entropía debe existir al menos una opción.")
    return math.log2(total)


def convertir_positivo(valor, nombre):
    """Convierte un número positivo a Decimal para evitar desbordar float."""
    if type(valor) is bool:
        raise ValueError(nombre + " debe ser un número positivo.")
    try:
        numero = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise ValueError(nombre + " debe ser un número positivo.") from None
    if not numero.is_finite() or numero <= 0:
        raise ValueError(nombre + " debe ser finito y mayor que cero.")
    return numero


def tiempos_ataque(total, velocidad):
    """Tiempos teóricos sin repetir intentos, como números Decimal.

    Máximo = N / V ;  esperado = (N + 1) / (2V)   (Proposición 2)
    """
    if type(total) is not int or total < 1:
        raise ValueError("No hay tiempos definidos si el total es cero.")
    v = convertir_positivo(velocidad, "La velocidad")

    with localcontext() as contexto:
        contexto.prec = 40
        maximo = Decimal(total) / v
        esperado = (Decimal(total) + 1) / (2 * v)
        return {
            "maximo_segundos": maximo,
            "esperado_segundos": esperado,
            "maximo_anios": maximo / SEGUNDOS_POR_ANIO,
            "esperado_anios": esperado / SEGUNDOS_POR_ANIO,
        }


def probabilidad_exito(total, velocidad, segundos):
    """P = min(1, V*t/N), bajo un orden uniforme sin repetir intentos."""
    if type(total) is not int or total < 1:
        raise ValueError("El total debe ser positivo.")
    v = convertir_positivo(velocidad, "La velocidad")
    try:
        t = Decimal(str(segundos))
    except (InvalidOperation, ValueError):
        raise ValueError("El tiempo debe ser un número no negativo.") from None
    if not t.is_finite() or t < 0:
        raise ValueError("El tiempo debe ser finito y no negativo.")
    with localcontext() as contexto:
        contexto.prec = 40
        resultado = v * t / Decimal(total)
        return min(Decimal(1), resultado)


def longitud_minima(entropia_objetivo, tamano_alfabeto):
    """Longitud mínima con repetición y SIN restricciones de clases."""
    h = convertir_positivo(entropia_objetivo, "La entropía objetivo")
    if type(tamano_alfabeto) is not int or tamano_alfabeto < 2:
        raise ValueError("El alfabeto debe contener al menos dos caracteres.")
    return math.ceil(float(h) / math.log2(tamano_alfabeto))


def contar_frases(numero_palabras, tamano_lista):
    """Cuenta passphrases de k palabras uniformes, con repetición: W^k."""
    if type(numero_palabras) is not int or numero_palabras < 1:
        raise ValueError("Debe seleccionar una cantidad positiva de palabras.")
    if type(tamano_lista) is not int or tamano_lista < 2:
        raise ValueError("La lista debe contener al menos dos palabras.")
    return tamano_lista ** numero_palabras


def clasificar_entropia(h):
    """Etiquetas educativas del documento matemático; no garantizan seguridad."""
    if type(h) is bool or not isinstance(h, (int, float)):
        raise ValueError("La entropía debe ser un número finito no negativo.")
    if not math.isfinite(h) or h < 0:
        raise ValueError("La entropía debe ser un número finito no negativo.")
    if h < 40:
        return "Muy débil"
    if h < 60:
        return "Débil"
    if h < 80:
        return "Aceptable"
    if h < 100:
        return "Fuerte"
    return "Muy fuerte"


def velocidad_por_perfil(nombre):
    """Devuelve una velocidad ilustrativa, que debe revisarse con benchmarks."""
    if nombre not in PERFILES_ATAQUE:
        raise ValueError("Perfil de ataque no reconocido: " + str(nombre))
    return PERFILES_ATAQUE[nombre]


# ---------------------------------------------------------------------------
# 6. Presentación de resultados (solo formato, sin fórmulas nuevas)
# ---------------------------------------------------------------------------

def formatear_numero(valor):
    """Texto legible: decimales con coma o notación científica a × 10^b."""
    valor = Decimal(valor)
    if valor == 0:
        return "0"
    if Decimal("1") <= valor < Decimal("1e6"):
        return format(valor, ".2f").replace(".", ",")
    if Decimal("0.001") <= valor < Decimal("1"):
        return format(valor, ".4f").replace(".", ",")
    texto = format(valor, ".2E")           # por ejemplo "7.54E+5"
    mantisa, exponente = texto.split("E")
    return mantisa.replace(".", ",") + " × 10^" + str(int(exponente))


def describir_tiempo(segundos):
    """Convierte segundos a la unidad más adecuada para mostrarlos."""
    segundos = Decimal(segundos)
    if segundos < 60:
        return formatear_numero(segundos) + " segundos"
    if segundos < 3600:
        return formatear_numero(segundos / 60) + " minutos"
    if segundos < 86400:
        return formatear_numero(segundos / 3600) + " horas"
    if segundos < SEGUNDOS_POR_ANIO:
        return formatear_numero(segundos / 86400) + " días"

    anios = segundos / SEGUNDOS_POR_ANIO
    texto = formatear_numero(anios) + " años"
    if anios >= EDAD_UNIVERSO_ANIOS:
        veces = anios / EDAD_UNIVERSO_ANIOS
        texto += " (≈ " + formatear_numero(veces) + " veces la edad del universo)"
    return texto


# ---------------------------------------------------------------------------
# 7. Análisis completo de un escenario (lo usa la API)
# ---------------------------------------------------------------------------

def analizar_escenario(longitud, clases, obligatorias=(), velocidad=1000):
    """Resultado listo para enviar por la API como JSON.

    Los números muy grandes se devuelven como cadenas, no como float.
    """
    alfabeto, obligatorias = validar_parametros(longitud, clases, obligatorias)
    q = len(alfabeto)
    total = contar_contrasenas(longitud, clases, obligatorias)
    total_sin_restricciones = q ** longitud

    # Validar V también si la configuración no tiene contraseñas posibles.
    v = convertir_positivo(velocidad, "La velocidad")
    respuesta = {
        "longitud": longitud,
        "tamano_alfabeto": q,
        "clases_seleccionadas": list(clases.keys()),
        "clases_obligatorias": list(obligatorias),
        "total_sin_restricciones": str(total_sin_restricciones),
        "total_contrasenas": str(total),
        "entropia_bits": None,
        "clasificacion_educativa": None,
        "tiempo_maximo_segundos": None,
        "tiempo_esperado_segundos": None,
        "tiempo_maximo_legible": None,
        "tiempo_esperado_legible": None,
        "tiempo_esperado_v100_legible": None,
        "velocidad_intentos_segundo": str(velocidad),
        "perfil_ataque": "Personalizado (valor hipotético)",
        "modelo": "Repetición permitida y selección uniforme",
    }
    if total > 0:
        h = entropia_bits(total)
        tiempos = tiempos_ataque(total, v)
        tiempos_v100 = tiempos_ataque(total, v * 100)
        respuesta["entropia_bits"] = round(h, 4)
        respuesta["clasificacion_educativa"] = clasificar_entropia(h)
        respuesta["tiempo_maximo_segundos"] = format(tiempos["maximo_segundos"], ".5E")
        respuesta["tiempo_esperado_segundos"] = format(tiempos["esperado_segundos"], ".5E")
        respuesta["tiempo_maximo_legible"] = describir_tiempo(tiempos["maximo_segundos"])
        respuesta["tiempo_esperado_legible"] = describir_tiempo(tiempos["esperado_segundos"])
        respuesta["tiempo_esperado_v100_legible"] = describir_tiempo(tiempos_v100["esperado_segundos"])
    return respuesta


def analizar_con_perfil(longitud, clases, obligatorias=(), perfil="offline_lento"):
    """Analiza usando uno de los perfiles indicativos del documento matemático."""
    velocidad = velocidad_por_perfil(perfil)
    respuesta = analizar_escenario(longitud, clases, obligatorias, velocidad)
    respuesta["perfil_ataque"] = perfil + " (referencia orientativa)"
    return respuesta
