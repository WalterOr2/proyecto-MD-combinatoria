# Registro de cambios

Proyecto: Generador de contraseñas y calculadora de fuerza bruta — Matemática Discreta I, ESPOCH.
Versión: Fase II completa (12/12/2026). Base de comparación: estado anterior del proyecto
(núcleo de la Fase 4, API, interfaz de 5 pestañas y Unidad 5).

## Validaciones de entrada (15/12/2026)

- `indice_uniforme(t)` exige un entero 1 ≤ t ≤ 256 (antes, con t ≥ 257, el bucle no terminaba).
- Nueva `leer_velocidad`: la velocidad que no es un número, NaN, infinito o ≤ 0 da `ValueError`
  (400 en la API) en vez de un error 500; `analizar` la valida también cuando N = 0.
- Pruebas de regresión: 34 en total (32 aprobadas y 2 omitidas sin PostgreSQL).

## Simplificación final (14/12/2026)

Se redujo el código de unas 6300 a unas 1350 líneas para que cada integrante pueda explicarlo.
Se conserva toda la matemática del modelo (Proposiciones 1 a 4) y la Unidad 5.

| Parte | Antes (líneas) | Después (líneas) | Cambio |
|---|---:|---:|---|
| `src/nucleo.py` | 935 | 310 | Solo conteo, generación, Unidad 5, biyección, entropía y tiempos |
| `src/main.py` | 247 | 72 | 6 rutas en lugar de 15 |
| `src/database.py` + `tablas.sql` | 193 | 76 | Tabla `historial`: guardar y listar |
| `src/frontend/` | 3646 | 587 | 5 pestañas con el mismo estilo de terminal y tema claro/oscuro, sin animaciones |
| `tests/` | 1047 | 243 | 34 pruebas; 100 % de cobertura del núcleo |
| `scripts/`, `demo.py` | 185 | 59 | Se quitó `demo.py` |

Se quitaron: comparador de escenarios, curva de entropía, enumeración visual de cadenas, simulación
byte por byte, clases personalizadas, eliminación de experimentos y `contar_frases`.
La tabla de PostgreSQL ahora se llama `historial` (la anterior, `experimentos`, ya no se usa).

## Historial anterior: Fase II completa

### Resumen

| Área | Archivos | Tipo |
|---|---|---|
| Modelo formal y demostraciones | `docs/modelo/*.md` | nuevos |
| Núcleo matemático | `src/nucleo.py`, `demo.py` | ampliados (sin quitar funciones) |
| API | `src/main.py` | ampliada (endpoints anteriores sin cambios de contrato) |
| Interfaz | `src/frontend/index.html`, `estilos.css`, `script.js`, `fuentes/` | rediseñados (estilo «terminal honesta», tema claro y oscuro) |
| Base de datos | `database/tablas.sql`, `src/database.py` | 2 columnas nuevas |
| Documentación | `README.md`, `INSTALACION_WINDOWS.md`, `docs-site/`, `docs/referencia/` | actualizados y nuevos |
| Pruebas | `tests/test_visualizaciones.py`, `tests/test_api_visualizaciones.py` | nuevas (47 pruebas) |
| Evidencias | `docs/evidencias/*`, `RESULTADOS_PRUEBAS.md` | actualizadas con ejecuciones reales |

## 1. Núcleo (`src/nucleo.py`)

Todas las funciones anteriores se conservan con la misma firma y comportamiento; las 73 pruebas
originales pasan sin modificaciones.

| Función nueva o cambiada | Qué hace | Relación con el modelo |
|---|---|---|
| `construir_clases_personalizadas(textos)` | `["ab","01","!"]` → `{"C1":"ab","C2":"01","C3":"!"}`; filas vacías conservan su número | Definición 1 (clases escritas por el usuario) |
| `generar_con_intentos(...)` | Igual que `generar_contrasena` y devuelve cuántas cadenas completas se probaron | Método de rechazo; `generar_contrasena` ahora la llama |
| `describir_clases(clases, obligatorias)` | Lista nombre, tamaño, caracteres y si es obligatoria | Presentación |
| `analizar_escenario(...)` | Campos nuevos: `detalle_clases`, `total_descartadas`, `fraccion_validas`, `log10_total_sin_restricciones`, `log10_total`, `log10_tiempo_esperado_segundos`, `log10_tiempo_maximo_segundos` | Escala logarítmica y proporción N/qⁿ |
| `desglose_inclusion_exclusion(...)` | Un registro por cada J ⊆ K: signo, caracteres prohibidos/disponibles, término y suma acumulada; expresión "5^3 - 3^3 - 3^3 + 1^3" | Proposición 1 paso a paso |
| `cadena_desde_indice(k, alfabeto, n)` | Escribe k en base q con divisiones sucesivas (residuo = cifra) | Proposición 4 (φ⁻¹) |
| `clases_faltantes(cadena, clases, obligatorias)` | Qué clases obligatorias no aparecen | Eventos E_i |
| `enumerar_cadenas(...)` | Recorre k = 0…qⁿ−1 (máximo 1000) y marca válidas/descartadas | Conteo independiente de P1 |
| `logaritmo_decimal(N)` | log₁₀ de enteros de cualquier tamaño | Escala log sin desbordar float |
| `escala_logaritmica(N, r)` | log₁₀ N, log₁₀(N/r), log₁₀((N+1)/(2r)) | Proposición 2 en escala log |
| `referencias_tiempo()` | log₁₀ de 1 s, 1 h, 1 día, 1 año, 1000 años y edad del universo | Marcas de la gráfica |
| `curva_entropia(clases, obligatorias, desde, hasta)` | Puntos (n, H) hasta 128 longitudes; H = None si N = 0 | Curva de entropía |
| `obtener_bytes`, `validar_tamano_byte` | Bytes de `secrets` o lista fija para pruebas; validan rangos | Unidad 5 |
| `simular_rechazo(t, cantidad, bytes_fuente)` | Paso a paso: byte, aceptado (b < límite), cociente, residuo y carácter | Proposición 3 en cámara lenta |
| `estadistico_chi_cuadrado(conteos)` | X² con esperado uniforme | Verificación de uniformidad |
| `valor_critico_chi_cuadrado(gl)` | Percentil 99 por Wilson-Hilferty | Ídem |
| `distribucion_residuos(t, cantidad, bytes_fuente)` | Conteo de residuos sin y con rechazo, X² y valor crítico | Histogramas de la Unidad 5 |

Mensaje de configuración imposible más claro: «Configuración imposible: no hay contraseñas válidas
(hay más clases obligatorias que posiciones).»

## 2. API (`src/main.py`)

- `Escenario` y `PedidoGenerar` aceptan `clases_personalizadas: list[str]`; la función `obtener_clases`
  elige entre clases personalizadas y predefinidas. `clases` pasa a ser opcional.
- `POST /api/generar` devuelve además `cadenas_probadas`, `entropia_bits`, `clasificacion_educativa`,
  `total_contrasenas`, `tamano_alfabeto` y `fraccion_validas`. Sigue con `Cache-Control: no-store`.
- Endpoints nuevos: `POST /api/curva-entropia`, `POST /api/inclusion-exclusion`, `POST /api/enumerar`,
  `GET /api/perfiles`, `GET /api/referencias-tiempo`, `GET /api/simular-rechazo` (máximo 500 bytes),
  `GET /api/distribucion-residuos` (máximo 200 000 bytes).
- La API sigue sin contener fórmulas: solo llama al núcleo.

## 3. Interfaz (`src/frontend/`)

Estilo «terminal honesta»: todo en IBM Plex Mono, líneas en lugar de cajas, un solo color de acento
(ámbar) y textos en minúsculas, salvo las variables matemáticas (`n` ≠ `N`).

- **Tokens y temas:** todos los colores salen de variables CSS. Hay tema oscuro (por defecto) y claro;
  el botón `[ tema ]` guarda la elección en `localStorage` (solo el tema, nunca contraseñas) y, si no
  se eligió ninguno, se sigue el del sistema operativo. Sin degradados, sombras ni esquinas redondeadas.
- **Fuente local:** `src/frontend/fuentes/` contiene IBM Plex Mono (woff2, licencia OFL en `OFL.txt`),
  así la página funciona sin internet.
- **Pestañas** `[1] generador` … `[6] historial` con `role="tablist"`, navegación con flechas ← →,
  Inicio y Fin, y barra fija al hacer desplazamiento.
- **Formulario reutilizable:** cada clase tiene tres estados (`no`, `permitida`, `obligatoria`), lo que
  impide combinaciones imposibles. Clases personalizadas C1…C4 con `permitida`/`obligatoria`.
  Botón `[ ejemplo de 72 ]` en Generador, Calculadora e Inclusión-exclusión.
- **Velocidad coherente con el perfil:** con un perfil, el campo *r* muestra su valor real en solo
  lectura (por ejemplo 100 000 000 000); solo «personalizada…» permite editarlo.
- **Números legibles:** coma decimal, espacio fino de miles y `× 10ᵏ` con superíndice (nunca `E+12`
  ni `10^23`). El valor exacto de *N* se despliega aparte y se puede copiar.
- **Calculadora:** el tiempo esperado es la cifra principal; debajo, la entropía con una barra de
  bloques `█░` en escala lineal real (las marcas 40/60/80/100 están en su posición), los datos en
  pares «clave ..... valor» y la barra válidas/descartadas. Se actualiza sola al cambiar un dato.
  «Guardar en historial» se deshabilita con su motivo si PostgreSQL no responde.
- **Estados claros:** la configuración imposible se muestra junto al campo longitud (`aria-invalid`),
  copiar confirma «copiada ✓» y lo anuncia a lectores de pantalla, y el historial sin base de datos
  muestra un aviso con `[ reintentar ]`.
- **Inclusión-exclusión:** fórmula y expresión concreta con superíndices, tabla con columnas numéricas
  alineadas y signo como texto (+1/−1), reproducción paso a paso y cadenas marcadas con ✓/✕ y borde
  discontinuo (sin tachado); el motivo «falta C2» se ve también con el teclado. Filtros con `aria-pressed`.
- **Comparador:** tabla con columna «b frente a a» (por ejemplo ≈ 1,6 × 10¹² × más), nombres de
  clases con tildes, barras de entropía y de espacio de búsqueda por escenario, escala logarítmica de
  tiempo con etiquetas legibles («a ≈ 1,04 segundos») y curva *H(n)* en SVG con umbrales a la izquierda.
- **Unidad 5:** identidad 256 = 2 × 94 + 68 destacada, rejilla de 256 bytes con etiquetas de fila y
  rechazados con rayado (no solo color), simulación como cadena de pasos
  `byte 85 → ¿85 < 188? sí → 85 mod 94 = 85 → '\'` con registro y velocidad en bytes/s, e
  histogramas con línea del valor esperado y resultado de χ² con ✓/✕.
- **Accesibilidad:** foco siempre visible, objetivos táctiles de 44 px, contraste mínimo 4,5:1 en
  ambos temas, `prefers-reduced-motion`, rejilla de 16 columnas bajo 640 px y nada desborda a 375 px.
- El JavaScript sigue sin fórmulas del modelo: formatea textos y números recibidos, escala barras y
  gráficas, y para la presentación solo hace operaciones de dibujo (por ejemplo, la columna «b frente
  a a» a partir de los log₁₀ que envía el backend y la línea de valor esperado muestras/*t* del
  histograma).

## 4. Base de datos

- `database/tablas.sql`: columnas `perfil_ataque TEXT` y `descripcion_clases TEXT`, más
  `ALTER TABLE ... ADD COLUMN IF NOT EXISTS` para bases creadas con la versión anterior.
- `src/database.py`: `describir_clases(resultado)` genera textos como `C1{ab}*, C2{01}*, C3{!}`
  (el asterisco marca obligatorias); `guardar_experimento` y `listar_experimentos` incluyen las columnas
  nuevas. Sigue sin ORM, con SQL parametrizado `%s`, y **nunca** guarda contraseñas.
- `conectar()`: en Windows con PostgreSQL en español, un error de conexión (por ejemplo, contraseña
  incorrecta) puede llegar con letras como «ó» en otra codificación y psycopg2 lanza
  `UnicodeDecodeError`. Ahora se convierte en `OperationalError`, así la API responde 503 con el aviso
  del historial en lugar de un 400 confuso. Lo cubren 2 pruebas nuevas en `tests/test_api_visualizaciones.py`.

## 5. Documentación

- `README.md`: Proposición 4, tabla de pestañas, endpoints nuevos, resultados esperados (118/2 y 120).
- `INSTALACION_WINDOWS.md` (nuevo): instalación paso a paso en PowerShell, PostgreSQL y problemas frecuentes.
- `docs-site/`: página «Uso» reescrita para las 6 pestañas, nueva página «Pruebas», Proposición 4 en
  «Fundamento matemático». Compila con `npm run build`.
- `docs/modelo/` (nuevo): `modelo_formal.md` (notación y definiciones), `demostraciones.md`
  (P1 a P4 completas, P4 por inducción) y `casos_referencia.md` (valores verificados y observaciones).
- `docs/referencia/integracion_api.md`: tabla de funciones nuevas por endpoint.

## 6. Observaciones matemáticas detectadas

- En la tabla de tiempos del fundamento, H = 50 con perfil «offline rápido» aparece como «2 h»; el valor
  exacto es ≈ 1,56 h. Se documenta en `docs/modelo/casos_referencia.md` sin cambiar el original.
- El fundamento usa N para el tamaño del alfabeto y el proyecto para las contraseñas válidas; la tabla de
  notación de `docs/modelo/modelo_formal.md` resuelve la equivalencia.
