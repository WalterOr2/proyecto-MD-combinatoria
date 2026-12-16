-- Historial de experimentos. NUNCA se guardan contraseñas.
-- NUMERIC sin escala guarda exactamente conteos enormes (por ejemplo 94^1000).
CREATE TABLE IF NOT EXISTS historial (
    id                       SERIAL PRIMARY KEY,
    fecha                    TIMESTAMP NOT NULL DEFAULT NOW(),
    longitud                 INTEGER NOT NULL CHECK (longitud BETWEEN 1 AND 1000),
    clases                   TEXT NOT NULL,
    obligatorias             TEXT NOT NULL,
    total_contrasenas        NUMERIC NOT NULL,
    entropia_bits            DOUBLE PRECISION,
    velocidad                NUMERIC NOT NULL,
    tiempo_esperado_segundos NUMERIC
);
