# Modelo formal

Proyecto: Generador de contraseñas y calculadora de fuerza bruta — Matemática Discreta I, ESPOCH.
Responsable del modelo: Gabriel Delgado (Matemático / Modelador Formal).

## 1. Notación oficial del proyecto

Se usa la notación de la investigación formativa. El documento de fundamento matemático usa otras
letras; la tabla evita confusiones durante la defensa.

| Concepto | Proyecto (código e informe) | Fundamento matemático | En `src/nucleo.py` |
|---|---|---|---|
| Alfabeto | A | Σ | `alfabeto` |
| Tamaño del alfabeto | q = \|A\| | N | `len(alfabeto)`, `q` |
| Longitud | n | L | `longitud` |
| Clases de caracteres | C₁, …, C_m (disjuntas) | n₁, …, n_m (tamaños) | `CLASES` y `nombres` |
| Tamaño de la clase i | c_i = \|C_i\| | n_i | `len(CLASES[nombre])` |
| Índices de clases obligatorias | K ⊆ {1, …, m} | — | `obligatorias` |
| Contraseñas válidas | S_n, N = \|S_n\| | \|S_validas\| | `contar_contrasenas` |
| Entropía | H = log₂ N | H | `entropia_bits` |
| Velocidad del atacante | r (intentos/s) | V | `velocidad` |
| Valores de la fuente aleatoria | m = 256 (un byte) | M | `m` |
| Alfabeto en la Unidad 5 | t | N | `t` |
| Cociente y residuo | m = c·t + r | M = q·N + r | `division_euclidiana` |

> Atención: en la Unidad 5 la letra **r** es el residuo de la división euclidiana, no la velocidad.
> En el código la velocidad siempre se llama `velocidad`.

## 2. Definiciones

**Definición 1 (alfabeto y clases).** Sean C₁, …, C_m conjuntos finitos no vacíos y disjuntos dos a dos
(C_i ∩ C_j = ∅ si i ≠ j). El alfabeto es A = C₁ ∪ … ∪ C_m. Por el principio de la suma,
q = \|A\| = c₁ + … + c_m.

**Definición 2 (cadenas).** Para n ≥ 1, Aⁿ es el conjunto de n-tuplas (x₁, …, x_n) con x_i ∈ A.
Se permite repetición y el orden importa. Por el principio del producto, \|Aⁿ\| = qⁿ.

**Definición 3 (contraseñas válidas).** Dado K ⊆ {1, …, m},

S_n = { (x₁, …, x_n) ∈ Aⁿ : para todo i ∈ K existe t ∈ {1, …, n} con x_t ∈ C_i }.

**Definición 4 (eventos de omisión).** Para i ∈ K, E_i = { x ∈ Aⁿ : x_t ∉ C_i para todo t }.
Entonces S_n = Aⁿ \ ⋃_{i∈K} E_i.

**Definición 5 (entropía de generación).** Si cada elemento de S_n se elige con probabilidad 1/N,
H = −Σ_{w∈S_n} P(w) log₂ P(w) = log₂ N. La entropía es una propiedad del **proceso**, no de la cadena.

**Definición 6 (búsqueda exhaustiva).** Un atacante prueba los N candidatos sin repetir, en un orden
uniforme. R es la posición de la contraseña correcta. Con velocidad r > 0:
T_max = N / r y E[T] = E[R] / r.

**Definición 7 (congruencia y Z_k).** a ≡ b (mod k) si k \| (a − b). Es una relación de equivalencia;
Z_k = {0, 1, …, k − 1} es el conjunto de representantes de sus clases. La función b ↦ b mod k
asigna a cada entero su representante.

**Definición 8 (preimágenes).** Para f: {0, …, m − 1} → Z_t, f(b) = b mod t, la preimagen de j es
f⁻¹(j) = { b : f(b) = j }.

**Definición 9 (representación en base q).** Para A = {a₀, …, a_(q−1)} y n ≥ 1, se define
φ: Aⁿ → Z_(qⁿ) por φ(a_(d_(n−1)) … a_(d_0)) = Σ_{i=0}^{n−1} d_i · qⁱ.

## 3. Proposiciones (demostradas en `demostraciones.md`)

| N.º | Enunciado | Técnica | Código | Prueba automatizada |
|---|---|---|---|---|
| P1 | N = Σ_{J⊆K} (−1)^{\|J\|} (q − Σ_{j∈J} c_j)ⁿ | Inclusión-exclusión | `terminos_inclusion_exclusion`, `contar_contrasenas` | `test_conteo_coincide_con_enumeracion_exhaustiva`, `test_ejemplo_minimo_72_con_clases_pequenas` |
| P2 | E[R] = (N + 1)/2 | Suma de Gauss | `tiempos_ataque` | `test_media_de_posiciones_es_n_mas_1_sobre_2` |
| P3 | \|f⁻¹(j)\| = c + 1 si j < r; c si j ≥ r. Con rechazo de b ≥ c·t, todas tienen c | División euclidiana (U5) | `contar_preimagenes`, `indice_uniforme` | `test_division_y_preimagenes_256_entre_94`, `test_indice_uniforme_nunca_usa_bytes_rechazados` |
| P4 | φ es una biyección entre Aⁿ y Z_(qⁿ) | Inducción sobre n (U5) | `cadena_desde_indice` | `test_biyeccion_base_q` |

## 4. Supuestos y límites del modelo

1. Clases disjuntas, longitud fija y repetición permitida.
2. Generación uniforme con una fuente criptográfica (`secrets`). Con `random` el cálculo de entropía no vale.
3. Los tiempos son teóricos: no consideran bloqueos, latencia, diccionarios ni contraseñas humanas.
4. Si N = 0 (más clases obligatorias que posiciones) no hay distribución uniforme y H no está definida.
5. Los perfiles de velocidad (10, 10⁴, 10¹¹ y 10¹³ intentos/s) son orientativos y deben contrastarse con benchmarks.
