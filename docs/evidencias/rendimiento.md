# Rendimiento real del programa

Fecha: 2026-12-15 | Equipo: Intel Xeon @ 2.30 GHz (4 núcleos), 15 GB de RAM | Linux x86_64 (Ubuntu 24.04), Python 3.13.18 | Comando: `python scripts/medir_rendimiento.py`

Tiempos de EJECUCIÓN del código (promedio de 200 ejecuciones), no tiempos teóricos de fuerza bruta.

| n | k | Dígitos de N | contar (ms) | analizar (ms) | generar (ms) |
|---:|---:|---:|---:|---:|---:|
| 8 | 0 | 16 | 0.0009 | 0.0092 | 0.0186 |
| 12 | 4 | 24 | 0.0048 | 0.0251 | 0.0357 |
| 64 | 4 | 127 | 0.0064 | 0.0325 | 0.1125 |
| 256 | 4 | 506 | 0.0113 | 0.0721 | 0.4294 |
| 1000 | 4 | 1974 | 0.0728 | 0.7271 | 1.6943 |
