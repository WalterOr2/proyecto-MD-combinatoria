# Demostraciones completas

Notación de [`modelo_formal.md`](modelo_formal.md). Cada proposición tiene una prueba automatizada con
su nombre en `tests/`.

---

## Proposición 1 (conteo por inclusión-exclusión)

**Enunciado.** Sean C₁, …, C_m clases disjuntas, A su unión, q = \|A\|, n ≥ 1 y K el conjunto de índices
de clases obligatorias. Entonces

N = \|S_n\| = Σ_{J ⊆ K} (−1)^{\|J\|} (q − Σ_{j∈J} c_j)ⁿ.

**Demostración.**

1. Por la Definición 4, S_n = Aⁿ \ ⋃_{i∈K} E_i, así que N = qⁿ − \|⋃_{i∈K} E_i\|.
2. Principio de inclusión-exclusión para conjuntos finitos:
   \|⋃_{i∈K} E_i\| = Σ_{∅≠J⊆K} (−1)^{\|J\|+1} \|⋂_{j∈J} E_j\|.
3. Cálculo de la intersección. Una cadena está en ⋂_{j∈J} E_j si y solo si ninguna posición usa un
   carácter de ⋃_{j∈J} C_j. Como las clases son disjuntas, \|⋃_{j∈J} C_j\| = Σ_{j∈J} c_j, y en cada
   posición quedan q − Σ_{j∈J} c_j caracteres. Por el principio del producto (n posiciones independientes):
   \|⋂_{j∈J} E_j\| = (q − Σ_{j∈J} c_j)ⁿ.
4. Para J = ∅ la intersección vacía se interpreta como Aⁿ, con \|Aⁿ\| = qⁿ = (q − 0)ⁿ y signo (−1)⁰ = +1.
5. Sustituyendo 3 y 4 en 1 y 2:
   N = qⁿ − Σ_{∅≠J⊆K} (−1)^{\|J\|+1} (q − Σ c_j)ⁿ = Σ_{J⊆K} (−1)^{\|J\|} (q − Σ_{j∈J} c_j)ⁿ. ∎

**Corolario 1.1.** Si K = ∅, solo queda J = ∅ y N = qⁿ (principio del producto).

**Corolario 1.2.** Si \|K\| > n, entonces N = 0. Una cadena de n posiciones contiene a lo sumo n caracteres
distintos y, como las clases son disjuntas, toca a lo sumo n clases (principio del palomar). Por eso
`contar_contrasenas` devuelve 0 directamente; la prueba `test_proposicion_1_suma_completa_da_cero_sin_atajo`
comprueba que la suma completa también da 0.

**Ejemplo mínimo.** A = {a, b, 0, 1, !}, C₁ = {a, b}, C₂ = {0, 1}, C₃ = {!}, K = {1, 2}, n = 3:

| J | \|J\| | Signo | q − Σ c_j | Término |
|---|---|---|---|---|
| ∅ | 0 | + | 5 | 125 |
| {1} | 1 | − | 3 | 27 |
| {2} | 1 | − | 3 | 27 |
| {1, 2} | 2 | + | 1 | 1 |

N = 125 − 27 − 27 + 1 = **72**. Se comprueba recorriendo las 125 cadenas (72 válidas, 53 descartadas).

---

## Proposición 2 (intentos esperados)

**Enunciado.** Si N ≥ 1 candidatos equiprobables se prueban sin repetir y en orden uniforme, la
posición R del acierto cumple E[R] = (N + 1)/2. Por tanto E[T] = (N + 1)/(2r) y T_max = N/r.

**Demostración.**

1. Como el orden es uniforme, P(R = k) = 1/N para k = 1, …, N.
2. E[R] = Σ_{k=1}^{N} k · (1/N) = (1/N) · Σ_{k=1}^{N} k.
3. Por la suma de Gauss (demostrable por inducción), Σ_{k=1}^{N} k = N(N + 1)/2.
4. E[R] = (1/N) · N(N + 1)/2 = (N + 1)/2.
5. Con r intentos por segundo, el intento k termina en k/r segundos. Por linealidad de la esperanza,
   E[T] = E[R]/r = (N + 1)/(2r). El peor caso es R = N, de donde T_max = N/r. ∎

**Ejemplo.** N = 72, r = 1000: T_max = 0,072 s; E[T] = 73/2000 = 0,0365 s.

---

## Proposición 3 (división euclidiana y sesgo modular — Unidad 5)

**Enunciado.** Sean m, t enteros con 1 ≤ t ≤ m y m = c·t + r con 0 ≤ r < t. Para f(b) = b mod t,
b ∈ {0, …, m − 1}:

(a) \|f⁻¹(j)\| = c + 1 si 0 ≤ j < r, y \|f⁻¹(j)\| = c si r ≤ j < t.
(b) f es uniforme (todas las preimágenes iguales) si y solo si r = 0, es decir, t \| m.
(c) Si se rechazan los b ≥ c·t, cada j tiene exactamente c preimágenes aceptadas, y P(aceptar) = c·t/m > 1/2.

**Demostración.**

(a) b ∈ f⁻¹(j) si y solo si b = j + s·t con s ≥ 0 entero y j + s·t ≤ m − 1. La cantidad de valores de s es
⌊(m − 1 − j)/t⌋ + 1. Escribimos m − 1 − j = c·t + (r − 1 − j).

- Si j < r, entonces 0 ≤ r − 1 − j < t, así que ⌊(m − 1 − j)/t⌋ = c y hay c + 1 preimágenes.
- Si j ≥ r, entonces −t ≤ r − 1 − j ≤ −1, así que ⌊(m − 1 − j)/t⌋ = c − 1 y hay c preimágenes.

(b) Si r = 0, el primer caso no ocurre y todas tienen c. Si r ≠ 0, el residuo 0 tiene c + 1 preimágenes
y el residuo t − 1 tiene c (porque t − 1 ≥ r), así que no son iguales.

(c) Los valores aceptados son {0, …, c·t − 1}. Aplicando (a) con m' = c·t = c·t + 0, el residuo es 0 y,
por (b), cada j tiene exactamente c preimágenes. Por lo tanto P(j) = c/(c·t) = 1/t. Además
c·t = m − r > m − t ≥ m − c·t, de donde 2·c·t > m y P(aceptar) = c·t/m > 1/2. ∎

**Ejemplo de referencia.** m = 256, t = 94: 256 = 2·94 + 68. Hay 68 residuos con 3 preimágenes y 26 con 2
(68·3 + 26·2 = 256). Límite = 188, P(aceptar) = 188/256 = 0,734375. Se comprueba recorriendo los 256 bytes.

---

## Proposición 4 (biyección entre Aⁿ y Z_(qⁿ) — demostración por inducción)

**Enunciado.** Sea A = {a₀, …, a_(q−1)} con q ≥ 2. Para todo n ≥ 1, la función
φ_n(a_(d_(n−1)) … a_(d_0)) = Σ_{i=0}^{n−1} d_i · qⁱ es una biyección de Aⁿ en Z_(qⁿ) = {0, …, qⁿ − 1}.

**Demostración (inducción sobre n).**

*Rango.* Como 0 ≤ d_i ≤ q − 1, 0 ≤ φ_n(w) ≤ (q − 1)·Σ_{i=0}^{n−1} qⁱ = qⁿ − 1. Así φ_n toma valores en Z_(qⁿ).

*Caso base (n = 1).* φ₁(a_d) = d. Es claramente biyectiva entre A y {0, …, q − 1}.

*Paso inductivo.* Supongamos que φ_n es biyectiva. Toda cadena de longitud n + 1 se escribe como
w' = u·a_d, con u ∈ Aⁿ (las n primeras letras) y a_d la última. Por la definición,
φ_(n+1)(w') = q·φ_n(u) + d, con 0 ≤ d < q.

- *Inyectiva.* Si φ_(n+1)(u·a_d) = φ_(n+1)(v·a_e), entonces q·φ_n(u) + d = q·φ_n(v) + e. Por la unicidad del
  cociente y el residuo en la división euclidiana entre q, d = e y φ_n(u) = φ_n(v). Por la hipótesis
  de inducción u = v. Luego u·a_d = v·a_e.
- *Sobreyectiva.* Sea k ∈ Z_(q^(n+1)). Por la división euclidiana k = q·s + d con 0 ≤ d < q y
  0 ≤ s ≤ qⁿ − 1. Por la hipótesis de inducción existe u ∈ Aⁿ con φ_n(u) = s, y φ_(n+1)(u·a_d) = k.

Por el principio de inducción, φ_n es biyectiva para todo n ≥ 1. ∎

**Consecuencias usadas en el software.**

1. \|Aⁿ\| = qⁿ (otra prueba del principio del producto).
2. `cadena_desde_indice(k, alfabeto, n)` implementa φ_n⁻¹ con divisiones sucesivas entre q (residuo = cifra,
   cociente = lo que falta). `enumerar_cadenas` recorre k = 0, …, qⁿ − 1 y obtiene cada cadena exactamente
   una vez, lo que da un conteo **independiente** de la inclusión-exclusión.
3. Elegir una contraseña uniforme en Aⁿ equivale a elegir k uniforme en Z_(qⁿ).
