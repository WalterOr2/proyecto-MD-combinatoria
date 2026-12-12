---
sidebar_position: 4
---

# Fundamento matemático

Notación: *A* alfabeto (unión de clases disjuntas *C*ᵢ), *q* = |*A*|, *c*ᵢ = |*C*ᵢ|,
*n* longitud, *K* clases obligatorias, *N* contraseñas válidas, *V* velocidad hipotética.

| Concepto | Fórmula | Función en `src/nucleo.py` |
|---|---|---|
| Principio del producto | *N* = *q*ⁿ | `contar_contrasenas` |
| Inclusión-exclusión (Proposición 1) | `N = Σ_{J⊆K} (−1)^\|J\| (q − Σ_{j∈J} c_j)^n` | `suma_inclusion_exclusion` |
| Entropía | *H* = log₂ *N* | `entropia_bits` |
| Tiempo máximo | *N* / *V* | `tiempos_ataque` |
| Tiempo esperado (Proposición 2) | (*N* + 1) / (2*V*) | `tiempos_ataque` |
| División euclidiana (Unidad 5) | *m* = *c*·*t* + *r*, 0 ≤ *r* < *t* | `division_euclidiana` |
| Sesgo modular (Proposición 3) | `\|f⁻¹(j)\| = c+1 si j < r; c si j ≥ r` | `contar_preimagenes` |
| Rechazo | aceptar *b* < *c*·*t* | `limite_rechazo`, `indice_uniforme` |
| Biyección en base *q* (Proposición 4, inducción) | *k* = Σ *d*ᵢ·*q*ⁱ, 0 ≤ *k* < *q*ⁿ | `cadena_desde_indice`, `enumerar_cadenas` |
| Escala logarítmica | log₁₀ *T* = log₁₀ *N* − log₁₀ *V* | `escala_logaritmica` |

Las demostraciones completas de las cuatro proposiciones están en el repositorio, en
`docs/modelo/demostraciones.md`.

## Ejemplo mínimo

*A* = \{a, b, 0, 1, !\}, *n* = 3, obligatorias \{a, b\} y \{0, 1\}:

*N* = 5³ − 3³ − 3³ + 1³ = 125 − 27 − 27 + 1 = **72**, *H* = log₂ 72 ≈ 6,17 bits.
Con *V* = 1000 intentos/s: máximo 0,072 s y esperado 0,0365 s.

## Clasificación educativa

| Entropía | Etiqueta |
|---|---|
| < 40 bits | Muy débil |
| 40 – 59 | Débil |
| 60 – 79 | Aceptable |
| 80 – 99 | Fuerte |
| ≥ 100 | Muy fuerte |

Son convenciones educativas, no garantías de seguridad.

## Límites del modelo

- Supone generación uniforme por máquina y repetición permitida.
- No modela diccionarios, contraseñas humanas, bloqueos de cuenta ni latencia.
- Los tiempos son estimaciones teóricas, no mediciones de ataques.
