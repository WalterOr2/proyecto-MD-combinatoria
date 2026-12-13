---
sidebar_position: 5
---

# Pruebas y verificación

## Comando único

```powershell
python -m pytest tests -v --cov=src.nucleo --cov-branch --cov-report=term-missing
```

Resultado esperado: **118 passed, 2 skipped** sin PostgreSQL y **120 passed** con PostgreSQL configurado.
Cobertura de `src/nucleo.py`: **100 %** de líneas y ramas.

## Organización

| Archivo | Contenido |
|---|---|
| `tests/test_nucleo.py` | Ejemplo de 72 primero, Proposiciones 1 y 2, casos de borde, entropía y tiempos |
| `tests/test_unidad5.py` | Proposición 3: los 256 bytes enumerados contra el teorema, límites 188/248/234 |
| `tests/test_visualizaciones.py` | Desglose de inclusión-exclusión, Proposición 4 (biyección en base *q*), curva, simulación |
| `tests/test_web_api.py` | Endpoints originales e historial con PostgreSQL real |
| `tests/test_api_visualizaciones.py` | Endpoints nuevos: clases personalizadas, enumeración, Unidad 5 |

Los valores esperados se calculan a mano o recorriendo los casos de forma independiente
(por ejemplo, filtrando las 125 cadenas de *A*³), sin reutilizar la función probada.

## Verificaciones adicionales

```powershell
python scripts/prueba_chi_cuadrado.py
```

Con 10⁶ muestras: el núcleo **no** rechaza la uniformidad; `b mod 94` sin rechazo **sí** la rechaza.

```powershell
python scripts/medir_rendimiento.py
```

Mide el tiempo real de ejecución de `contar_contrasenas`, `analizar_escenario` y `generar_contrasena`
hasta *n* = 1000.
