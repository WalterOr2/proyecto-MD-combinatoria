"""Pruebas de la API (sin navegador). Las del historial necesitan PostgreSQL."""

import os

import pytest
from fastapi.testclient import TestClient

from src import database
from src.main import app

cliente = TestClient(app)
ESCENARIO = {"longitud": 12, "clases": ["minusculas", "mayusculas", "digitos", "simbolos"],
             "obligatorias": ["minusculas", "mayusculas", "digitos", "simbolos"]}


def test_pagina_principal():
    assert "Generador de contraseñas" in cliente.get("/").text


def test_calcular_devuelve_n_como_texto():
    r = cliente.post("/api/calcular", json=ESCENARIO).json()
    assert r["total"] == "333061772956016262512640"


def test_generar_no_guarda_en_cache():
    respuesta = cliente.post("/api/generar", json=ESCENARIO)
    assert len(respuesta.json()["contrasena"]) == 12
    assert respuesta.headers["cache-control"] == "no-store"


def test_errores_comprensibles():
    respuesta = cliente.post("/api/calcular", json={"longitud": 0, "clases": ["digitos"]})
    assert respuesta.status_code == 400 and "longitud" in respuesta.json()["detalle"]
    assert cliente.post("/api/calcular", json={"longitud": "doce"}).status_code == 422
    for v in ("abc", "-1"):                         # error del modelo: 400, nunca 500
        assert cliente.post("/api/calcular", json={"longitud": 8, "clases": ["digitos"],
                                                   "velocidad": v}).status_code == 400


def test_sesgo():
    assert cliente.get("/api/sesgo?t=94").json()["limite"] == 188
    assert cliente.get("/api/sesgo?t=300").status_code == 400


def test_historial_sin_base_responde_503(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert cliente.get("/api/historial").status_code == 503


def test_error_de_codificacion_se_convierte_en_503(monkeypatch):
    def falla(*argumentos, **opciones):
        raise UnicodeDecodeError("utf-8", b"\xf3", 0, 1, "byte inválido")
    monkeypatch.setenv("DATABASE_URL", "postgresql://x@localhost/x")
    monkeypatch.setattr(database.psycopg2, "connect", falla)
    assert cliente.post("/api/historial", json=ESCENARIO).status_code == 503


@pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="requiere PostgreSQL (.env)")
def test_historial_guarda_y_lista_sin_contrasenas():
    nuevo = cliente.post("/api/historial", json=ESCENARIO).json()["id"]
    filas = cliente.get("/api/historial").json()
    assert filas[0]["id"] == nuevo and filas[0]["total"] == "333061772956016262512640"
    assert "contrasena" not in filas[0]


@pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="requiere PostgreSQL (.env)")
def test_historial_con_configuracion_imposible():
    imposible = dict(ESCENARIO, longitud=3)
    nuevo = cliente.post("/api/historial", json=imposible).json()["id"]
    assert cliente.get("/api/historial").json()[0]["id"] == nuevo
