"""Herramientas del agente evaluador.

`notificar_tecnico` delega por A2A en el flujo de n8n (N8N_A2A_URL), que avisa al técnico por Telegram y
devuelve el número de ticket. Si n8n no responde, la ruta de respaldo registra la derivación en la base
(tabla `derivaciones`, o en memoria sin DATABASE_URL) con un número DER-…: el caso nunca se pierde y nunca
se inventa un ticket.
"""
import itertools
import logging
import os
import threading

import psycopg
from psycopg.types.json import Jsonb

from src.comun import a2a, db

log = logging.getLogger("uvicorn.error")
TIMEOUT_N8N = float(os.environ.get("N8N_TIMEOUT", "30"))
DERIVACIONES: list[dict] = []  # solo sin DATABASE_URL
_numero = itertools.count(1)
_lock = threading.Lock()


def registrar_derivacion(caso: dict) -> str:
    """Respaldo: guarda la derivación y devuelve su número (DER-0001…)."""
    if db.activa():
        try:
            with db.pool().connection() as conn:
                numero = conn.execute("INSERT INTO derivaciones (datos) VALUES (%s) RETURNING id",
                                      (Jsonb(caso),)).fetchone()["id"]
            return f"DER-{numero:04d}"
        except psycopg.Error:
            log.exception("No se pudo guardar la derivación en Postgres: queda en memoria")
    with _lock:
        numero = next(_numero)
        DERIVACIONES.append({"numero": f"DER-{numero:04d}", **caso})
    return f"DER-{numero:04d}"


def notificar_tecnico(caso: dict, simular_falla: bool = False) -> dict:
    """Pide a n8n (por A2A) que avise al técnico. Devuelve ticket y canal, o la derivación de respaldo."""
    url = os.environ.get("N8N_A2A_URL", "")
    try:
        if not url:
            raise a2a.ErrorA2A("N8N_A2A_URL no está configurada")
        texto = (f"Nuevo caso para soporte TI (prioridad {caso['prioridad']}, {caso['categoria']}): "
                 f"{caso['resumen']}")
        tarea = a2a.enviar(url, texto, caso, api_key=os.environ.get("N8N_API_KEY", ""),
                           timeout=0.001 if simular_falla else TIMEOUT_N8N)
        respuesta, datos = a2a.leer(tarea)
        if not datos.get("ticket"):
            raise a2a.ErrorA2A("n8n respondió sin número de ticket")
        log.info("n8n notificó al técnico: ticket %s", datos["ticket"])
        return {"ticket": datos["ticket"], "notificado": bool(datos.get("notificado", True)),
                "canal_aviso": datos.get("canal", "n8n"), "respuesta_n8n": respuesta, "tarea_a2a_n8n": tarea.get("id")}
    except a2a.ErrorA2A as e:
        log.warning("n8n no disponible (%s): derivación de respaldo", e)
        numero = registrar_derivacion(caso)
        return {"ticket": None, "notificado": False, "derivacion_local": numero,
                "canal_aviso": "registro local (n8n no disponible)", "error_n8n": str(e)}
