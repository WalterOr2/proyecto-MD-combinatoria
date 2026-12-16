# Resultados de las pruebas

Proyecto: Generador de contraseñas y calculadora de fuerza bruta — Matemática Discreta I, ESPOCH.
Fecha de ejecución: 15/12/2026. Equipo: Intel Xeon @ 2.30 GHz (4 núcleos), 15 GB de RAM,
Linux x86_64 (Ubuntu 24.04), Python 3.13.18, PostgreSQL 16.15.
Las cifras de rendimiento dependen del equipo; los conteos y valores matemáticos deben coincidir exactamente.

## 1. Banco automatizado (un solo comando)

```powershell
python -m pytest tests -v --cov=src --cov-branch --cov-report=term-missing
```

El primer caso que se ejecuta es `test_ejemplo_minimo_72_con_clases_pequenas` (el ejemplo del
anteproyecto): pytest recorre los archivos en orden alfabético y `test_nucleo.py` va antes que
`test_web_api.py`. Se comprueba con `python -m pytest tests --collect-only -q`.

| Escenario | Resultado |
|---|---|
| Sin PostgreSQL (sin `.env`) | **32 passed, 2 skipped** |
| Con PostgreSQL configurado | **34 passed** |
| Cobertura de `src/nucleo.py` | **100 %** (175 sentencias, 86 ramas) |
| Cobertura de todo `src/` con PostgreSQL | **100 %** (253 sentencias, 88 ramas) |

| Archivo | Pruebas |
|---|---:|
| `tests/test_nucleo.py` | 25 |
| `tests/test_web_api.py` | 9 (2 requieren PostgreSQL) |
| **Total** | **34** |

## 2. Contraste con el cálculo manual

| Caso | Cálculo a mano | Programa | Prueba |
|---|---|---|---|
| A = {a,b,0,1,!}, n = 3, K = {C1, C2} | 5³ − 3³ − 3³ + 1³ = 72 | 72 | `test_ejemplo_minimo_72_con_clases_pequenas` |
| Sin obligatorias | 26⁸ y 94¹² | iguales | `test_sin_obligatorias_es_q_a_la_n` |
| q = 94, n = 12, 4 obligatorias | 333061772956016262512640 | idéntico | `test_cuatro_clases_obligatorias_n_12` |
| 4 obligatorias, n = 3 | 0 (palomar) | 0 | `test_mas_obligatorias_que_posiciones_da_cero` |
| Tiempos con N = 100, V = 10 | 10 s y 101/20 = 5,05 s | 10 y 5,05 | `test_tiempos_y_entropia` |
| División euclidiana | 256 = 2·94 + 68 | (2, 68) | `test_division_y_preimagenes_256_entre_94` |
| Biyección base 5 | 7 = 0·25 + 1·5 + 2 → "ab0" | "ab0" | `test_biyeccion_base_q` |
| Chi-cuadrado | (20−10)²/10 + (0−10)²/10 = 20 | 20 | `test_chi_cuadrado` |

## 3. Una prueba por proposición

| Proposición | Pruebas |
|---|---|
| P1 Inclusión-exclusión | `test_conteo_coincide_con_enumeracion_exhaustiva` (n = 1…4, todas las cadenas) |
| P2 Intentos esperados (N+1)/2 | `test_media_de_posiciones_es_n_mas_1_sobre_2` (los 4! órdenes, con Decimal) |
| P3 División euclidiana y rechazo (U5) | `test_division_y_preimagenes_256_entre_94`, `test_indice_uniforme_nunca_usa_bytes_rechazados` |
| P4 Biyección Aⁿ ↔ Z_(qⁿ) | `test_biyeccion_base_q` (27 cadenas distintas con "xyz") |

## 4. Casos de borde

Longitud 0, 1001 o booleana; sin clases; clases repetidas o desconocidas; obligatoria no
seleccionada; más obligatorias que posiciones (N = 0); velocidad 0; cadena vacía o con caracteres
fuera de A; índice fuera de Z_(qⁿ); t fuera de 2…256; n = 1000 (N de 1974 dígitos exactos);
PostgreSQL apagado o con error de codificación en Windows (la API responde 503).

Validaciones de entrada (prueba `test_rangos_de_indice_uniforme_y_velocidad` y `test_errores_comprensibles`):
`indice_uniforme` acepta solo enteros 1 ≤ t ≤ 256 (con t = 257 el bucle de rechazo no terminaría
porque c = 0); la velocidad se rechaza si es texto no numérico, NaN, infinito o ≤ 0, también cuando
N = 0. En la API esos errores responden 400; los de esquema (por ejemplo, longitud "doce"), 422.

## 5. Uniformidad (chi-cuadrado, 10⁶ muestras)

```text
t = 94 | muestras = 1000000 | valor crítico (alfa = 0,01): 127.64
núcleo con rechazo: X^2 = 82.16 -> no se rechaza la uniformidad
b mod t sin rechazo: X^2 = 26915.54 -> se rechaza la uniformidad
```

Es una prueba estadística, no una demostración: en esta ejecución no se rechaza la hipótesis de
uniformidad del núcleo y sí la de `b mod t`. El valor del núcleo cambia en cada ejecución.

## 6. Rendimiento real (milisegundos, promedio de 200 ejecuciones)

| n | k | Dígitos de N | contar (ms) | analizar (ms) | generar (ms) |
|---:|---:|---:|---:|---:|---:|
| 8 | 0 | 16 | 0.0009 | 0.0092 | 0.0186 |
| 12 | 4 | 24 | 0.0048 | 0.0251 | 0.0357 |
| 64 | 4 | 127 | 0.0064 | 0.0325 | 0.1125 |
| 256 | 4 | 506 | 0.0113 | 0.0721 | 0.4294 |
| 1000 | 4 | 1974 | 0.0728 | 0.7271 | 1.6943 |

Nota: las salidas de chi-cuadrado y de rendimiento se obtuvieron el mismo día, antes de añadir las
validaciones de entrada anteriores, que no cambian el algoritmo de rechazo ni las fórmulas.

## 7. Prueba de la interfaz

Se recorrieron las cinco pestañas en Chromium, en tema oscuro y claro y en vista de celular:
generación (contraseña de 16 caracteres con las 4 clases), calculadora, los 16 términos de
inclusión-exclusión para n = 12, sesgo para t = 94, 62 y 64 (256 = 2·94 + 68, límite 188),
guardado y listado del historial con y sin PostgreSQL, y los mensajes de error con n = 0, n = 3,
sin clases, n = 1000 y t = 300. Sin errores de JavaScript (solo las respuestas 400 esperadas).

Evidencias completas: `docs/evidencias/`.
