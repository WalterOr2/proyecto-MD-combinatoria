La entropía, explicada simple

Idea central: la entropía mide cuánta incertidumbre tiene un atacante sobre tu contraseña. Se mide en bits.

	•	1 bit = una moneda al aire: 2 resultados posibles.
	•	H bits = hay 2H contraseñas posibles igual de probables.
	•	Cada bit extra duplica el trabajo del atacante.

Fórmulas clave:

	•	H = L · log₂(N): L es la longitud y N el tamaño del alfabeto. Un dígito (N=10) aporta 3,32 bits; un carácter ASCII (N=94), 6,55 bits.
	•	Espacio de búsqueda |S| = 2H: el número total de contraseñas posibles.
	•	Intentos esperados ≈ 2H−1: en promedio el atacante encuentra la contraseña a mitad del recorrido, por eso se resta 1.
	•	T = 2H−1 / V: el tiempo depende de V, los intentos por segundo que permite el hash. Contra bcrypt (lento) o MD5 (rápido) el mismo H da tiempos muy distintos.

Conceptos relacionados:

	•	Aleatoriedad: la entropía es de cómo se generó la contraseña, no de cómo se ve. Tr0ub4dor&3 parece compleja, pero si la inventó una persona tiene pocos bits reales.
	•	Min-entropía: −log₂(probabilidad del símbolo más probable). Es la medida pesimista y la que baja con el sesgo de módulo.
	•	Uniformidad: todas las opciones deben ser equiprobables. Si algunas son más probables, el atacante prueba esas primero.
	•	Passphrase: k palabras de una lista de W dan k·log₂(W) bits. Seis palabras Diceware dan 77,5 bits y son más fáciles de recordar.