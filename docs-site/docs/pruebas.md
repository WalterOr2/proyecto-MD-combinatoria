---
sidebar_position: 5
---

# Pruebas y verificación

## Comando único

```powershell
python -m pytest tests -v --cov=src --cov-branch --cov-report=term-missing
```

Resultado esperado: **32 passed, 2 skipped** sin PostgreSQL y **34 passed** con PostgreSQL configurado.
Cobertura de `src/nucleo.py`: **100 %** de líneas y ramas.

| Archivo | Contenido |
|---|---|
| `tests/test_nucleo.py` | Ejemplo de 72, una o más pruebas por proposición y casos de borde (25 pruebas) |
| `tests/test_web_api.py` | API, errores comprensibles e historial con PostgreSQL (9 pruebas) |

Los valores esperados se calculan a mano o de forma independiente (por ejemplo, recorriendo todas
las cadenas de *A*ⁿ con la biyección en base *q*).

## Verificaciones adicionales

```powershell
python scripts/prueba_chi_cuadrado.py
python scripts/medir_rendimiento.py
```

Con 10⁶ muestras el núcleo **no** rechaza la uniformidad; `b mod 94` sin rechazo **sí** la rechaza.
