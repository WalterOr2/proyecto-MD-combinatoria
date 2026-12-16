---
sidebar_position: 3
---

# Uso de la aplicación

La aplicación tiene un panel fijo de escenario y cinco pestañas. El botón **[ tema ]** cambia
entre tema oscuro y claro.

## Escenario (panel izquierdo)

- **Longitud *n*:** entero entre 1 y 1000.
- **Clases:** minúsculas (26), mayúsculas (26), dígitos (10) y símbolos (32). Cada una puede ser
  **no** (no se usa), **permitida** (forma parte del alfabeto *A*) u **obligatoria** (debe aparecer
  al menos una vez).
- **Atacante:** velocidad orientativa de 10, 10⁴, 10¹¹ o 10¹³ intentos por segundo.

Los resultados se recalculan solos al cambiar cualquier dato. Si un dato es inválido, aparece el
mensaje en rojo y los resultados anteriores quedan atenuados.

## 1. Generador

Muestra la contraseña generada, la barra de entropía *H* = log₂ *N* con su clasificación, *q*, *N*,
la proporción de cadenas válidas *N/q*ⁿ y cuántas cadenas se probaron. Botones **generar** y **copiar**.

## 2. Calculadora

Muestra el tiempo esperado *(N+1)/(2r)*, *q*, *q*ⁿ, *N*, la cantidad de dígitos de *N*, la velocidad
y el peor caso *N/r*. El botón **guardar en historial** guarda el escenario.

Si hay más clases obligatorias que posiciones (por ejemplo 4 clases y *n* = 3), *N* = 0 y se
muestra «no hay contraseñas».

## 3. Inclusión-exclusión

Muestra la suma completa (por ejemplo 5³ − 3³ − 3³ + 1³) y una tabla con cada subconjunto de
clases obligatorias, su signo y su término.

## 4. Sesgo modular (Unidad 5)

Para un tamaño de alfabeto *t* (botones rápidos 94, 62, 26 y 64) muestra la división euclidiana
256 = *c*·*t* + *r*, las preimágenes de cada residuo, el límite de rechazo *c*·*t*, los histogramas de
100 000 bytes con y sin rechazo y la decisión del chi-cuadrado al 1 %.

## 5. Historial

Lista los últimos escenarios guardados en PostgreSQL (nunca contraseñas). Si la base no está
disponible se muestra un aviso y el resto de la aplicación sigue funcionando.
