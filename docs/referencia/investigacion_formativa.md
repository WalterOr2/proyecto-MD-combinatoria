# Investigación formativa: Generador de contraseñas y calculadora de fuerza bruta
ESPOCH, Facultad de Informática y Electrónica, Ingeniería en Software. Matemática Discreta I, tercer semestre. Docente: Mag. Miriam Avila. Riobamba, Ecuador, octubre de 2026.

|Integrante|Rol|
|---|---|
|Carlos Villamar|Líder/Product Owner|
|Walter Orozco|Documentador/DevOps|
|Gabriel Delgado|Matemático/Modelador Formal|
|José Gómez|Desarrollador de Algoritmos|
|Sebastián Averos|Desarrollador Full Stack|
|Anthony Coello|QA Engineer/Verificador|

## 1. Planteamiento del problema
Las contraseñas protegen aplicaciones. Longitud, alfabeto y restricciones de composición modifican las combinaciones válidas; elevar el tamaño del alfabeto a la longitud no siempre es correcto. Conjuntos y combinatoria permiten modelarlas (Rosen, 2019; Epp, 2020). Un conteo incorrecto altera la entropía y estimaciones de búsqueda exhaustiva. Las contraseñas humanas no suelen ser uniformes y los sistemas limitan intentos; las estimaciones no predicen por sí solas la vulnerabilidad de una cuenta (NIST, 2025).
Se propone una herramienta educativa para generar contraseñas bajo reglas explícitas, contar combinaciones y comparar escenarios, conectando combinatoria con diseño, programación y pruebas.
Pregunta: ¿Cómo contar mediante combinatoria las contraseñas válidas bajo restricciones y calcular su entropía y sus tiempos teóricos de búsqueda exhaustiva?

## 2. Objetivos
### 2.1. General
Desarrollar una aplicación web fundamentada en matemática discreta para generar contraseñas con reglas configurables, contar sus posibilidades válidas y estimar su entropía y los tiempos teóricos de búsqueda exhaustiva.
### 2.2. Específicos
1. Formalizar alfabetos, clases obligatorias y restricciones mediante conjuntos y principios combinatorios.
2. Diseñar e implementar en Python un núcleo propio para generación y conteo exacto.
3. Integrar el núcleo en una aplicación web para configurar y comparar escenarios.
4. Verificar los cálculos mediante pruebas automatizadas, enumeración exhaustiva y casos límite.

## 3. Formalización matemático-discreta preliminar
### 3.1. Alfabeto y clases
A: alfabeto finito no vacío de clases disjuntas C1 (minúsculas), C2 (mayúsculas), C3 (dígitos), C4 (símbolos especiales), seleccionadas por usuario. q=|A|, c_i=|C_i|, n>=1 longitud, K índices de clases obligatorias no vacías. Se permite repetición; todas las posiciones usan A.
### 3.2. Conjunto válido y principio multiplicativo
Contraseña: secuencia ordenada. S_n = {(x1,...,xn) en A^n : para todo i en K existe t en {1,...,n} con x_t en C_i}. (1)
Si K es vacío: |S_n|=q^n. (2)
### 3.3. Inclusión-exclusión
Con clases obligatorias (2) incluye inválidas. Restar omisiones, agregar intersecciones y alternar signos (Grimaldi, 2004):
N = sum_{J subconjunto de K} (-1)^|J| * (q - sum_{j en J} c_j)^n. (3)
J recorre subconjuntos de K, clases disjuntas, repetición y n>=1. N=0 implica configuración imposible.
Ejemplo: A={a,b,0,1,!}, n=3, obligatorias {a,b} y {0,1}; ! opcional. N=5^3-3^3-3^3+1^3=72. (4) Comprobar filtrando las 125 secuencias posibles.
### 3.4. Entropía y tiempos
Si cada elemento de S_n es equiprobable, H=log2(N). Con velocidad hipotética r>0 intentos/s, sin repetir candidatos: T_max=N/r; E[T]=(N+1)/(2r). (5)
N=72, r=1000: H≈6,17 bits, máximo 0,072 s, media 0,0365 s. Estimaciones, no mediciones; omiten controles de intentos, latencia, costos de cómputo y sesgos humanos. N=0: distribución uniforme y entropía no definidas.
### 3.5. Proposiciones y demostraciones
P1: para clases obligatorias disjuntas C_i subconjunto de A y repetición, el conteo es (3). Demostración: E_i conjunto de secuencias que omiten C_i. El conjunto válido excluye la unión de eventos. Inclusión-exclusión asigna signo (-1) elevado al número de eventos intersectados. Cada intersección para J deja q menos la suma de c_j caracteres por posición; elevar a n y sumar sobre J, incluido vacío, da (3).
P2: con N>=1 candidatos equiprobables probados sin repetición, la media de intentos es (N+1)/2. Demostración: la posición R es uniforme en {1,...,N}; E[R]=(1/N)*sum_{k=1}^N k=(N+1)/2. (6) Dividir por r da (5), la posición N determina el máximo.
El modelo solo cubre repetición permitida.

## 4. Metodología
Scrum ligero, revisión semanal. Planner organiza tareas, responsables, fechas y criterios (Microsoft, s.f.); GitHub registra cambios, revisiones y pruebas. Hitos concluidos solo con evidencia.

|Etapa|Actividad|Evidencia prevista|
|---|---|---|
|1. Modelo formal|Fijar A,n,K, supuestos, casos inviables|Definiciones, fórmulas y ejemplos revisados|
|2. Núcleo|Conteo, entropía, tiempos y generación uniforme en Python|Funciones independientes y pruebas unitarias|
|3. Web|Formularios, API, persistencia y comparación|Prototipo funcional e integración|
|4. Verificación|Contraste con enumeración exhaustiva independiente|Reporte de pruebas y casos límite|
|5. Documentación|Manual, cambios y revisión final|Docusaurus, README, informe revisado|
### 4.1. Estrategia de verificación
Enumerar A^n y filtrar independientemente para alfabetos pequeños, sin reutilizar la función evaluada. Para grandes tamaños, comprobar invariantes y enteros exactos.
- K vacío: N=q^n.
- Clases obligatorias: verificar 72 casos por enumeración.
- Más clases que posiciones: N=0.
- API y base de datos conservan exactitud en grandes conteos.
- H y tiempos corresponden al mismo N y r>0.
- Generar con secrets y rechazar cadenas inválidas preserva uniformidad en S_n, pero puede ser lento con restricciones estrictas.
Las pruebas aún no se acreditan como ejecutadas en este anteproyecto.

## 5. Herramientas y arquitectura
Frontend HTML/CSS/JS para configurar y visualizar; FastAPI valida n,A,K,r y llama al núcleo Python independiente; PostgreSQL guarda configuraciones, parámetros y resultados, nunca contraseñas; Docusaurus ayuda y GitHub versiona.

Figura 1 (página 6 del PDF), trasladada a texto:
```text
Frontend HTML/CSS/JS <-> API Python/FastAPI
Frontend -> Manual Docusaurus (enlace de ayuda)
API -> Núcleo matemático Python (operaciones)
API -> PostgreSQL (persistencia)
```
### 5.1. Precisión
Conteos con int exactos. Enteros >2^53-1 enviados como cadenas JSON, no convertir a Number en JS. PostgreSQL NUMERIC sin escala fija en rango admitido (MDN; PostgreSQL). Entropía y tiempos aproximados con supuestos. Generación con secrets. API calcula, genera y compara escenarios; FastAPI valida; Docusaurus explica interpretación. Planner registra tareas; GitHub versiona frontend/, backend/, database/, docs-site/, research/. Manual no sustituye interfaz.

## 6. Plan de trabajo
Fechas internas propuestas, pendientes de aprobación; no representan actividades concluidas ni compromisos acordados. Paralelizar si se resuelven dependencias.

|Hito|Responsable|Fecha|Evidencia prevista|
|---|---|---|---|
|Planificación y criterios|Carlos Villamar|27/11/2026|Planner con tareas y prioridades|
|Definiciones, fórmula, demostraciones|Gabriel Delgado|30/11/2026|Modelo y ejemplos revisados|
|Núcleo y generador|José Gómez|04/12/2026|Funciones Python y pruebas iniciales|
|Frontend e API|Sebastián Averos|08/12/2026|Aplicación y endpoints integrados|
|Casos límite y verificación|Anthony Coello|11/12/2026|Matriz y reporte de contrastes|
|Manual y presentación|Walter Orozco|15/12/2026|Docusaurus, README y versión revisada|
### 6.1. Seguimiento
Líder revisa semanalmente dependencias, avances y criterios. Evidencias enlazadas en Planner; cambios mediante pull requests. Verificar modelo antes de concluir módulo matemático e integración web. URL GitHub pendiente. Plan y evidencias propuestos; documentar ejecución real.

## Referencias bibliográficas
- Docusaurus. (s. f.). Introduction. https://docusaurus.io/docs
- Epp, S. S. (2020). Discrete mathematics with applications (5.ª ed.). Cengage.
- FastAPI. (s. f.). Features. https://fastapi.tiangolo.com/features/
- Grimaldi, R. P. (2004). Discrete and combinatorial mathematics: An applied introduction (5.ª ed.). Pearson Addison Wesley.
- MDN Web Docs. (s. f.). Number.MAX_SAFE_INTEGER. https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number/MAX_SAFE_INTEGER
- Microsoft. (s. f.). Manage your Team’s plans with Planner in Teams. https://support.microsoft.com/en-us/planner/teams/manage-your-team-s-plans-with-planner-in-teams
- National Institute of Standards and Technology. (2025). Digital identity guidelines: Authentication and authenticator management (NIST SP 800-63B-4). https://pages.nist.gov/800-63-4/sp800-63b.html
- PostgreSQL Global Development Group. (s. f.). Numeric types. https://www.postgresql.org/docs/current/datatype-numeric.html
- Python Software Foundation. (s. f.). secrets — Generate secure random numbers for managing secrets. https://docs.python.org/3/library/secrets.html
- Rosen, K. H. (2019). Discrete mathematics and its applications (8.ª ed.). McGraw-Hill Education.
