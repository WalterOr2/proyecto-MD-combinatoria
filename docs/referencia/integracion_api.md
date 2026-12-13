# Contrato de integración con FastAPI (para el Desarrollador Full Stack)

Explica cómo la API (`src/main.py`) usa el núcleo. La lista completa de endpoints está en el README.

## Funciones que Sebastián puede importar

```python
from nucleo import analizar_escenario, generar_contrasena, elegir_clases
```

### 1. Analizar un escenario

```python
clases = elegir_clases(["minusculas", "mayusculas", "digitos", "simbolos"])

respuesta = analizar_escenario(
    longitud=12,
    clases=clases,
    obligatorias=["minusculas", "mayusculas", "digitos", "simbolos"],
    velocidad="1e10"
)
```

`respuesta` es un diccionario que se puede devolver como JSON. Ejemplo abreviado:

```json
{
  "longitud": 12,
  "tamano_alfabeto": 94,
  "clases_obligatorias": ["minusculas", "mayusculas", "digitos", "simbolos"],
  "total_contrasenas": "333061772956016262512640",
  "entropia_bits": 78.1401,
  "clasificacion_educativa": "Aceptable",
  "tiempo_maximo_segundos": "3.33062E+13",
  "tiempo_esperado_segundos": "1.66531E+13",
  "velocidad_intentos_segundo": "1e10",
  "perfil_ataque": "Personalizado (valor hipotético)",
  "modelo": "Repetición permitida y selección uniforme"
}
```

**Importante:** `total_contrasenas` y los tiempos se envían como *cadenas*. No deben convertirse a `Number` en JavaScript porque pueden superar el límite de precisión segura.

### 2. Generar una contraseña

```python
nueva = generar_contrasena(
    longitud=12,
    clases=clases,
    obligatorias=["minusculas", "mayusculas", "digitos", "simbolos"]
)
```

La API puede devolver esta contraseña directamente **al usuario que la solicita**; nunca debe guardarla en tablas ni registrarla en logs. El núcleo ya comprueba configuraciones imposibles (`N=0`) y limita los intentos de generación.

### 3. Manejo de errores

- `ValueError`: parámetros no válidos o escenario imposible.
- `RuntimeError`: no se consiguió una contraseña válida dentro del límite de intentos.
- Estas excepciones deben traducirse a errores HTTP adecuados en FastAPI, sin mostrar trazas internas al usuario.

### 4. Trabajo pendiente de integración

- Crear rutas HTTP, modelos de petición y validación en FastAPI.
- Implementar interfaz HTML, CSS y JavaScript.
- Opcionalmente guardar **parámetros y resultados** en PostgreSQL.
- Añadir pruebas de integración y revisar la gestión de errores.
- No afirmar que el sistema completo ya está desarrollado.

### 5. Perfiles opcionales

Si el usuario elige un perfil en la interfaz, puede llamarse a:

```python
from nucleo import analizar_con_perfil
respuesta = analizar_con_perfil(12, clases, list(clases), "offline_lento")
```

Los perfiles del documento matemático son **ejemplos orientativos**, no benchmarks actualizados. El resultado indica el perfil además de la velocidad.


## Funciones agregadas para las visualizaciones

| Endpoint | Función del núcleo |
|---|---|
| `POST /api/inclusion-exclusion` | `desglose_inclusion_exclusion(longitud, clases, obligatorias)` |
| `POST /api/enumerar` | `enumerar_cadenas(longitud, clases, obligatorias)` (hasta 1000 cadenas) |
| `POST /api/curva-entropia` | `curva_entropia(clases, obligatorias, desde, hasta)` |
| `GET /api/referencias-tiempo` | `referencias_tiempo()` |
| `GET /api/simular-rechazo` | `simular_rechazo(t, cantidad)` |
| `GET /api/distribucion-residuos` | `distribucion_residuos(t, cantidad)` |
| `POST /api/generar` | `generar_con_intentos(...)` y `analizar_escenario(...)` |

Las clases personalizadas (`"clases_personalizadas": ["ab", "01", "!"]`) se convierten con
`construir_clases_personalizadas` en `{"C1": "ab", "C2": "01", "C3": "!"}`.
