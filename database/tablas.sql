-- Tabla única del historial de experimentos.
-- NUNCA se guardan contraseñas: solo parámetros y resultados.
-- NUMERIC sin escala conserva exactamente conteos enormes (p. ej. 94^1000).

CREATE TABLE IF NOT EXISTS experimentos (
    id                        SERIAL PRIMARY KEY,
    fecha                     TIMESTAMP NOT NULL DEFAULT NOW(),
    longitud                  INTEGER NOT NULL CHECK (longitud BETWEEN 1 AND 1000),
    clases_seleccionadas      TEXT NOT NULL,
    clases_obligatorias       TEXT NOT NULL,
    tamano_alfabeto           INTEGER NOT NULL,
    total_contrasenas         NUMERIC NOT NULL,
    entropia_bits             DOUBLE PRECISION,
    velocidad                 NUMERIC NOT NULL,
    tiempo_esperado_segundos  NUMERIC,
    tiempo_maximo_segundos    NUMERIC,
    perfil_ataque             TEXT,
    descripcion_clases        TEXT
);

-- Si la tabla ya existía de una versión anterior, se agregan las columnas nuevas.
ALTER TABLE experimentos ADD COLUMN IF NOT EXISTS perfil_ataque TEXT;
ALTER TABLE experimentos ADD COLUMN IF NOT EXISTS descripcion_clases TEXT;
