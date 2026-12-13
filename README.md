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
| **Proposición 1** – Inclusión-exclusión | N = Σ_{J⊆K} (−1)^{\|J\|} (q − Σ_{j∈J} c_j)ⁿ | `suma_inclusion_exclusion` |
| Entropía | H = log₂ N | `entropia_bits` |
| **Proposición 2** – Intentos esperados | T_max = N/V, E[T] = (N+1)/(2V) | `tiempos_ataque` |
| **Proposición 3** – Sesgo modular (Unidad 5) | m = c·t + r; \|f⁻¹(j)\| = c+1 si j<r, c si j≥r | `division_euclidiana`, `contar_preimagenes`, `limite_rechazo`, `indice_uniforme` |
| **Proposición 4** – Biyección A^n ↔ Z_(q^n) (inducción sobre n) | k = Σ d_i·q^i, 0 ≤ k < q^n | `cadena_desde_indice`, `enumerar_cadenas` |
| Inclusión-exclusión paso a paso | un término por cada J ⊆ K | `desglose_inclusion_exclusion` |
| Escala logarítmica | log₁₀ T = log₁₀ N − log₁₀ r | `escala_logaritmica`, `curva_entropia` |
| Simulación del rechazo (Unidad 5) | b < ⌊256/t⌋·t ⇒ se acepta b mod t | `simular_rechazo`, `distribucion_residuos` |

Las demostraciones completas están en [`docs/modelo/demostraciones.md`](docs/modelo/demostraciones.md).

Modelo: clases disjuntas (minúsculas 26, mayúsculas 26, dígitos 10, símbolos 32), longitud fija,
repetición permitida y generación uniforme por rechazo con `secrets`.

**Ejemplo mínimo** (primer caso automatizado): A = {a, b, 0, 1, !}, n = 3, obligatorias {a,b} y {0,1}:
5³ − 3³ − 3³ + 1³ = **72**; H ≈ 6,17 bits; con V = 1000: T_max = 0,072 s, E[T] = 0,0365 s.

> **Unidad 5:** `elegir_caracter` usa `indice_uniforme`, que toma bytes de `secrets` y rechaza
> los valores b ≥ c·t. Pruebas en `tests/test_unidad5.py` y `tests/test_visualizaciones.py`.

## Módulos de la aplicación

| Pestaña | Qué muestra |
|---|---|
| 01 Generador | Contraseña uniforme, botón copiar, medidor de entropía y botón «ejemplo de 72» |
| 02 Calculadora | Tiempo esperado (N+1)/(2r) como cifra principal; q, qⁿ, N, H, tiempo máximo N/r, perfiles de atacante; se actualiza al cambiar cualquier dato |
| 03 Inclusión-exclusión | Fórmula, tabla de cada J ⊆ K con su signo, animación paso a paso y enumeración de cadenas válidas/descartadas |
| 04 Comparador | Tabla A vs B, barras de entropía, espacio de búsqueda y tiempos en escala logarítmica, curva H(n) |
| 05 Sesgo modular (U5) | 256 = c·t + r, preimágenes, simulación en cámara lenta byte por byte e histogramas con chi-cuadrado |
| 06 Historial | Experimentos guardados en PostgreSQL (sin contraseñas); funciona aunque la base esté apagada |

## Estructura

```text
src/
  nucleo.py          Núcleo matemático propio (sin FastAPI ni base de datos)
  main.py            API FastAPI: solo recibe datos y llama al núcleo
  database.py        Historial en PostgreSQL (SQL parametrizado, sin ORM)
  frontend/          index.html, estilos.css, script.js (sin frameworks) y fuentes/ (IBM Plex Mono, licencia OFL)
tests/
  test_nucleo.py     Núcleo: ejemplo de 72 primero, una prueba por proposición
  test_unidad5.py    División euclidiana y sesgo modular
  test_web_api.py    Integración de la API y del historial
  test_visualizaciones.py      Desglose, biyección en base q, curva, simulación U5
  test_api_visualizaciones.py  Endpoints nuevos (clases personalizadas, enumerar, U5)
database/tablas.sql  Tabla única "experimentos" (nunca guarda contraseñas)
scripts/             Medición de rendimiento real y prueba chi-cuadrado
docs/                Modelo formal y demostraciones (/docs/modelo), evidencias,
                     documentos de referencia y /docs/final (PDF final)
docs-site/           Manual de instalación y uso (Docusaurus)
demo.py              Demostración por consola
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

Abrir http://localhost:8000. Demostración por consola: `python demo.py`.

| Método | Ruta | Función |
|---|---|---|
| GET | `/` | Aplicación web |
| POST | `/api/calcular` | Analizar un escenario |
| POST | `/api/generar` | Generar una contraseña (no se guarda) |
| POST | `/api/comparar` | Comparar dos escenarios |
| POST | `/api/curva-entropia` | Puntos (n, H) de dos escenarios |
| POST | `/api/inclusion-exclusion` | Desglose de la suma por cada J ⊆ K |
| POST | `/api/enumerar` | Todas las cadenas de Aⁿ (hasta 1000) con su validez |
| GET | `/api/perfiles` | Velocidades de los perfiles de atacante |
| GET | `/api/referencias-tiempo` | Marcas de la escala logarítmica de tiempos |
| GET | `/api/sesgo-modular?tamano=94` | Datos de la visualización de la Unidad 5 |
| GET | `/api/simular-rechazo?tamano=94&cantidad=30` | Simulación byte por byte |
| GET | `/api/distribucion-residuos?tamano=94&cantidad=100000` | Histogramas con y sin rechazo |
| GET / POST | `/api/historial` | Consultar / guardar experimentos |
| DELETE | `/api/historial/{id}` | Eliminar un experimento |

Los conteos y tiempos grandes se envían como **cadenas JSON** para que JavaScript no pierda precisión.
Todos los escenarios aceptan clases escritas a mano con `"clases_personalizadas": ["ab", "01", "!"]`
(se llaman C1, C2, C3).

## Pruebas (un solo comando)

```bash
python -m pytest tests -v --cov=src.nucleo --cov-branch --cov-report=term-missing
```

Resultado esperado: **118 passed, 2 skipped** sin PostgreSQL y **120 passed** con PostgreSQL
configurado en `.env`. Cobertura de `src/nucleo.py`: **100 %** (líneas y ramas).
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
