# Rendimiento real del programa

Fecha: 2026-12-12 | Entorno: Linux x86_64, Python 3.13.18.

Comando: `python scripts/medir_rendimiento.py`

Son tiempos de EJECUCIÓN del código, no tiempos teóricos de fuerza bruta.

Equipo: x86_64 | Python 3.13.18
Promedio de 200 ejecuciones por celda (milisegundos)

| n | Obligatorias (k) | Dígitos de N | contar_contrasenas | analizar_escenario | generar_contrasena |
|---:|---:|---:|---:|---:|---:|
| 8 | 0 | 16 | 0.0045 | 0.0568 | 0.0182 |
| 12 | 0 | 24 | 0.0041 | 0.0606 | 0.0233 |
| 12 | 2 | 24 | 0.0068 | 0.0841 | 0.0388 |
| 12 | 4 | 24 | 0.0121 | 0.0966 | 0.0332 |
| 16 | 4 | 32 | 0.0091 | 0.0677 | 0.035 |
| 64 | 4 | 127 | 0.0102 | 0.0757 | 0.0885 |
| 256 | 4 | 506 | 0.0161 | 0.1145 | 0.362 |
| 1000 | 4 | 1974 | 0.1122 | 0.5534 | 1.2246 |
