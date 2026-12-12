---
sidebar_position: 2
---

# Instalación

## Requisitos

- Python 3.10 o superior.
- PostgreSQL 14 o superior (opcional: sin él, todo funciona excepto el historial).
- Node.js 18 o superior (solo para ver este manual).

## Windows (PowerShell)

```powershell
git clone https://github.com/WalterOr2/proyecto-MD-combinatoria.git
cd proyecto-MD-combinatoria
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Si PowerShell bloquea la activación: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Linux / WSL (Ubuntu)

```bash
git clone https://github.com/WalterOr2/proyecto-MD-combinatoria.git
cd proyecto-MD-combinatoria
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Base de datos

1. Crear un usuario y una base en PostgreSQL (por ejemplo con pgAdmin o `psql`):

   ```sql
   CREATE USER md_app WITH PASSWORD 'elija_una_contrasena';
   CREATE DATABASE md_contrasenas OWNER md_app;
   ```

2. Escribir esos datos en `.env`:

   ```
   DATABASE_URL=postgresql://md_app:elija_una_contrasena@localhost:5432/md_contrasenas
   ```

La tabla `experimentos` se crea sola la primera vez que se usa el historial
(definición en `database/tablas.sql`).

## Ejecutar

```bash
python -m uvicorn src.main:app --reload
```

Abrir http://localhost:8000 en el navegador.
