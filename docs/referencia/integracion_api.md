# Contrato de integración con FastAPI

La API (`src/main.py`) solo recibe datos, llama al núcleo y devuelve JSON. Ninguna fórmula se escribe en la API.

```python
from src import nucleo

nucleo.analizar(12, ["minusculas", "mayusculas", "digitos", "simbolos"],
                ["minusculas", "mayusculas", "digitos", "simbolos"], "1e13")
nucleo.generar_contrasena(12, ["minusculas", "digitos"], ["digitos"])   # (contraseña, intentos)
nucleo.analizar_sesgo(94)
```

`analizar` devuelve un diccionario con `q`, `total` (texto), `total_sin_restricciones`, `expresion`,
`entropia`, `clasificacion`, `tiempo_maximo`, `tiempo_esperado` y `tiempo_esperado_texto`.

| Método | Ruta | Cuerpo o parámetros | Errores |
|---|---|---|---|
| POST | `/api/calcular` | `{"longitud": 12, "clases": [...], "obligatorias": [...], "velocidad": "1e13"}` | 400 con el mensaje del núcleo; 422 si el formato es incorrecto |
| POST | `/api/generar` | igual que `/api/calcular` | 400 si la configuración es imposible |
| GET | `/api/sesgo?t=94` | `t` entre 2 y 256 | 400 |
| GET / POST | `/api/historial` | POST con el mismo cuerpo | 503 si PostgreSQL no está disponible |

Reglas: N se envía como **texto** (JavaScript pierde precisión con enteros mayores que 2^53 − 1),
la contraseña nunca se guarda y `/api/generar` responde con `Cache-Control: no-store`.
