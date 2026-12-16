"""Historial de experimentos en PostgreSQL (nunca se guardan contraseñas).

Las credenciales se leen de DATABASE_URL en el archivo .env.
"""

import os
from decimal import Decimal
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")


def conectar():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise psycopg2.OperationalError("No se configuró DATABASE_URL en el archivo .env.")
    try:
        conexion = psycopg2.connect(url, connect_timeout=3)
    except UnicodeDecodeError:
        # PostgreSQL en español (Windows) puede enviar el error con tildes en
        # otra codificación; se trata como error de conexión (respuesta 503).
        raise psycopg2.OperationalError("No se pudo conectar con PostgreSQL.")
    with conexion, conexion.cursor() as cursor:
        cursor.execute((RAIZ / "database" / "tablas.sql").read_text(encoding="utf-8"))
    return conexion


def guardar(resultado):
    """Guarda un resultado de nucleo.analizar() y devuelve su id."""
    sql = """INSERT INTO historial (longitud, clases, obligatorias, total_contrasenas,
                                       entropia_bits, velocidad, tiempo_esperado_segundos)
             VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id"""
    esperado = resultado["tiempo_esperado"]
    valores = (resultado["longitud"], ",".join(resultado["clases"]),
               ",".join(resultado["obligatorias"]), Decimal(resultado["total"]),
               resultado["entropia"], Decimal(resultado["velocidad"]),
               Decimal(esperado) if esperado else None)
    conexion = conectar()
    try:
        with conexion, conexion.cursor() as cursor:
            cursor.execute(sql, valores)
            return cursor.fetchone()[0]
    finally:
        conexion.close()


def listar():
    """Últimos 20 experimentos; los NUMERIC se envían como texto."""
    sql = """SELECT id, to_char(fecha, 'YYYY-MM-DD HH24:MI'), longitud, clases, obligatorias,
                    total_contrasenas::text, entropia_bits
             FROM historial ORDER BY id DESC LIMIT 20"""
    conexion = conectar()
    try:
        with conexion.cursor() as cursor:
            cursor.execute(sql)
            columnas = ["id", "fecha", "longitud", "clases", "obligatorias", "total", "entropia"]
            return [dict(zip(columnas, fila)) for fila in cursor.fetchall()]
    finally:
        conexion.close()
