# Instalación en Windows (PowerShell, paso a paso)

Guía para ejecutar el **Generador de contraseñas y calculadora de fuerza bruta** en una PC con
Windows 10 u 11. Todos los comandos se escriben en **PowerShell**, dentro de la carpeta del proyecto.

## 0. Programas necesarios

| Programa | Versión | Para qué | Descarga |
|---|---|---|---|
| Python | 3.11, 3.12 o 3.13 | Núcleo, API y pruebas | https://www.python.org/downloads/ (marcar **«Add python.exe to PATH»**) |
| Git | cualquiera reciente | Ramas y commits | https://git-scm.com/download/win |
| PostgreSQL | 14 o superior | Historial (opcional) | https://www.postgresql.org/download/windows/ |
| Node.js | 18 LTS o superior | Solo para el manual Docusaurus (opcional) | https://nodejs.org/ |

Comprobar que quedaron instalados (cerrar y abrir PowerShell después de instalar):

```powershell
python --version
git --version
```

## 1. Obtener el proyecto

Si ya está en GitHub:

```powershell
git clone https://github.com/WalterOr2/proyecto-MD-combinatoria.git
```

```powershell
cd proyecto-MD-combinatoria
```

Si se usa el archivo `PROYECTO_COMPLETO.zip`, descomprimirlo y entrar a la carpeta:

```powershell
cd "$HOME\Downloads\PROYECTO_COMPLETO"
```

## 2. Crear el entorno virtual e instalar dependencias

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

Si aparece el error «la ejecución de scripts está deshabilitada en este sistema», ejecutar una sola vez
y volver a activar:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Al activarse, la línea de PowerShell empieza con `(.venv)`. Instalar las bibliotecas:

```powershell
pip install -r requirements.txt
```

## 3. Ejecutar las pruebas (un solo comando)

```powershell
python -m pytest tests -v --cov=src.nucleo --cov-branch --cov-report=term-missing
```

Resultado esperado sin PostgreSQL: **118 passed, 2 skipped** y cobertura de `src/nucleo.py` del **100 %**.
Las 2 omitidas son las del historial; con PostgreSQL configurado (paso 5) salen **120 passed**.
Puede aparecer 1 aviso `StarletteDeprecationWarning`: viene de la biblioteca FastAPI, no del proyecto.

Verificaciones adicionales:

```powershell
python demo.py
```

```powershell
python scripts/prueba_chi_cuadrado.py
```

```powershell
python scripts/medir_rendimiento.py
```

## 4. Iniciar la aplicación

```powershell
python -m uvicorn src.main:app --reload
```

Abrir en el navegador: **http://localhost:8000**. La documentación automática de la API está en
**http://localhost:8000/docs**. Para detener el servidor: `Ctrl + C`.

Sin PostgreSQL funcionan todas las pestañas excepto **Historial**, que muestra un aviso.

## 5. Configurar PostgreSQL (para el historial)

1. Instalar PostgreSQL. Durante la instalación se elige la contraseña del usuario `postgres`; anotarla.
2. Abrir **SQL Shell (psql)** desde el menú Inicio, pulsar Enter en las preguntas y escribir la contraseña de `postgres`.
3. Crear un usuario y una base para el proyecto (cambie la contraseña de ejemplo):

```sql
CREATE USER md_app WITH PASSWORD 'elija_una_contrasena';
CREATE DATABASE md_contrasenas OWNER md_app;
\q
```

4. En PowerShell, dentro de la carpeta del proyecto, crear el archivo `.env` a partir de la plantilla:

```powershell
Copy-Item .env.example .env
```

```powershell
notepad .env
```

5. Escribir en `.env` (una sola línea, con su contraseña) y guardar:

```text
DATABASE_URL=postgresql://md_app:elija_una_contrasena@localhost:5432/md_contrasenas
```

La tabla `experimentos` se crea sola la primera vez que se usa el historial (archivo `database/tablas.sql`).
El archivo `.env` está en `.gitignore`: **nunca** se sube a GitHub.

Comprobar que el servicio está iniciado (si dice `Stopped`, iniciarlo desde «Servicios» de Windows):

```powershell
Get-Service postgresql*
```

## 6. Manual de usuario (Docusaurus, opcional)

```powershell
cd docs-site
```

```powershell
npm install
```

```powershell
npm start
```

Se abre en http://localhost:3000. Para volver a la carpeta del proyecto: `cd ..`

## 7. Problemas frecuentes

| Problema | Solución |
|---|---|
| `python` no se reconoce | Reinstalar Python marcando «Add python.exe to PATH», o usar `py` en lugar de `python`. |
| `Activate.ps1` bloqueado | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `ModuleNotFoundError: No module named 'src'` | Ejecutar los comandos desde la carpeta raíz del proyecto (donde está `README.md`). |
| Historial: «no está disponible (PostgreSQL)» | Revisar que el servicio esté iniciado y que `DATABASE_URL` en `.env` sea correcta. |
| La conexión falla aunque `.env` parece correcto | Probar los mismos datos en PowerShell con `psql -h localhost -U md_app -d md_contrasenas` (si `psql` no se reconoce, usar SQL Shell y escribir `localhost`, `md_contrasenas`, `5432`, `md_app` en las preguntas). Si dice que la autenticación falló, cambiar la contraseña desde SQL Shell como `postgres`: `ALTER USER md_app WITH PASSWORD 'nueva_clave';` y escribir la misma en `.env`. |
| El puerto 8000 está ocupado | `python -m uvicorn src.main:app --reload --port 8001` y abrir http://localhost:8001 |
| `npm` no se reconoce | Instalar Node.js LTS y abrir una nueva ventana de PowerShell. |
