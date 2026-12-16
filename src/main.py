"""API web con FastAPI: recibe datos, llama al núcleo y devuelve JSON.

Ejecutar desde la raíz:  python -m uvicorn src.main:app --reload
"""

from pathlib import Path

import psycopg2
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src import database, nucleo

CARPETA_FRONTEND = Path(__file__).resolve().parent / "frontend"

app = FastAPI(title="Generador de contraseñas y calculadora de fuerza bruta")
app.mount("/static", StaticFiles(directory=CARPETA_FRONTEND), name="static")


class Escenario(BaseModel):
    longitud: int
    clases: list[str]
    obligatorias: list[str] = []
    velocidad: str = "10000"      # texto para no perder precisión ("1e13")


@app.exception_handler(ValueError)
def error_de_valor(peticion, error):
    return JSONResponse(status_code=400, content={"detalle": str(error)})


@app.exception_handler(psycopg2.Error)
def error_de_base(peticion, error):
    return JSONResponse(status_code=503, content={
        "detalle": "El historial no está disponible (PostgreSQL). Lo demás sigue funcionando."})


@app.get("/")
def pagina_principal():
    return FileResponse(CARPETA_FRONTEND / "index.html")


@app.post("/api/calcular")
def calcular(e: Escenario):
    return nucleo.analizar(e.longitud, e.clases, e.obligatorias, e.velocidad)


@app.post("/api/generar")
def generar(e: Escenario):
    contrasena, intentos = nucleo.generar_contrasena(e.longitud, e.clases, e.obligatorias)
    # La contraseña solo se devuelve: no se guarda ni se registra.
    return JSONResponse(content={"contrasena": contrasena, "intentos": intentos},
                        headers={"Cache-Control": "no-store"})


@app.get("/api/sesgo")
def sesgo(t: int = 94):
    return nucleo.analizar_sesgo(t)


@app.get("/api/historial")
def ver_historial():
    return database.listar()


@app.post("/api/historial")
def guardar_historial(e: Escenario):
    # Se recalcula en el servidor: no se confía en los datos del navegador.
    resultado = nucleo.analizar(e.longitud, e.clases, e.obligatorias, e.velocidad)
    return {"id": database.guardar(resultado)}
