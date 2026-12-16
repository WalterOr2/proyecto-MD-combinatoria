# Parte del Desarrollador de Algoritmos

> Documento de la Fase 4. En la simplificación final cambiaron algunos nombres de funciones y se quitó `demo.py`; la versión vigente está en `README.md` y `REGISTRO_CAMBIOS.md`.

**Proyecto:** Generador de contraseñas y calculadora de fuerza bruta  
**Asignatura:** Matemática Discreta I, ESPOCH  
**Responsable:** José Gómez  
**Nivel:** tercer semestre de Ingeniería de Software

## 1. Qué se desarrolló

Para esta parte se programó el núcleo matemático usando Python. La idea es pasar las fórmulas hechas por el compañero encargado de Matemática Discreta a funciones que después se puedan usar desde la aplicación web.

La lógica está separada del frontend, de FastAPI y de PostgreSQL. Esto facilita probar las fórmulas antes de construir toda la aplicación. El código se encuentra en `nucleo.py`, y la demostración está en `demo.py`.


## 2. Relación entre el modelo matemático y las funciones

| Parte de matemática discreta | Función de Python | Resultado |
|---|---|---|
| Alfabeto y clases de caracteres | `validar_parametros()` | Comprueba los conjuntos y sus restricciones. |
| Principio multiplicativo, `q^n` | `contar_contrasenas()` | Conteo cuando no hay clases obligatorias. |
| Principio de inclusión-exclusión | `contar_contrasenas()` | Conteo exacto al exigir ciertas clases. |
| Entropía `H=log2(N)` | `entropia_bits()` | Bits de entropía con selección uniforme. |
| Tiempo esperado `(N+1)/(2V)` | `tiempos_ataque()` | Tiempo teórico de una búsqueda. |
| Probabilidad de éxito teórica | `probabilidad_exito()` | Probabilidad en un tiempo determinado. |
| Generación aleatoria uniforme | `generar_contrasena()` | Devuelve una contraseña válida. |

La investigación formativa usa **A** para el alfabeto, **n** para la longitud y **S_n** para el conjunto válido. El documento adicional del matemático usa **N** y **L** para el tamaño del alfabeto y la longitud. En el código se escriben `len(alfabeto)` y `longitud`, para que no haya confusión entre N como tamaño del alfabeto y N como cantidad de contraseñas válidas.

## 3. Algoritmo 1: contar sin clases obligatorias

Si hay `q` caracteres posibles y la contraseña tendrá `n` posiciones, y se permiten repeticiones, entonces cada posición puede tomar cualquiera de los `q` símbolos.

**Fórmula:** `q ** n`.

**Pasos del algoritmo:**

1. Recibir la longitud y las clases seleccionadas.
2. Validar que las clases no compartan caracteres.
3. Unir las clases para construir el alfabeto.
4. Calcular el tamaño `q`.
5. Si no existen clases obligatorias, devolver `q ** n`.

**Ejemplo:** dos letras y dos números, longitud 3: `4 ** 3 = 64` contraseñas.

## 4. Algoritmo 2: inclusión-exclusión

Cuando se exige que la contraseña tenga al menos un carácter de ciertas clases, no todas las cadenas de `A^n` son válidas. Para descontar las inválidas se usa inclusión-exclusión.

**Pseudocódigo:**

```text
TOTAL = 0
para CANTIDAD desde 0 hasta numero_de_clases_obligatorias:
    para cada SUBCONJUNTO de clases obligatorias de ese tamaño:
        DISPONIBLES = cantidad total de caracteres
        para cada CLASE del SUBCONJUNTO:
            DISPONIBLES = DISPONIBLES - tamaño de CLASE
        TERMINO = DISPONIBLES elevado a LONGITUD
        si CANTIDAD es par:
            TOTAL = TOTAL + TERMINO
        si CANTIDAD es impar:
            TOTAL = TOTAL - TERMINO
devolver TOTAL
```

`itertools.combinations` únicamente ayuda a recorrer los subconjuntos. El cálculo de cada término y el cambio de signo de inclusión-exclusión están implementados por nosotros.

**Ejemplo del informe:**

- Alfabeto `{a, b, 0, 1, !}`, 5 caracteres.
- Contraseña de longitud 3.
- Debe tener al menos una letra `{a, b}` y un dígito `{0, 1}`.
- El símbolo `!` es opcional.

`5^3 - 3^3 - 3^3 + 1^3 = 72`.

Por eso, el algoritmo devuelve **72 contraseñas válidas**.

## 5. Algoritmo 3: generación de contraseñas

Para generar una contraseña se utiliza `secrets.choice`, que selecciona caracteres usando aleatoriedad adecuada para secretos.

**Pseudocódigo:**

```text
verificar que el conteo de contraseñas válidas es mayor que cero
repetir hasta encontrar una contraseña válida:
    crear una cadena de longitud n eligiendo al azar desde todo el alfabeto
    si la cadena cumple las clases obligatorias:
        devolver la cadena
```

Primero se forma la cadena completa y luego se comprueba si cumple. Esto se llama **método de rechazo**. Si cada cadena inicial de `A^n` se elige uniformemente, las cadenas que se aceptan también quedan distribuidas uniformemente entre las válidas.

Antes de repetir se comprueba el conteo. Si vale cero se devuelve un error, en vez de entrar en un bucle sin fin. También se incorporó un máximo de intentos para impedir que el programa quede trabajando indefinidamente en casos muy poco probables.

**Limitación:** si casi todas las cadenas se rechazan, puede tardar demasiado. En otra fase podría implementarse un método de generación directa más eficiente.

## 6. Algoritmo 4: entropía y tiempos

El conteo se realiza con enteros exactos. Cuando hay al menos una contraseña válida, se calcula:

- `H = log2(total)`, entropía de generación en bits.
- `T_max = total / velocidad`, tiempo máximo teórico.
- `T_promedio = (total + 1) / (2 * velocidad)`, tiempo esperado, si no se repiten intentos.

**Ejemplo:** con 72 contraseñas y 1000 intentos por segundo:

- Entropía: `log2(72) ≈ 6,1699 bits`.
- Tiempo máximo: `72 / 1000 = 0,072 segundos`.
- Tiempo esperado: `73 / 2000 = 0,0365 segundos`.

Se utiliza `Decimal` de Python para expresar tiempos con números muy grandes sin convertir todo a `float`. Los conteos grandes se convierten en **texto** al preparar la salida JSON.

Estas fórmulas no predicen el tiempo real de un ataque. No se están considerando bloqueos de cuentas, límites del servidor, redes ni decisiones humanas.

## 7. Validación del funcionamiento

Las pruebas están en `tests/test_nucleo.py`. Se verifican, entre otras cosas:

- El principio multiplicativo cuando no se exigen clases.
- El caso de 72 contraseñas del informe.
- La configuración imposible de 4 clases y longitud 3.
- El caso grande de cuatro clases: `333061772956016262512640`.
- El contraste contra una enumeración independiente con `itertools.product`.
- La generación de cadenas que cumplan las reglas.
- El cálculo de entropía y tiempo esperado.
- El manejo de alfabeto incorrecto y velocidades inválidas.
- La respuesta preparada para JSON.

La comprobación por enumeración **no utiliza la función matemática de conteo** para establecer el resultado esperado: construye y filtra todas las secuencias de un espacio pequeño. Eso permite detectar errores en la fórmula.

### Resultado de la ejecución local

En la ejecución local de esta versión, realizada el **06/12/2026**, se obtuvieron **35 pruebas correctas** y una **cobertura combinada de líneas y ramas del 99,19 %** para `nucleo.py`, medida con `pytest-cov`. Estos resultados deben repetirse en el entorno del equipo y acompañarse con evidencias auténticas en GitHub.

El instructivo establece al menos 70 % de cobertura para el núcleo algorítmico. La cobertura no demuestra, por sí sola, que todos los resultados sean correctos. Las pruebas matemáticas independientes también son necesarias.

## 8. Análisis de complejidad

Se utiliza **k** para la cantidad de clases obligatorias y **n** para la longitud.

| Operación | Costo aproximado |
|---|---|
| Producto `q^n` | Una potenciación de enteros grandes. |
| Inclusión-exclusión | `2^k` términos; se revisan hasta `k` clases en cada uno. Aproximadamente `O(k · 2^k)` operaciones básicas, sin contar el costo de las potencias de enteros grandes. |
| Validación de una contraseña | `O(n · k)` en una implementación sencilla, para clases de tamaño acotado. |
| Generación aleatoria por rechazo | `O(n / p)` pasos esperados de generación/validación, donde `p = contraseñas_válidas / q^n`. |
| Enumeración exhaustiva de pruebas | `O(n · q^n)` o mayor cuando se revisan varias clases. Solo se utiliza en conjuntos pequeños. |

El conteo exacto requiere procesar números cuyo tamaño crece con la longitud. Por eso, aunque la fórmula tenga pocos términos para cuatro clases, su costo real no debe tratarse como constante.

## 9. Qué debe demostrar José en la Fase 4

1. Abrir el archivo `nucleo.py` y explicar qué entradas recibe el conteo.
2. Mostrar el caso de 72 contraseñas y señalar su fórmula.
3. Ejecutar `python demo.py` para obtener los resultados.
4. Explicar por qué `generar_contrasena` usa `secrets` y rechazo.
5. Ejecutar `python -m unittest discover -s tests -v`.
6. Explicar qué pruebas revisó Gabriel y cuáles ampliará Anthony.

### Guion breve de exposición

> Mi parte fue desarrollar el núcleo de algoritmos en Python. Para el conteo apliqué el principio del producto cuando no hay clases obligatorias, y cuando existen restricciones utilicé inclusión-exclusión. Por ejemplo, para dos letras, dos números y un símbolo opcional, con longitud tres y exigiendo letra y número, el programa calcula 72 combinaciones. También implementé la entropía, los tiempos teóricos de fuerza bruta y la generación con el módulo secrets. El programa está separado del frontend para que podamos comprobar primero los resultados. Finalmente, hicimos pruebas automáticas y contrastamos algunos resultados con enumeración exhaustiva.

### Límites a explicar si pregunta la docente

- Se permite repetición de caracteres; la versión sin repetición no está implementada.
- La entropía describe una **generación aleatoria uniforme**, no una contraseña humana elegida a mano.
- Los tiempos dependen de la velocidad `V` escogida; los perfiles predefinidos son orientativos y no representan mediciones recientes de ataques reales.
- La implementación aún no incluye interfaz web, API ni base de datos.
- La uniformidad está sustentada por el método de generación, pero queda pendiente una evaluación estadística independiente por parte de QA.

## 10. Coordinación con el equipo

| Responsable | Qué necesita de esta parte |
|---|---|
| Gabriel Delgado | Confirmar que las fórmulas, casos y supuestos coinciden con su modelo. |
| Sebastián Averos | Importar las funciones y conectarlas a los endpoints. |
| Anthony Coello | Revisar las pruebas, agregar integración y comprobar uniformidad. |
| Walter Orozco | Documentar instrucciones de instalación y resultados de pruebas. |
| Carlos Villamar | Registrar el avance real y comprobar los hitos del cronograma. |

Se conserva la planificación de la investigación formativa como **referencia**, pero el equipo debe registrar fechas reales y no atribuirse trabajo que no haya ejecutado.
