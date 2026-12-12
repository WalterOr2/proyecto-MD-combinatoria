# Resultados de las pruebas

Proyecto: Generador de contraseñas y calculadora de fuerza bruta — Matemática Discreta I, ESPOCH.
Fecha de ejecución: 12/12/2026. Entorno de pruebas: Linux x86_64, Python 3.13.18, PostgreSQL 16.
Bibliotecas: fastapi 0.168, uvicorn 0.56, psycopg2-binary 2.9.13, pytest 9.2, pytest-cov 7.1, httpx 0.29.

> Estos resultados se obtuvieron en el entorno de pruebas. Antes de usarlos en el informe, cada
> integrante debe repetir los comandos en su computadora con Windows y sustituir las cifras de
> rendimiento (que dependen del equipo) por las suyas. Los conteos de pruebas y los valores
> matemáticos deben coincidir exactamente.

## 1. Banco automatizado (un solo comando)

```powershell
python -m pytest tests -v --cov=src.nucleo --cov-branch --cov-report=term-missing
```

| Escenario | Resultado |
|---|---|
| Sin PostgreSQL (sin `.env`) | **118 passed, 2 skipped**, 1 aviso externo |
| Con PostgreSQL configurado | **120 passed**, 1 aviso externo |
| Cobertura de `src/nucleo.py` | **100 %** (463 sentencias, 230 ramas, 0 sin cubrir) |

El aviso es `StarletteDeprecationWarning` de la biblioteca FastAPI/Starlette; no proviene del proyecto.
Las 2 omitidas sin PostgreSQL son las del historial
(`test_guardar_listar_y_eliminar_conserva_exactitud` y `test_guardar_configuracion_imposible`).

### Pruebas por archivo

| Archivo | Pruebas | Estado | Origen |
|---|---:|---|---|
| `tests/test_nucleo.py` | 47 | todas pasan | conservadas sin cambios |
| `tests/test_unidad5.py` | 12 | todas pasan | conservadas sin cambios |
| `tests/test_web_api.py` | 14 | todas pasan (2 requieren PostgreSQL) | conservadas sin cambios |
| `tests/test_visualizaciones.py` | 31 | todas pasan | **nuevas** |
| `tests/test_api_visualizaciones.py` | 16 | todas pasan | **nuevas** (incluye 2 de conexión en Windows) |
| **Total** | **120** | | 73 originales + 47 nuevas |

Ninguna prueba original se eliminó ni se modificó.

## 2. Contraste con el cálculo manual (D2)

| Caso | Cálculo a mano | Salida del programa | Prueba |
|---|---|---|---|
| Ejemplo mínimo A = {a,b,0,1,!}, n = 3, K = {C1, C2} | 5³ − 3³ − 3³ + 1³ = 125 − 27 − 27 + 1 = 72 | 72 | `test_01_ejemplo_minimo_anteproyecto_72` |
| Suma acumulada del desglose | 125, 98, 71, 72 | 125, 98, 71, 72 | `test_01_desglose_del_ejemplo_72` |
| Enumeración de A³ | 72 válidas, 53 descartadas | 72 y 53 | `test_enumeracion_del_ejemplo_72` |
| Entropía | log₂ 72 ≈ 6,169925 bits | 6,1699 | ídem |
| Tiempos con r = 1000 | 72/1000 = 0,072 s; 73/2000 = 0,0365 s | 7,20000E-2 y 3,65000E-2 | `test_01_calcular_ejemplo_72` |
| Sin obligatorias, q = 4, n = 3 | 4³ = 64 | 64 | `test_producto_sin_obligatorias` |
| 4 clases de 1 carácter, n = 4 | 4! = 24 | 24 | `test_cuatro_clases_en_cuatro_posiciones` |
| 4 clases obligatorias, n = 3 | 0 (palomar) | 0 | `test_cuatro_clases_en_tres_posiciones` |
| q = 94, n = 12, 4 obligatorias | 333061772956016262512640 | idéntico | `test_caso_grande_del_matematico` |
| División euclidiana | 256 = 2·94 + 68 | (2, 68) | `test_01_ejemplo_256_y_94` |
| Preimágenes de b mod 94 | 68 con 3 y 26 con 2 | 68 y 26 | `test_proposicion_3_caso_94` |
| Límite y aceptación | 2·94 = 188; 188/256 = 0,734375 | 188; 0,734375 | `test_limites_del_fundamento` |
| Biyección base 5 | 7 = 0·25 + 1·5 + 2 → "ab0" | "ab0" | `test_proposicion_4_ejemplo_a_mano` |
| Chi-cuadrado a mano | (2−5)²/5 + (8−5)²/5 = 3,6 | 3,6 | `test_chi_cuadrado_a_mano` |

## 3. Una prueba por proposición

| Proposición | Pruebas |
|---|---|
| P1 Inclusión-exclusión | `test_proposicion_1_inclusion_exclusion_contra_enumeracion`, `test_proposicion_1_suma_completa_da_cero_sin_atajo`, `test_desglose_coincide_con_conteo_en_casos_variados` |
| P2 Intentos esperados (N+1)/2 | `test_proposicion_2_media_de_intentos_es_n_mas_1_sobre_2` |
| P3 División euclidiana y rechazo (U5) | `test_proposicion_3_preimagenes_contra_enumeracion`, `test_proposicion_3_caso_94`, `test_proposicion_3_rechazo_deja_preimagenes_iguales` |
| P4 Biyección Aⁿ ↔ Z_(qⁿ) (inducción) | `test_proposicion_4_ejemplo_a_mano`, `test_proposicion_4_es_biyectiva_para_varias_longitudes` |

## 4. Casos de borde cubiertos

Longitud 0, 1001, decimal o booleana; conjunto de clases vacío; clases repetidas o que se solapan;
obligatoria no seleccionada; más clases obligatorias que posiciones (N = 0); velocidad 0, negativa,
infinita o no numérica; cadena vacía; índice fuera de Z_(qⁿ); t = 1 y t > 256 en la simulación; bytes
fuera de 0…255; enumeración de más de 1000 cadenas; curva con más de 128 longitudes; PostgreSQL apagado
(la API responde 503 en el historial y el resto sigue funcionando).

## 5. Uniformidad (chi-cuadrado)

```powershell
python scripts/prueba_chi_cuadrado.py
```

```text
Alfabeto t = 94 | muestras = 1000000 | grados de libertad = 93
Valor crítico aproximado (alfa = 0,01): 127.64
1. elegir_caracter() del núcleo: X^2 = 106.27 -> NO se rechaza uniformidad
2. b mod t sin rechazo:          X^2 = 26994.85 -> SE RECHAZA uniformidad
```

El valor de X² del núcleo cambia en cada ejecución (es aleatorio); debe quedar casi siempre por
debajo de 127,64. El de `b mod t` sin rechazo queda siempre muy por encima.

## 6. Rendimiento real

```powershell
python scripts/medir_rendimiento.py
```

Promedio de 200 ejecuciones por celda, en milisegundos (dependen del equipo):

| n | Obligatorias (k) | Dígitos de N | contar_contrasenas | analizar_escenario | generar_contrasena |
|---:|---:|---:|---:|---:|---:|
| 8 | 0 | 16 | 0.0045 | 0.0568 | 0.0182 |
| 12 | 0 | 24 | 0.0041 | 0.0606 | 0.0233 |
| 12 | 2 | 24 | 0.0068 | 0.0841 | 0.0388 |
| 12 | 4 | 24 | 0.0121 | 0.0966 | 0.0332 |
| 16 | 4 | 32 | 0.0091 | 0.0677 | 0.035 |
| 64 | 4 | 127 | 0.0102 | 0.0757 | 0.0885 |
| 256 | 4 | 506 | 0.0161 | 0.1145 | 0.362 |
| 1000 | 4 | 1974 | 0.1122 | 0.5534 | 1.2246 |

Incluso con n = 1000 (N de 1974 dígitos) el conteo exacto tarda alrededor de 0,1 ms: la suma tiene
solo 2^k términos (16 con k = 4), cada uno una potencia entera exacta.

## 7. Prueba de la interfaz

Se recorrieron las 6 pestañas en un navegador Chromium sin errores en la consola:
generador con el ejemplo de 72, calculadora con cálculo en vivo (al cambiar n a 3 aparece N = 0),
desglose de inclusión-exclusión (N = 5^3 − 3^3 − 3^3 + 1^3 = 72) con las 125 cadenas enumeradas,
comparador con escala logarítmica y curva de entropía, simulación byte por byte con histogramas
(X² sin rechazo ≫ 127,64; con rechazo < 127,64), y guardar, listar y eliminar en el historial.

Evidencias completas: `docs/evidencias/`.
