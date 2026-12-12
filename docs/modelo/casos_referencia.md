# Casos de referencia verificados

Cada valor se recalculó de forma independiente (a mano o con un script aparte) y se compara con la
salida del programa. Tolerancia en bits: 10⁻⁹ salvo que se indique.

## 1. Casos del anteproyecto (ejemplo mínimo)

| Caso | Cálculo a mano | Programa | Prueba |
|---|---|---|---|
| A = {a,b,0,1,!}, n = 3, K = {C1, C2} | 5³ − 3³ − 3³ + 1³ = 72 | 72 | `test_01_ejemplo_minimo_anteproyecto_72` |
| Entropía de 72 | log₂ 72 = 6,169925 bits | 6,1699 | ídem |
| r = 1000 | T_max = 0,072 s; E[T] = 73/2000 = 0,0365 s | 7,2·10⁻² y 3,65·10⁻² | `test_01_calcular_ejemplo_72` |
| Descartadas | 125 − 72 = 53 | 53 | `test_enumeracion_del_ejemplo_72` |
| 4 caracteres, n = 3, sin obligatorias | 4³ = 64 | 64 | `test_producto_sin_obligatorias` |
| 4 clases de 1 carácter, n = 4, todas obligatorias | 4! = 24 | 24 | `test_cuatro_clases_en_cuatro_posiciones` |
| 4 clases obligatorias, n = 3 | 0 (palomar) | 0 | `test_cuatro_clases_en_tres_posiciones` |

## 2. Casos del fundamento matemático (sección 11)

| # | Caso | Esperado | Recalculado |
|---:|---|---|---|
| 1 | H(n=8, q=26) | 37,60 bits | 37,6035 ✔ |
| 2 | H(n=12, q=94) | 78,66 bits | 78,6551 ✔ |
| 3 | H(n=16, q=62) | 95,27 bits | 95,2671 ✔ |
| 4 | Diceware k=6, W=7776 | 77,55 bits | 77,5489 ✔ |
| 5 | E[T], H=78,66, r=10¹⁰ | 7,5·10⁵ años | 7,54·10⁵ años (2,38·10¹³ s) ✔ |
| 6 | E[T], H=78,66, r=10¹¹ | 7,5·10⁴ años | 7,54·10⁴ años ✔ |
| 7 | n=12, 4 clases obligatorias 26, 26, 10, 32 | 333061772956016262512640 | idéntico ✔ |
| 8 | H del caso 7 | 78,140 bits (pérdida 0,515) | 78,1401 (pérdida 0,5149) ✔ |
| 9 | P(aceptar cadena), caso 7 | 0,6998 | 0,69983 ✔ |
| 10 | Rechazo byte, t = 94 | límite 188; P = 0,7344 | 188; 0,734375 ✔ |
| 11 | Rechazo byte, t = 62 | límite 248; P = 0,9688 | 248; 0,96875 ✔ |
| 12 | Rechazo byte, t = 26 | límite 234; P = 0,9141 | 234; 0,9140625 ✔ |
| 13 | P(éxito) en 1 año, H = 70, r = 10¹¹ | 0,27 % | 0,2673 % ✔ |
| 14 | Preimágenes de b mod 94 | 68 con 3, 26 con 2 | 68 y 26 ✔ |

## 3. Observaciones sobre el fundamento matemático

Se conservan los valores originales; estas notas documentan la revisión realizada.

1. **Tabla de tiempos esperados, H = 50, perfil «offline rápido».** El documento dice «2 h». El valor exacto
   es 2⁴⁹/10¹¹ ≈ 5629 s ≈ **1,56 h**. Es un redondeo; en el informe conviene escribir «≈ 1,6 h».
2. **Notación.** El fundamento usa N para el tamaño del alfabeto y L para la longitud; el proyecto usa q y n
   y reserva N para las contraseñas válidas (ver `modelo_formal.md`).
3. **Pasar de 94 a 189 símbolos** aporta log₂(189/94) = 1,0077 bits por carácter, y añadir un carácter de
   94 símbolos aporta 6,5546 bits. Coincide con el documento.
4. **Min-entropía con sesgo (t = 94, sin rechazo):** −log₂(3/256) = 6,4150 bits frente a log₂ 94 = 6,5546.
   Pérdida de 0,1396 bits por carácter (≈ 1,7 bits en 12 caracteres). Coincide con el documento.
5. **El resto de la tabla de tiempos** (por ejemplo 1742 años en línea con 40 bits, 135,5 veces la edad
   del universo con 70 bits) se recalculó con E[T] = 2^(H−1)/r y coincide.

## 4. Chi-cuadrado (uniformidad)

Con 10⁶ muestras y t = 94 (93 grados de libertad), valor crítico al 1 % ≈ 127,64 (Wilson-Hilferty).
El núcleo con rechazo **no** rechaza la uniformidad; `b mod 94` sin rechazo **sí** la rechaza.
Resultados reales en `docs/evidencias/chi_cuadrado.txt`.
