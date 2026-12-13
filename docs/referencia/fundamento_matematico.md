# Generador de contraseñas y calculadora de fuerza bruta
Fundamento matemático y pautas de implementación. Documento de referencia para el equipo.

## 1. Alcance y notación
Fórmulas, supuestos y casos de prueba del núcleo numérico, independientes del lenguaje de programación.
- N: tamaño del alfabeto (símbolos distintos).
- L: longitud de contraseña; k: número de palabras de una passphrase.
- H: entropía en bits, H = log2(|S|).
- |S|: espacio de búsqueda.
- V: velocidad del atacante (intentos/s o hashes/s).
- T: tiempo en segundos; año juliano = 31557600 s.

## 2. Entropía de una contraseña aleatoria
Elección uniforme e independiente por carácter: |S| = N^L; H = log2(N^L) = L*log2(N). Cada carácter aporta log2(N) bits. El documento afirma que aumentar la longitud es siempre más rentable que ampliar el alfabeto: pasar de 94 a 189 símbolos aporta aproximadamente 1 bit por carácter, y añadir un carácter aporta 6,55 bits.

|Alfabeto|N|bits/carácter|L=8|L=12|L=16|L=20|
|---|---:|---:|---:|---:|---:|---:|
|Dígitos|10|3,322|26,6|39,9|53,2|66,4|
|Minúsculas|26|4,700|37,6|56,4|75,2|94,0|
|Mayúsculas + minúsculas|52|5,700|45,6|68,4|91,2|114,0|
|Alfanumérico|62|5,954|47,6|71,5|95,3|119,1|
|ASCII imprimible (26+26+10+32)|94|6,555|52,4|78,7|104,9|131,1|

Longitud mínima: L_min = ceil(H_objetivo/log2(N)).

|Objetivo (bits)|N=26|N=62|N=94|Diceware W=7776 (palabras)|
|---:|---:|---:|---:|---:|
|40|9|7|7|4|
|60|13|11|10|5|
|80|18|14|13|7|
|100|22|17|16|8|
|128|28|22|20|10|

## 3. Passphrases (Diceware)
Con W palabras y k elecciones uniformes e independientes: H = k*log2(W). W=7776: 12,925 bits/palabra; W=1296: 10,340 bits/palabra. Seis palabras de 7776 dan 77,5 bits; siete, 90,5; ocho, 103,4. Separadores y mayúsculas solo suman entropía si son aleatorios; una regla fija aporta 0 bits. La lista es pública; la seguridad depende de la elección aleatoria de índices.

## 4. Fuerza bruta: tiempo y probabilidad
Con candidatos equiprobables probados sin repetir, la posición del acierto es uniforme entre 1 y |S|.
- Intentos esperados = (|S|+1)/2 ≈ 2^(H-1).
- T_esperado = 2^(H-1)/V (aproximación del documento).
- T_peor = 2^H/V.
- P(éxito en t segundos) = min(1,V*t/2^H).
- t_p = p*2^H/V.
- Varios objetivos sin sal: para M hashes, el documento estima primer acierto ≈ T/M, H_efectiva=H-log2(M); con sal única por usuario indica que no hay ahorro y cada objetivo cuesta T completo.
- KDF con c iteraciones: V/c, equivalente a H_efectiva=H+log2(c). Es preferible usar V medido para el algoritmo y coste.

## 5. Perfiles de atacante
V depende del hash y hardware, no de la contraseña. Permitir perfiles y valor personalizado. Valores indicativos que deben contrastarse con benchmarks vigentes antes de fijarlos como constantes.

|Perfil|V (intentos/s)|Escenario|
|---|---:|---|
|Online limitado|10^1|Login con bloqueo o retardo|
|Offline lento|10^4|Hash robado bcrypt/scrypt/Argon2 con coste alto, una GPU|
|Offline rápido|10^11|MD5/SHA-1/NTLM/SHA-256 sin KDF, GPU de gama alta|
|Clúster|10^13|Decenas a cientos de GPU contra hash rápido|

Reportar siempre V*100 como margen conservador (equivalente a restar 6,64 bits).

Tabla de tiempos esperados del PDF (valores originales, no recalculados; edad univ. = edad del universo):

|H|Online|Offline lento|Offline rápido|Clúster|
|---:|---|---|---|---|
|40|1742 años|2 años|5 s|<1 s|
|50|1,8*10^6 años|1784 años|2 h|56 s|
|60|1,8*10^9 años|1,8*10^6 años|67 días|16 h|
|70|135,5 veces edad univ.|1,9*10^9 años|187 años|2 años|
|80|10^5 veces edad univ.|138,8 veces edad univ.|1,9*10^5 años|1915 años|
|100|10^11 veces edad univ.|10^8 veces edad univ.|14,6 veces edad univ.|2,0*10^9 años|
|128|10^19 veces edad univ.|10^16 veces edad univ.|10^9 veces edad univ.|10^7 veces edad univ.|

## 6. Clasificación sugerida
|H (bits)|Etiqueta|Comentario del documento|
|---|---|---|
|<40|Muy débil|Segundos/minutos frente a hash rápido|
|40-59|Débil|Aceptable solo online limitado|
|60-79|Aceptable|Resiste offline lento; vulnerable a clúster con hash rápido|
|80-99|Fuerte|Resiste razonablemente cualquier perfil actual|
|>=100|Muy fuerte|Fuera de alcance de fuerza bruta con tecnología previsible|
Los umbrales son una convención; mostrar junto con T y V.

## 7. Políticas de composición
Exigir al menos un carácter de cada clase excluye cadenas: H ya no es L*log2(N). Para clases exigidas de tamaños n1...nm y N=sum(ni), el conteo por inclusión-exclusión es:

|S_validas| = sum_{A subconjunto de {1,...,m}} (-1)^|A| * (N - sum_{i en A} ni)^L.
H = log2(|S_validas|).

Generar cadena completa uniforme y rechazarla si incumple la política; insertar caracteres obligatorios en posiciones fijas no es uniforme. Probabilidad de aceptación = |S_validas|/N^L, potencialmente baja con longitudes pequeñas y muchas clases.

## 8. Aritmética modular y estructuras algebraicas
### 8.1. Modelo formal
Alfabeto Sigma, |Sigma|=N; Sigma^L son las cadenas de longitud L. Numerar símbolos 0...N-1. Cada contraseña w=(d_(L-1),...,d_0) corresponde a k=sum_{i=0}^{L-1} d_i*N^i, 0<=k<N^L. Biyectiva Sigma^L <-> Z_(N^L) por unicidad de representación en base N. Generar uniformemente equivale a elegir k uniforme; recorrer el espacio equivale a contar desde 0 hasta N^L-1.
- Sigma* con concatenación es monoide libre (asociatividad, neutro cadena vacía). La longitud es homomorfismo hacia (N naturales,+): |uv|=|u|+|v|.
- Axiomas de Kolmogorov: P(w)=1/N^L, P>=0, sum P=1. Shannon: H=-sum P(w)*log2(P(w))=log2(N^L)=L*log2(N).

### 8.2. División euclidiana y sesgo de módulo
M=256 valores de un byte, M=q*N+r, 0<=r<N. f(b)=b mod N, b en {0,...,M-1}.

Teorema: |f^(-1)(j)|=q+1 si j<r; q si r<=j<N.
Demostración: b=j+t*N, t>=0 y j+t*N<=M-1. Hay floor((M-1-j)/N)+1 valores. M-1-j=q*N+(r-1-j). Si j<r, 0<=r-1-j<N y el cociente es q; si j>=r, -N<=r-1-j<=-1 y el cociente es q-1. Por tanto hay q+1 o q preimágenes, respectivamente.

Corolario 1 (palomar): f es uniforme si y solo si r=0, es decir, N divide M. Si r!=0 las casillas no pueden tener igual tamaño.
Corolario 2 (rechazo): descartar b>=q*N deja exactamente q preimágenes por residuo. P(aceptar)=q*N/M>1/2 para N<=M; menos de 2 bytes por carácter en promedio.
- limite=floor(M/N)*N.
- Rechazar b>=limite.
- P(aceptar)=limite/M.

Ejemplo N=94: 256=2*94+68. 68 símbolos con 3 preimágenes (3/256), 26 con 2 (2/256); 68*3+26*2=256. El documento indica min-entropía de 6,555 a 6,415 bits/carácter (pérdida 0,140; 1,7 bits en 12 caracteres). Límite=188, aceptación=0,734. Para N>256 usar 2 o más bytes, M=2^(8m), o enteros de 32 bits.

### 8.3. Anillos y generadores predecibles
(Z_m,+,·) anillo conmutativo con unidad, cuerpo si y solo si m primo. LCG: x_(n+1)=a*x_n+c (mod m). Con salidas consecutivas x0,x1,x2: a ≡ (x2-x1)*(x1-x0)^(-1) (mod m), c ≡ x1-a*x0 (mod m), cuando x1-x0 es invertible. Con a y c las salidas futuras quedan determinadas. Entropía real <=log2(m) (estado inicial); por ello se exige CSPRNG.

### 8.4. Grupo simétrico y barajado
Permutaciones de n elementos: grupo S_n, |S_n|=n!. Fisher-Yates uniforme si en paso i se elige j uniforme en {0,...,i} con rechazo, no con mod directo. Cada permutación tiene probabilidad 1/n!; al menos log2(n!) bits aleatorios.
- Sin repetición: N!/(N-L)! cadenas; H=log2[N!/(N-L)!], menor que L*log2(N) según el documento.
- Filtrar caracteres ambiguos (0/O,1/l/I) redefine N.

### 8.5. Aleatoriedad
Obligatorio CSPRNG del sistema: secrets/os.urandom (Python), crypto.getRandomValues (JS). random()/Math.random() son predecibles y anulan el cálculo de entropía.

### 8.6. Colisiones
Para k valores uniformes de n bits: P(colisión) ≈ 1-exp(-k^2/2^(n+1)); con k≈2^(n/2) ya es apreciable.

## 9. Límites del modelo
Fórmulas válidas para generación uniforme por máquina. N^L sobrestima contraseñas humanas (ej. Password1!). Ataques reales usan diccionarios, mutaciones, combinaciones y filtraciones; importa la posición del candidato. Para contraseñas arbitrarias se sugiere estimación por patrones (diccionario, secuencia, repetición, fecha, teclado; enfoque zxcvbn) y distinguirla visualmente de la entropía de generación. La entropía pertenece al proceso, no a la cadena. Reutilizar contraseñas reduce la seguridad al servicio más débil.

## 10. Consideraciones numéricas
- Dominio logarítmico: N^L desborda float64 si L*log10(N)>308 (ej. L=160,N=94). H=L*log2(N); log2(T)=(H-1)-log2(V). Convertir unidades al mostrar.
- Conteo exacto con int de Python, BigInt JS o decimal. Inclusión-exclusión con enteros exactos para evitar cancelación en float.
- T gigantescos: notación científica y referencias (edad universo ≈1,38*10^10 años).
- Redondear H a 1 decimal en interfaz, conservar precisión interna.
- Validar L>=1,N>=2,V>0 y avisar/rechazar si se rompe uniformidad.

## 11. Casos de prueba de referencia
El documento declara valores calculados por script y validación de inclusión-exclusión por enumeración exhaustiva para L=4 y clases de tamaños 2,2,1 (100% de coincidencia). Valores originales:

|#|Caso|Esperado|
|---:|---|---|
|1|H(L=8,N=26)|37,60 bits|
|2|H(L=12,N=94)|78,66 bits|
|3|H(L=16,N=62)|95,27 bits|
|4|Diceware k=6,W=7776|77,55 bits|
|5|T esperado H=78,66,V=10^10|7,5*10^5 años (≈2,38*10^13 s)|
|6|T esperado H=78,66,V=10^11|7,5*10^4 años|
|7|L=12, cuatro clases obligatorias 26,26,10,32|333061772956016262512640|
|8|H caso 7|78,140 bits (pérdida 0,515 bits)|
|9|P(aceptar) cadena caso 7|0,6998|
|10|Rechazo byte N=94|límite 188; P=0,7344|
|11|Rechazo byte N=62|límite 248; P=0,9688|
|12|Rechazo byte N=26|límite 234; P=0,9141|
|13|P(éxito) en 1 año, H=70,V=10^11|0,27%|
|14|Preimágenes b mod 94, b=0...255|68 con 3, 26 con 2|
Ejemplo caso 5 según PDF: 2^77,66 ≈2,37*10^23 intentos; /10^10 ≈2,37*10^13 s; /31557600 ≈7,5*10^5 años.

## 12. Criterios de aceptación
- Fórmulas de secciones 2-7 cubiertas por pruebas con casos de sección 11 (tolerancia 10^-9 en bits).
- Uniformidad: chi-cuadrado sobre >=10^6 muestras por carácter; no usar b mod N sin rechazo.
- V configurable y perfil visible junto al resultado.
- Diferenciar entropía de generación y estimación por patrones.
- Sin desbordamiento ni pérdida de precisión para L hasta 1000 y H hasta 10^4 bits.
- No prometer seguridad absoluta; informar V y modelo uniforme.

Nota de conversión: se conservaron los valores y afirmaciones del PDF, incluso los que requieren revisión matemática. No se han recalculado ni corregido silenciosamente.
