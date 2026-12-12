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


def construir_clases_personalizadas(textos):
    """Crea clases C1, C2, ... a partir de textos escritos por el usuario.

    Ejemplo: ["ab", "01", "!"] -> {"C1": "ab", "C2": "01", "C3": "!"}
    Los textos vacíos se ignoran, pero se conserva el número de la fila
    (si la fila 2 está vacía, las clases se llaman C1 y C3).
    """
    if not isinstance(textos, (list, tuple)):
        raise ValueError("Las clases personalizadas deben enviarse en una lista.")

    clases = {}
    numero = 0
    for texto in textos:
        numero += 1
        if not isinstance(texto, str):
            raise ValueError("Cada clase personalizada debe ser un texto.")
        if texto == "":
            continue
        clases["C" + str(numero)] = texto

    if not clases:
        raise ValueError("Escriba al menos una clase personalizada con caracteres.")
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
    contrasena, intentos = generar_con_intentos(longitud, clases, obligatorias, max_intentos)
    return contrasena


def generar_con_intentos(longitud, clases, obligatorias=(), max_intentos=100_000):
    """Igual que generar_contrasena, pero también devuelve cuántas cadenas
    completas se probaron (la última es la aceptada)."""
    alfabeto, obligatorias = validar_parametros(longitud, clases, obligatorias)
    if type(max_intentos) is not int or max_intentos < 1:
        raise ValueError("max_intentos debe ser un entero positivo.")
    if contar_contrasenas(longitud, clases, obligatorias) == 0:
        raise ValueError("Configuración imposible: no hay contraseñas válidas "
                         "(hay más clases obligatorias que posiciones).")

    intentos = 0
    while intentos < max_intentos:
        intentos += 1
        candidata = ""
        for posicion in range(longitud):
            candidata += elegir_caracter(alfabeto)
        if cumple_clases(candidata, alfabeto, clases, obligatorias):
            return candidata, intentos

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
        "detalle_clases": describir_clases(clases, obligatorias),
        "total_descartadas": str(total_sin_restricciones - total),
        "fraccion_validas": total / total_sin_restricciones,
        "log10_total_sin_restricciones": round(logaritmo_decimal(total_sin_restricciones), 6),
        "log10_total": None,
        "log10_tiempo_esperado_segundos": None,
        "log10_tiempo_maximo_segundos": None,
    }
    if total > 0:
        logaritmos = escala_logaritmica(total, v)
        respuesta["log10_total"] = round(logaritmos["log10_total"], 6)
        respuesta["log10_tiempo_esperado_segundos"] = round(logaritmos["log10_tiempo_esperado"], 6)
        respuesta["log10_tiempo_maximo_segundos"] = round(logaritmos["log10_tiempo_maximo"], 6)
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


def describir_clases(clases, obligatorias):
    """Lista con nombre, tamaño y caracteres de cada clase (para mostrar)."""
    detalle = []
    for nombre, caracteres in clases.items():
        detalle.append({
            "nombre": nombre,
            "tamano": len(caracteres),
            "caracteres": caracteres,
            "obligatoria": nombre in obligatorias,
        })
    return detalle


# ---------------------------------------------------------------------------
# 8. Inclusión-exclusión paso a paso (visualización de la Proposición 1)
# ---------------------------------------------------------------------------

def desglose_inclusion_exclusion(longitud, clases, obligatorias=()):
    """Devuelve cada término de la suma de inclusión-exclusión.

    Para cada subconjunto J de K se muestra:
      - el signo (-1)^|J|
      - los caracteres que quedan: q - suma de c_j (j en J)
      - el término (q - suma c_j)^n
      - la suma acumulada hasta ese paso
    Al final, el total coincide con contar_contrasenas (se comprueba en las pruebas).
    """
    alfabeto, obligatorias = validar_parametros(longitud, clases, obligatorias)
    q = len(alfabeto)

    pasos = []
    acumulado = 0
    expresion = ""
    for cantidad in range(len(obligatorias) + 1):
        for subconjunto in combinations(obligatorias, cantidad):
            prohibidos = 0
            for nombre in subconjunto:
                prohibidos += len(clases[nombre])
            disponibles = q - prohibidos
            termino = disponibles ** longitud

            if cantidad % 2 == 0:
                signo = "+"
                acumulado += termino
            else:
                signo = "-"
                acumulado -= termino

            # Texto de la expresión, por ejemplo "5^3 - 3^3 - 3^3 + 1^3"
            potencia = str(disponibles) + "^" + str(longitud)
            if expresion == "":
                expresion = potencia
            else:
                expresion += " " + signo + " " + potencia

            pasos.append({
                "subconjunto": list(subconjunto),
                "tamano_subconjunto": cantidad,
                "signo": signo,
                "caracteres_prohibidos": prohibidos,
                "caracteres_disponibles": disponibles,
                "termino": str(termino),
                "acumulado": str(acumulado),
            })

    total_sin_restricciones = q ** longitud
    return {
        "longitud": longitud,
        "tamano_alfabeto": q,
        "clases": describir_clases(clases, obligatorias),
        "cantidad_obligatorias": len(obligatorias),
        "cantidad_subconjuntos": len(pasos),
        "expresion": expresion,
        "pasos": pasos,
        "total_contrasenas": str(acumulado),
        "total_sin_restricciones": str(total_sin_restricciones),
        "total_descartadas": str(total_sin_restricciones - acumulado),
        "fraccion_validas": acumulado / total_sin_restricciones,
    }


# ---------------------------------------------------------------------------
# 9. Enumeración exhaustiva: biyección entre A^n y Z_(q^n)
#    Cada número k en {0, ..., q^n - 1} escrito en base q es una cadena.
# ---------------------------------------------------------------------------

MAXIMO_ENUMERACION = 1000


def cadena_desde_indice(indice, alfabeto, longitud):
    """Convierte k en la cadena cuyas cifras en base q son los símbolos.

    k = d_(n-1)*q^(n-1) + ... + d_1*q + d_0  y la cadena es
    alfabeto[d_(n-1)] ... alfabeto[d_0].
    Ejemplo con alfabeto "ab01!" (q = 5): k = 7 = 0*25 + 1*5 + 2 -> "ab0".
    """
    q = len(alfabeto)
    if type(indice) is not int or indice < 0 or indice >= q ** longitud:
        raise ValueError("El índice debe estar entre 0 y q^n - 1.")

    cifras = []
    for posicion in range(longitud):
        cifras.append(indice % q)      # residuo: cifra menos significativa
        indice = indice // q           # cociente: lo que falta por escribir

    cadena = ""
    for cifra in reversed(cifras):
        cadena += alfabeto[cifra]
    return cadena


def clases_faltantes(cadena, clases, obligatorias):
    """Nombres de las clases obligatorias que NO aparecen en la cadena."""
    faltan = []
    for nombre in obligatorias:
        encontrada = False
        for caracter in cadena:
            if caracter in clases[nombre]:
                encontrada = True
                break
        if not encontrada:
            faltan.append(nombre)
    return faltan


def enumerar_cadenas(longitud, clases, obligatorias=(), maximo=MAXIMO_ENUMERACION):
    """Recorre TODAS las cadenas de A^n (solo para casos pequeños).

    Sirve para ver cuáles son válidas y cuáles se descartan, y para
    comprobar el conteo de inclusión-exclusión de forma independiente.
    """
    alfabeto, obligatorias = validar_parametros(longitud, clases, obligatorias)
    q = len(alfabeto)
    total = q ** longitud
    if total > maximo:
        raise ValueError("Hay " + str(total) + " cadenas; la enumeración solo se "
                         "muestra hasta " + str(maximo) + ". Reduzca n o el alfabeto.")

    cadenas = []
    validas = 0
    for indice in range(total):
        cadena = cadena_desde_indice(indice, alfabeto, longitud)
        faltan = clases_faltantes(cadena, clases, obligatorias)
        if len(faltan) == 0:
            validas += 1
        cadenas.append({"indice": indice, "cadena": cadena,
                        "valida": len(faltan) == 0, "clases_faltantes": faltan})

    return {
        "longitud": longitud,
        "tamano_alfabeto": q,
        "total_cadenas": total,
        "validas": validas,
        "descartadas": total - validas,
        "cadenas": cadenas,
    }


# ---------------------------------------------------------------------------
# 10. Curva de entropía y escala logarítmica (comparador)
# ---------------------------------------------------------------------------

LONGITUD_MAXIMA_CURVA = 128


def logaritmo_decimal(total):
    """log10(N) para enteros de cualquier tamaño (math.log10 acepta int grandes)."""
    if type(total) is not int or total < 1:
        raise ValueError("El logaritmo solo está definido para N >= 1.")
    return math.log10(total)


def escala_logaritmica(total, velocidad):
    """Logaritmos base 10 de N y de los tiempos, para gráficas en escala log.

    log10(N / V) = log10(N) - log10(V)
    log10((N + 1) / (2V)) = log10(N + 1) - log10(2V)
    """
    v = convertir_positivo(velocidad, "La velocidad")
    log_v = float(v.log10())
    log_dos_v = float((2 * v).log10())
    return {
        "log10_total": logaritmo_decimal(total),
        "log10_tiempo_maximo": logaritmo_decimal(total) - log_v,
        "log10_tiempo_esperado": logaritmo_decimal(total + 1) - log_dos_v,
    }


def referencias_tiempo():
    """Marcas para la escala logarítmica de tiempos (log10 de segundos)."""
    referencias = [
        ("1 segundo", Decimal(1)),
        ("1 hora", Decimal(3600)),
        ("1 día", Decimal(86400)),
        ("1 año", Decimal(SEGUNDOS_POR_ANIO)),
        ("1000 años", Decimal(SEGUNDOS_POR_ANIO) * 1000),
        ("Edad del universo", EDAD_UNIVERSO_ANIOS * SEGUNDOS_POR_ANIO),
    ]
    marcas = []
    for etiqueta, segundos in referencias:
        marcas.append({"etiqueta": etiqueta, "log10_segundos": round(float(segundos.log10()), 4)})
    return marcas


def curva_entropia(clases, obligatorias=(), desde=1, hasta=32):
    """Puntos (n, H) para dibujar cómo crece la entropía con la longitud.

    Si para una longitud no hay contraseñas válidas (N = 0), H es None.
    """
    validar_longitud(desde)
    validar_longitud(hasta)
    if desde > hasta:
        raise ValueError("La longitud inicial no puede ser mayor que la final.")
    if hasta - desde + 1 > LONGITUD_MAXIMA_CURVA:
        raise ValueError("La curva admite como máximo " + str(LONGITUD_MAXIMA_CURVA)
                         + " longitudes.")

    alfabeto, obligatorias = validar_clases(clases, obligatorias)
    puntos = []
    for longitud in range(desde, hasta + 1):
        total = contar_contrasenas(longitud, clases, obligatorias)
        entropia = None
        if total > 0:
            entropia = round(entropia_bits(total), 4)
        puntos.append({"longitud": longitud, "entropia_bits": entropia,
                       "bits_por_caracter": round(math.log2(len(alfabeto)), 4)})
    return puntos


# ---------------------------------------------------------------------------
# 11. Unidad 5: simulación del rechazo byte por byte
# ---------------------------------------------------------------------------

ALFABETO_DEMOSTRACION = (CLASES_PREDEFINIDAS["minusculas"] + CLASES_PREDEFINIDAS["mayusculas"]
                         + CLASES_PREDEFINIDAS["digitos"] + CLASES_PREDEFINIDAS["simbolos"])
MAXIMO_BYTES_SIMULACION = 200_000


def obtener_bytes(cantidad, bytes_fuente=None):
    """Bytes de secrets o, en las pruebas, una lista fija de bytes conocida."""
    if type(cantidad) is not int or cantidad < 1 or cantidad > MAXIMO_BYTES_SIMULACION:
        raise ValueError("La cantidad de bytes debe estar entre 1 y "
                         + str(MAXIMO_BYTES_SIMULACION) + ".")
    if bytes_fuente is None:
        return list(secrets.token_bytes(cantidad))

    datos = list(bytes_fuente)
    if len(datos) != cantidad:
        raise ValueError("La lista de bytes no tiene la cantidad indicada.")
    for b in datos:
        if type(b) is not int or b < 0 or b > 255:
            raise ValueError("Cada byte debe ser un entero entre 0 y 255.")
    return datos


def validar_tamano_byte(t):
    """Con un solo byte (m = 256) el alfabeto debe tener entre 2 y 256 símbolos."""
    if type(t) is not int or t < 2 or t > 256:
        raise ValueError("Para la simulación use un alfabeto entre 2 y 256 caracteres.")


def simular_rechazo(t, cantidad, bytes_fuente=None):
    """Simula paso a paso la elección de caracteres con rechazo.

    Para cada byte b:
      - si b < limite  -> se acepta y el índice es b mod t
      - si b >= limite -> se rechaza (sesgo eliminado)
    """
    validar_tamano_byte(t)
    datos = obtener_bytes(cantidad, bytes_fuente)
    limite = limite_rechazo(256, t)

    pasos = []
    aceptados = 0
    for b in datos:
        aceptado = b < limite
        residuo = b % t
        caracter = None
        if aceptado:
            aceptados += 1
            if t <= len(ALFABETO_DEMOSTRACION):
                caracter = ALFABETO_DEMOSTRACION[residuo]
        pasos.append({
            "byte": b,
            "aceptado": aceptado,
            "residuo": residuo,
            "caracter": caracter,
            "cociente": b // t,
        })

    return {
        "tamano_alfabeto": t,
        "limite": limite,
        "pasos": pasos,
        "aceptados": aceptados,
        "rechazados": len(datos) - aceptados,
    }


def estadistico_chi_cuadrado(conteos):
    """X^2 = suma de (observado - esperado)^2 / esperado, con esperado uniforme."""
    if not conteos:
        raise ValueError("Se necesita al menos una categoría.")
    total = 0
    for observado in conteos:
        total += observado
    if total == 0:
        return 0.0
    esperado = total / len(conteos)
    suma = 0.0
    for observado in conteos:
        suma += (observado - esperado) ** 2 / esperado
    return suma


def distribucion_residuos(t, cantidad, bytes_fuente=None):
    """Cuenta cuántas veces sale cada residuo con y sin rechazo.

    Sin rechazo: se usan todos los bytes con b mod t (hay sesgo si t no divide 256).
    Con rechazo: solo se usan los bytes b < limite.
    """
    validar_tamano_byte(t)
    datos = obtener_bytes(cantidad, bytes_fuente)
    limite = limite_rechazo(256, t)

    sin_rechazo = [0] * t
    con_rechazo = [0] * t
    for b in datos:
        sin_rechazo[b % t] += 1
        if b < limite:
            con_rechazo[b % t] += 1

    aceptados = 0
    for cantidad_residuo in con_rechazo:
        aceptados += cantidad_residuo

    return {
        "tamano_alfabeto": t,
        "muestras": len(datos),
        "limite": limite,
        "conteo_sin_rechazo": sin_rechazo,
        "conteo_con_rechazo": con_rechazo,
        "aceptados": aceptados,
        "preimagenes_teoricas": contar_preimagenes(256, t),
        "chi_cuadrado_sin_rechazo": round(estadistico_chi_cuadrado(sin_rechazo), 4),
        "chi_cuadrado_con_rechazo": round(estadistico_chi_cuadrado(con_rechazo), 4),
        "grados_libertad": t - 1,
        "valor_critico_1_por_ciento": round(valor_critico_chi_cuadrado(t - 1), 4),
    }


def valor_critico_chi_cuadrado(grados, z=2.326):
    """Percentil 99 aproximado de chi-cuadrado (fórmula de Wilson-Hilferty).

    Si X^2 supera este valor, se rechaza la uniformidad con alfa = 0,01.
    """
    if type(grados) is not int or grados < 1:
        raise ValueError("Los grados de libertad deben ser un entero positivo.")
    termino = 2 / (9 * grados)
    return grados * (1 - termino + z * math.sqrt(termino)) ** 3
