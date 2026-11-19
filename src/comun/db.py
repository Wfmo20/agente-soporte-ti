"""Conexión a Postgres (DATABASE_URL): memoria de conversaciones, reservas de salas, registro de ejecuciones
y derivaciones del evaluador.

Todo vive en el esquema DB_SCHEMA (por defecto `soporte_ti`), así se puede compartir la base con otro proyecto
sin chocar con sus tablas. Sin DATABASE_URL el proyecto funciona igual: memoria en RAM, reservas en un archivo
JSON local y registro de ejecuciones en memoria (así corren las pruebas y el modo local sin base de datos).
"""
import logging
import os
import re
import threading
import unicodedata

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

log = logging.getLogger("uvicorn.error")

ESQUEMA = """
CREATE TABLE IF NOT EXISTS reservas (
    codigo   text PRIMARY KEY,                  -- RES-0001…
    sala     text NOT NULL,
    fecha    date NOT NULL,
    inicio   time NOT NULL,
    fin      time NOT NULL,
    motivo   text NOT NULL,
    usuario  text NOT NULL,                     -- dueño: lo pone el canal autenticado, nunca el modelo
    origen   text NOT NULL DEFAULT 'usuario',   -- 'ejemplo' = datos de prueba que se regeneran al arrancar
    creada   timestamptz NOT NULL DEFAULT now()
);
CREATE SEQUENCE IF NOT EXISTS reservas_numero START 101;
CREATE TABLE IF NOT EXISTS ejecuciones (
    id       text PRIMARY KEY,
    creada   timestamptz NOT NULL DEFAULT now(),
    datos    jsonb NOT NULL                     -- canal, ruta, pasos, modelos, parada, estado, duración…
);
CREATE TABLE IF NOT EXISTS derivaciones (
    id       serial PRIMARY KEY,                -- DER-0001… (respaldo si n8n no entrega ticket)
    creada   timestamptz NOT NULL DEFAULT now(),
    datos    jsonb NOT NULL
)
"""

_pool: ConnectionPool | None = None
_listo = False
_lock = threading.Lock()


def norm(texto: str) -> str:
    """Minúsculas y sin tildes, para comparar 'Sala R1' con 'sala r1'."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sin_tildes.lower().split())


def activa() -> bool:
    return bool(os.environ.get("DATABASE_URL"))


def esquema() -> str:
    nombre = os.environ.get("DB_SCHEMA", "soporte_ti")
    if not re.fullmatch(r"[a-z_][a-z0-9_]*", nombre):
        raise ValueError("DB_SCHEMA solo admite minúsculas, números y _")
    return nombre


def _kwargs() -> dict:
    # autocommit + dict_row: lo que exige PostgresSaver, y cómodo para las demás consultas.
    return {"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row,
            "options": f"-c search_path={esquema()}"}


def conectar() -> psycopg.Connection:
    """Una conexión suelta (la usa el servidor MCP, que vive en otro proceso y no necesita pool)."""
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5, **_kwargs())


def pool() -> ConnectionPool:
    """Pool de conexiones (se abre al primer uso). Crea el esquema y las tablas si faltan."""
    global _pool, _listo
    with _lock:
        if _pool is None:
            _pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=5, timeout=5, open=False,
                                   kwargs=_kwargs())
            _pool.open(wait=False)
        if not _listo:
            _preparar(_pool)  # si la base no responde, lanza y se reintenta en el próximo uso
            _listo = True
    return _pool


def _preparar(p: ConnectionPool) -> None:
    with p.connection() as conn:
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS {esquema()}")
        for sentencia in filter(str.strip, ESQUEMA.split(";")):  # de a una: con prepare_threshold=0 no se admiten varias
            conn.execute(sentencia)
    log.info("Postgres listo: esquema %s y tablas creadas", esquema())


def cerrar() -> None:
    global _pool, _listo
    with _lock:
        if _pool is not None:
            _pool.close()
        _pool, _listo = None, False
