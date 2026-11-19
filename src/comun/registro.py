"""Registro simple de ejecuciones: qué flujo se ejecutó, qué herramientas usó y cómo terminó.

Con DATABASE_URL se guarda en la tabla `ejecuciones` (sobrevive a reinicios); sin ella, en memoria (últimas 200).
Cada respuesta de /chat trae su `ejecucion_id`, que se consulta en GET /ejecuciones/{id}.
"""
import threading
import uuid
from collections import deque
from datetime import datetime, timezone

import psycopg
from psycopg.types.json import Jsonb

from src.comun import db

_memoria: deque[dict] = deque(maxlen=200)
_lock = threading.Lock()


def nuevo_id() -> str:
    return "EJ-" + uuid.uuid4().hex[:10]


def guardar(datos: dict) -> None:
    """Guarda una ejecución (`datos` debe traer `id`). Nunca lanza: si Postgres falla, queda en memoria."""
    datos = {"creada": datetime.now(timezone.utc).isoformat(timespec="seconds"), **datos}
    if db.activa():
        try:
            with db.pool().connection() as conn:
                conn.execute("INSERT INTO ejecuciones (id, datos) VALUES (%s, %s)", (datos["id"], Jsonb(datos)))
            return
        except psycopg.Error:
            db.log.exception("No se pudo guardar la ejecución %s en Postgres: queda en memoria", datos["id"])
    with _lock:
        _memoria.append(datos)


def listar(limite: int = 20) -> list[dict]:
    """Las últimas ejecuciones, de la más nueva a la más antigua."""
    if db.activa():
        try:
            with db.pool().connection() as conn:
                filas = conn.execute("SELECT datos FROM ejecuciones ORDER BY creada DESC LIMIT %s", (limite,)).fetchall()
            return [f["datos"] for f in filas]
        except psycopg.Error:
            db.log.exception("No se pudo leer el registro de Postgres: se muestra el de memoria")
    with _lock:
        return list(reversed(_memoria))[:limite]


def buscar(id_: str) -> dict | None:
    if db.activa():
        try:
            with db.pool().connection() as conn:
                fila = conn.execute("SELECT datos FROM ejecuciones WHERE id = %s", (id_,)).fetchone()
            if fila:
                return fila["datos"]
        except psycopg.Error:
            db.log.exception("No se pudo leer la ejecución %s de Postgres", id_)
    with _lock:
        return next((e for e in _memoria if e["id"] == id_), None)
