"""Persistencia mínima del historial de experimentos en PostgreSQL.

- Solo guarda parámetros y resultados, NUNCA contraseñas.
- Consultas SQL directas y parametrizadas (%s), sin ORM.
- Las credenciales se leen de la variable de entorno DATABASE_URL (.env).
"""

import os
from decimal import Decimal
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO_TABLAS = RAIZ / "database" / "tablas.sql"

load_dotenv(RAIZ / ".env")


def conectar():
    """Abre una conexión nueva usando DATABASE_URL."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise psycopg2.OperationalError("No se configuró DATABASE_URL en el archivo .env.")
    try:
        return psycopg2.connect(url, connect_timeout=3)
    except UnicodeDecodeError:
        # En Windows con PostgreSQL en español, el servidor puede responder un
        # error de conexión (por ejemplo, contraseña incorrecta) con letras como
        # «ó» en otra codificación. Se convierte en un error de base de datos
        # para que la API responda 503 y la aplicación siga funcionando.
        raise psycopg2.OperationalError(
            "No se pudo conectar con PostgreSQL: revise usuario, contraseña y "
            "nombre de la base en DATABASE_URL (archivo .env).")


def crear_tabla():
    """Ejecuta database/tablas.sql (CREATE TABLE IF NOT EXISTS)."""
    sql = ARCHIVO_TABLAS.read_text(encoding="utf-8")
    conexion = conectar()
    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(sql)
    finally:
        conexion.close()


def numero_o_nulo(texto):
    """Convierte el texto de un resultado a Decimal, o None si no existe."""
    if texto is None:
        return None
    return Decimal(texto)


def describir_clases(resultado):
    """Texto corto con las clases, por ejemplo "C1{ab}*, C2{01}*, C3{!}".

    El asterisco marca las clases obligatorias. Las clases grandes se
    resumen con su tamaño: "minusculas(26)*". Nunca es una contraseña.
    """
    partes = []
    for clase in resultado.get("detalle_clases", []):
        if clase["tamano"] <= 10:
            texto = clase["nombre"] + "{" + clase["caracteres"] + "}"
        else:
            texto = clase["nombre"] + "(" + str(clase["tamano"]) + ")"
        if clase["obligatoria"]:
            texto += "*"
        partes.append(texto)
    return ", ".join(partes)


def guardar_experimento(resultado):
    """Guarda el resultado de analizar_escenario() y devuelve el id creado."""
    sql = """
        INSERT INTO experimentos (
            longitud, clases_seleccionadas, clases_obligatorias, tamano_alfabeto,
            total_contrasenas, entropia_bits, velocidad,
            tiempo_esperado_segundos, tiempo_maximo_segundos,
            perfil_ataque, descripcion_clases
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
    """
    valores = (
        resultado["longitud"],
        ",".join(resultado["clases_seleccionadas"]),
        ",".join(resultado["clases_obligatorias"]),
        resultado["tamano_alfabeto"],
        Decimal(resultado["total_contrasenas"]),
        resultado["entropia_bits"],
        Decimal(resultado["velocidad_intentos_segundo"]),
        numero_o_nulo(resultado["tiempo_esperado_segundos"]),
        numero_o_nulo(resultado["tiempo_maximo_segundos"]),
        resultado.get("perfil_ataque"),
        describir_clases(resultado),
    )
    conexion = conectar()
    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute(sql, valores)
                nuevo_id = cursor.fetchone()[0]
    finally:
        conexion.close()
    return nuevo_id


def cientifica_o_nulo(texto):
    """Tiempos en notación científica (se guardan con 6 cifras significativas)."""
    if texto is None:
        return None
    return format(Decimal(texto), ".5E")


def listar_experimentos(limite=50):
    """Devuelve los últimos experimentos. Los NUMERIC se envían como texto."""
    sql = """
        SELECT id, fecha, longitud, clases_seleccionadas, clases_obligatorias,
               tamano_alfabeto, total_contrasenas::text, entropia_bits, velocidad::text,
               tiempo_esperado_segundos::text, tiempo_maximo_segundos::text,
               perfil_ataque, descripcion_clases
        FROM experimentos
        ORDER BY id DESC
        LIMIT %s
    """
    conexion = conectar()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(sql, (limite,))
            filas = cursor.fetchall()
    finally:
        conexion.close()

    experimentos = []
    for fila in filas:
        obligatorias = []
        if fila[4]:
            obligatorias = fila[4].split(",")
        experimentos.append({
            "id": fila[0],
            "fecha": fila[1].strftime("%Y-%m-%d %H:%M:%S"),
            "longitud": fila[2],
            "clases_seleccionadas": fila[3].split(","),
            "clases_obligatorias": obligatorias,
            "tamano_alfabeto": fila[5],
            "total_contrasenas": fila[6],
            "entropia_bits": fila[7],
            "velocidad": fila[8],
            "tiempo_esperado_segundos": cientifica_o_nulo(fila[9]),
            "tiempo_maximo_segundos": cientifica_o_nulo(fila[10]),
            "perfil_ataque": fila[11],
            "descripcion_clases": fila[12],
        })
    return experimentos


def eliminar_experimento(id_experimento):
    """Elimina un experimento. Devuelve True si existía."""
    conexion = conectar()
    try:
        with conexion:
            with conexion.cursor() as cursor:
                cursor.execute("DELETE FROM experimentos WHERE id = %s", (id_experimento,))
                eliminado = cursor.rowcount > 0
    finally:
        conexion.close()
    return eliminado
