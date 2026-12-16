# Generador de contraseñas y calculadora de fuerza bruta

Proyecto integrador de **Matemática Discreta I** — ESPOCH, Facultad de Informática y Electrónica,
Ingeniería de Software, PAO 3 (septiembre 2026 – febrero 2027). Docente: Lcda. Miriam Ávila, Mg.

Aplicación web **educativa** que genera contraseñas con reglas configurables, **cuenta exactamente**
las contraseñas válidas mediante combinatoria y estima su entropía y los tiempos **teóricos** de
búsqueda exhaustiva. No realiza ataques reales.

## Base matemática

| Concepto | Fórmula | Código (`src/nucleo.py`) |
|---|---|---|
| Principio del producto | N = qⁿ | `contar_contrasenas` |
| **Proposición 1** – Inclusión-exclusión | N = Σ_{J⊆K} (−1)^{\|J\|} (q − Σ_{j∈J} c_j)ⁿ | `terminos_inclusion_exclusion`, `contar_contrasenas` |
| Entropía | H = log₂ N | `entropia_bits` |
| **Proposición 2** – Intentos esperados | T_max = N/V, E[T] = (N+1)/(2V) | `tiempos_ataque` |
| **Proposición 3** – Sesgo modular (Unidad 5) | 256 = c·t + r; \|f⁻¹(j)\| = c+1 si j<r, c si j≥r | `division_euclidiana`, `contar_preimagenes`, `indice_uniforme` |
| **Proposición 4** – Biyección A^n ↔ Z_(q^n) | k = Σ d_i·q^i, 0 ≤ k < q^n | `cadena_desde_indice` |

Las demostraciones completas están en [`docs/modelo/demostraciones.md`](docs/modelo/demostraciones.md).

Modelo: clases disjuntas (minúsculas 26, mayúsculas 26, dígitos 10, símbolos 32), longitud fija,
repetición permitida y generación uniforme por rechazo con `secrets`.

**Ejemplo mínimo** (primer caso automatizado): A = {a, b, 0, 1, !}, n = 3, obligatorias {a,b} y {0,1}:
5³ − 3³ − 3³ + 1³ = **72**.

## La aplicación (cinco pestañas)

Panel fijo **escenario**: longitud, cada clase como no / permitida / obligatoria y perfil de atacante.
Los resultados se recalculan solos al cambiar cualquier dato.

1. **Generador:** contraseña, entropía H y cadenas probadas.
2. **Calculadora:** q, qⁿ, N, H y tiempo esperado (N+1)/(2r).
3. **Inclusión-exclusión:** la suma completa y una fila por término.
4. **Sesgo modular (Unidad 5):** 256 = c·t + r, preimágenes, límite de rechazo, histogramas y chi-cuadrado con 100 000 bytes.
5. **Historial:** escenarios guardados en PostgreSQL (nunca contraseñas).

Tiene tema claro y oscuro (lo único que guarda el navegador es esa preferencia).

## Estructura

```text
src/
  nucleo.py        Núcleo matemático (sin FastAPI ni base de datos)
  main.py          API FastAPI: recibe datos y llama al núcleo
  database.py      Historial en PostgreSQL (SQL parametrizado)
  frontend/        index.html, estilos.css, script.js, fuentes/ (sin frameworks)
tests/
  test_nucleo.py   Una o más pruebas por proposición y casos de borde
  test_web_api.py  API e historial
database/tablas.sql  Tabla "historial" (nunca guarda contraseñas)
scripts/         Prueba chi-cuadrado y medición de rendimiento
docs/            Modelo formal, demostraciones, evidencias y /docs/final (PDF final)
docs-site/       Manual de instalación y uso (Docusaurus)
```

## Instalación

Requisitos: Python 3.10 a 3.13, PostgreSQL 14+ (opcional: sin él solo se desactiva el historial).

Guía detallada para Windows paso a paso: [`INSTALACION_WINDOWS.md`](INSTALACION_WINDOWS.md).

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

**Linux / WSL**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Editar `.env` con los datos de su PostgreSQL local (el archivo `.env` no se sube a GitHub):

```sql
CREATE USER md_app WITH PASSWORD 'elija_una_contrasena';
CREATE DATABASE md_contrasenas OWNER md_app;
```

```text
DATABASE_URL=postgresql://md_app:elija_una_contrasena@localhost:5432/md_contrasenas
```

## Ejecución

```bash
python -m uvicorn src.main:app --reload
```

Abrir http://localhost:8000.

| Método | Ruta | Función |
|---|---|---|
| GET | `/` | Aplicación web |
| POST | `/api/calcular` | Analizar un escenario |
| POST | `/api/generar` | Generar una contraseña (no se guarda) |
| GET | `/api/sesgo?t=94` | División euclidiana y chi-cuadrado (Unidad 5) |
| GET / POST | `/api/historial` | Consultar / guardar escenarios |

N se envía como **texto JSON** para que JavaScript no pierda precisión.

## Pruebas (un solo comando)

```bash
python -m pytest tests -v --cov=src --cov-branch --cov-report=term-missing
```

Resultado esperado: **32 passed, 2 skipped** sin PostgreSQL y **34 passed** con PostgreSQL
configurado en `.env`. Cobertura de `src/nucleo.py`: **100 %** (líneas y ramas); de todo `src/`, 100 % con PostgreSQL.
Las pruebas del historial usan PostgreSQL si `DATABASE_URL` responde; si no, se omiten.
Resultados obtenidos: ver `docs/evidencias/`.

Verificaciones adicionales (no forman parte de pytest):

```bash
python scripts/medir_rendimiento.py
python scripts/prueba_chi_cuadrado.py
```

## Manual (Docusaurus)

```bash
cd docs-site
npm install
npm start
```

## Bibliotecas externas declaradas

Ninguna resuelve el problema matemático; el conteo, la entropía, los tiempos y la generación
están implementados en `src/nucleo.py`.

| Biblioteca | Uso |
|---|---|
| FastAPI, Uvicorn | Servidor web y API |
| psycopg2-binary | Conexión a PostgreSQL |
| python-dotenv | Lectura de `.env` |
| pytest, pytest-cov, httpx | Pruebas y cobertura |
| Docusaurus | Manual de usuario |

De la biblioteca estándar de Python: `secrets` (fuente aleatoria criptográfica), `itertools.combinations`
(solo recorre los subconjuntos J ⊆ K; los términos y signos son propios), `decimal`, `math`.

## Integrantes y roles

| Integrante | Rol |
|---|---|
| Carlos Villamar | Líder / Product Owner |
| Walter Orozco | Documentador / DevOps |
| Gabriel Delgado | Matemático / Modelador Formal |
| José Gómez | Desarrollador de Algoritmos |
| Sebastián Averos | Desarrollador Full Stack |
| Anthony Coello | QA Engineer / Verificador |
