"""API web con FastAPI. Solo recibe datos, llama al núcleo y devuelve JSON.

Ninguna fórmula matemática se escribe aquí: todas están en src/nucleo.py.
Ejecutar desde la raíz del repositorio:
    python -m uvicorn src.main:app --reload
"""

from pathlib import Path

import psycopg2
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src import database, nucleo

CARPETA_FRONTEND = Path(__file__).resolve().parent / "frontend"

app = FastAPI(title="Generador de contraseñas y calculadora de fuerza bruta")
app.mount("/static", StaticFiles(directory=CARPETA_FRONTEND), name="static")


# ---------------------------------------------------------------------------
# Modelos de entrada (Pydantic valida tipos y campos obligatorios)
# ---------------------------------------------------------------------------

class Escenario(BaseModel):
    longitud: int
    clases: list[str]
    obligatorias: list[str] = []
    velocidad: str = "1000"           # texto para no perder precisión ("1e10")
    perfil: str = "personalizado"     # o un perfil de nucleo.PERFILES_ATAQUE


class PedidoGenerar(BaseModel):
    longitud: int
    clases: list[str]
    obligatorias: list[str] = []


class PedidoComparar(BaseModel):
    escenario_a: Escenario
    escenario_b: Escenario


# ---------------------------------------------------------------------------
# Errores: mensajes comprensibles, sin trazas internas
# ---------------------------------------------------------------------------

def respuesta_error(codigo, mensaje):
    return JSONResponse(status_code=codigo, content={"detalle": mensaje})


@app.exception_handler(ValueError)
def error_de_valor(peticion, error):
    return respuesta_error(400, str(error))


@app.exception_handler(NotImplementedError)
def error_pendiente(peticion, error):
    return respuesta_error(501, "Función pendiente de implementar: " + str(error))


@app.exception_handler(RuntimeError)
def error_de_generacion(peticion, error):
    return respuesta_error(422, str(error))


@app.exception_handler(psycopg2.Error)
def error_de_base_de_datos(peticion, error):
    return respuesta_error(503, "El historial no está disponible (PostgreSQL). "
                                "Los cálculos y la generación siguen funcionando.")


@app.exception_handler(RequestValidationError)
def error_de_formato(peticion, error):
    campos = []
    for detalle in error.errors():
        ubicacion = detalle.get("loc", [])
        if len(ubicacion) > 0:
            campos.append(str(ubicacion[-1]))
    return respuesta_error(422, "Datos con formato incorrecto en: " + ", ".join(campos))


# ---------------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------------

def analizar(escenario):
    """Convierte la petición en una llamada a la función del núcleo."""
    clases = nucleo.elegir_clases(escenario.clases)
    if escenario.perfil == "personalizado":
        return nucleo.analizar_escenario(escenario.longitud, clases,
                                         escenario.obligatorias, escenario.velocidad)
    return nucleo.analizar_con_perfil(escenario.longitud, clases,
                                      escenario.obligatorias, escenario.perfil)


tabla_creada = False


def preparar_historial():
    """Crea la tabla la primera vez que se usa el historial."""
    global tabla_creada
    if not tabla_creada:
        database.crear_tabla()
        tabla_creada = True


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

@app.get("/")
def pagina_principal():
    return FileResponse(CARPETA_FRONTEND / "index.html")


@app.post("/api/calcular")
def calcular(escenario: Escenario):
    return analizar(escenario)


@app.post("/api/generar")
def generar(pedido: PedidoGenerar):
    clases = nucleo.elegir_clases(pedido.clases)
    contrasena = nucleo.generar_contrasena(pedido.longitud, clases, pedido.obligatorias)
    # La contraseña solo se devuelve al usuario: no se guarda ni se registra.
    return JSONResponse(content={"contrasena": contrasena},
                        headers={"Cache-Control": "no-store"})


@app.post("/api/comparar")
def comparar(pedido: PedidoComparar):
    # La misma función de análisis se usa dos veces: no se duplica el algoritmo.
    return {
        "escenario_a": analizar(pedido.escenario_a),
        "escenario_b": analizar(pedido.escenario_b),
    }


@app.get("/api/sesgo-modular")
def sesgo_modular(tamano: int = 94):
    if tamano < 1 or tamano > 256:
        raise ValueError("Para la visualización use un alfabeto entre 1 y 256 caracteres.")
    return nucleo.analizar_sesgo_modular(tamano, 256)


@app.get("/api/historial")
def ver_historial():
    preparar_historial()
    return database.listar_experimentos()


@app.post("/api/historial")
def guardar_historial(escenario: Escenario):
    # Se recalcula en el servidor: no se confía en resultados enviados por el cliente.
    resultado = analizar(escenario)
    preparar_historial()
    nuevo_id = database.guardar_experimento(resultado)
    return {"id": nuevo_id, "resultado": resultado}


@app.delete("/api/historial/{id_experimento}")
def borrar_historial(id_experimento: int):
    preparar_historial()
    if not database.eliminar_experimento(id_experimento):
        return respuesta_error(404, "No existe el experimento " + str(id_experimento) + ".")
    return {"eliminado": id_experimento}
