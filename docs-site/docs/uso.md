---
sidebar_position: 3
---

# Uso de la aplicación

La aplicación tiene seis pestañas, de `[1] generador` a `[6] historial`. Se puede cambiar de
pestaña con el ratón o con las flechas ← → del teclado. El botón **[ tema ]** de la cabecera
alterna entre tema oscuro y claro; si no se elige ninguno, se sigue el del sistema operativo.

Todas las pestañas que tienen formulario permiten dos modos:

- **Clases predefinidas:** minúsculas (26), mayúsculas (26), dígitos (10) y símbolos (32).
  Cada clase tiene tres estados: **no** (no se usa), **permitida** (forma parte del alfabeto *A*)
  y **obligatoria** (debe aparecer al menos un carácter de ella).
- **Clases personalizadas:** hasta cuatro clases C1…C4 escritas a mano, por ejemplo `ab`, `01` y `!`,
  cada una permitida u obligatoria. Las clases no pueden compartir caracteres.

Los números grandes se muestran como 3,33 × 10²³; el valor exacto se puede desplegar y copiar.

El botón **[ ejemplo de 72 ]** llena el caso del anteproyecto: *A* = \{a, b, 0, 1, !\}, *n* = 3,
obligatorias \{a, b\} y \{0, 1\}.

## 01 Generador

1. Elegir la longitud *n* y las clases.
2. Pulsar **[ generar ]**. Se muestra la contraseña, un medidor de entropía con su
   clasificación educativa, el número de contraseñas válidas *N* y cuántas cadenas completas se
   probaron hasta encontrar una válida (método de rechazo).
3. **[ copiar ]** la lleva al portapapeles (el botón confirma «copiada ✓»); **[ otra ]** repite
   con la misma configuración.

Si hay más clases obligatorias que posiciones (por ejemplo 4 clases y *n* = 3) aparece, junto al
campo longitud, «configuración imposible»: *N* = 0 y no existe ninguna contraseña válida.

## 02 Calculadora

La cifra principal es el **tiempo esperado** *(N+1)/(2r)*. Debajo se muestran *q*, *q*ⁿ, *N* exacto (inclusión-exclusión), la proporción de cadenas válidas frente a
descartadas, *H* = log₂ *N*, la velocidad *r* y los tiempos teóricos máximo *N/r* y esperado
*(N+1)/(2r)* en unidades legibles (segundos, horas, días, años o veces la edad del universo).

- **Perfiles de atacante:** online limitado (10/s), offline lento (10⁴/s), offline rápido (10¹¹/s),
  clúster (10¹³/s) o **personalizada…** (*r* > 0, admite notación como `1e10`). Con un perfil, el
  campo *r* muestra su valor en solo lectura; solo se puede escribir con «personalizada…».
- El resultado se actualiza solo al cambiar cualquier dato.
- **[ guardar en historial ]** almacena parámetros y resultados (nunca la contraseña). Si
  PostgreSQL no responde, el botón queda deshabilitado y se indica el motivo.

Los perfiles son **ejemplos educativos**, no mediciones de hardware actual.

## 03 Inclusión-exclusión

Muestra la fórmula de la Proposición 1, la expresión concreta (por ejemplo
5³ − 3³ − 3³ + 1³ = 72) y una tabla con una fila por cada subconjunto *J* ⊆ *K*: su signo
(−1)^|J|, los caracteres que quedan *q* − Σ *c*ⱼ, el término y la suma acumulada.
**[ paso a paso ]** muestra las filas una a una, como en una resolución a mano.

Si *q*ⁿ ≤ 1000 se enumeran todas las cadenas de *A*ⁿ: las válidas con ✓ y las descartadas con ✕ y
borde discontinuo (al pasar el ratón o el foco del teclado se ve qué clase obligatoria les falta). Los filtros permiten
ver solo las válidas o solo las descartadas.

## 04 Comparador

Configurar los escenarios A y B y pulsar **[ comparar ]**. Se muestran:

- una tabla lado a lado con todos los resultados y una columna «b frente a a»
  (por ejemplo ≈ 1,6 × 10¹² × más tiempo);
- barras de entropía y del espacio de búsqueda en escala logarítmica (log₁₀ *N*);
- una escala logarítmica de tiempos con marcas de referencia (1 segundo, 1 hora, 1 año, edad del universo);
- la **curva de entropía** *H(n)* para *n* = 1 hasta el valor elegido, con los umbrales de clasificación.

## 05 Sesgo modular (Unidad 5)

- **Análisis:** la división euclidiana 256 = *c*·*t* + *r*, los residuos con *c* + 1 y con *c*
  preimágenes, el límite de rechazo ⌊256/*t*⌋·*t* y la probabilidad de aceptación. Botones rápidos
  para *t* = 94, 62, 26 y 64 (64 divide a 256: no hay sesgo).
- **Simulación en cámara lenta:** cada byte aleatorio se muestra en decimal y binario, se marca en la
  tira de 256 valores, se decide si se acepta (*b* < límite) y, si se acepta, se calcula
  *b* mod *t* y el carácter. Se puede pausar, avanzar paso a paso y cambiar la velocidad.
  Los bytes rechazados se dibujan con rayado, no solo con color.
- **Distribución de residuos:** con miles de bytes se dibujan los histogramas antes (todos los bytes)
  y después del rechazo, con una línea del valor esperado, el estadístico chi-cuadrado y su valor
  crítico al 1 %.

## 06 Historial

Lista los experimentos guardados en PostgreSQL (clases, *N* exacto, *H*, velocidad, perfil y tiempos)
y permite eliminarlos. Si la base no está disponible se muestra un aviso y el resto de la aplicación
sigue funcionando.
