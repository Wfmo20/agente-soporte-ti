"""A2A (Agent2Agent) mínimo sobre JSON-RPC, el mismo formato del taller A2A del curso:

- El agente especialista publica su tarjeta en GET /.well-known/agent-card.json.
- Recibe encargos en POST /a2a con el método `message/send` y responde una Task con `status.state`
  ("completed" o "failed") y artefactos con partes `text` y `data`.

Aquí están el cliente (lo usa quien delega) y las piezas para armar las respuestas del servidor.
"""
import time
import uuid
from datetime import datetime, timezone

import httpx

PROTOCOLO = "0.3.0"


class ErrorA2A(Exception):
    """El especialista no respondió, respondió un error JSON-RPC o la tarea terminó en failed."""


# ---------- Cliente ----------

def mensaje(texto: str, datos: dict | None = None, context_id: str | None = None) -> dict:
    partes = [{"kind": "text", "text": texto}]
    if datos:
        partes.append({"kind": "data", "data": datos})
    return {"role": "user", "messageId": uuid.uuid4().hex, "contextId": context_id or str(uuid.uuid4()),
            "kind": "message", "parts": partes}


# Render gratis responde 502/503/504 mientras el servicio dormido despierta: esos códigos se reintentan.
DESPERTANDO = {502, 503, 504}


def enviar(url: str, texto: str, datos: dict | None = None, *, api_key: str = "", timeout: float = 60,
           context_id: str | None = None, espera_despertar: float = 0) -> dict:
    """Envía un encargo (message/send) y devuelve la Task. Solo reintenta mientras el especialista despierta
    (502/503/504 o sin conexión, hasta `espera_despertar` segundos); el resto lo decide quien llama."""
    cuerpo = {"jsonrpc": "2.0", "id": uuid.uuid4().hex, "method": "message/send",
              "params": {"message": mensaje(texto, datos, context_id)}}
    cabeceras = {"X-API-Key": api_key} if api_key else {}
    limite = time.monotonic() + espera_despertar
    while True:
        try:
            r = httpx.post(url, json=cuerpo, headers=cabeceras, timeout=timeout)
        except httpx.TimeoutException as e:
            raise ErrorA2A(f"timeout: el especialista no respondió en {timeout:g} s") from e
        except httpx.HTTPError as e:
            if time.monotonic() < limite:
                time.sleep(5)
                continue
            raise ErrorA2A(f"no se pudo conectar ({type(e).__name__})") from e
        if r.status_code in DESPERTANDO and time.monotonic() < limite:
            time.sleep(5)
            continue
        break
    if r.status_code != 200:
        raise ErrorA2A(f"HTTP {r.status_code}")
    try:
        respuesta = r.json()
    except ValueError as e:
        raise ErrorA2A("la respuesta no es JSON") from e
    if "error" in respuesta:
        raise ErrorA2A(f"error JSON-RPC {respuesta['error'].get('code')}: {respuesta['error'].get('message')}")
    tarea = respuesta.get("result") or {}
    estado = (tarea.get("status") or {}).get("state")
    if estado != "completed":
        raise ErrorA2A(f"la tarea terminó en estado {estado!r}")
    return tarea


def leer(tarea: dict) -> tuple[str, dict]:
    """(texto, datos) de los artefactos de una Task (o del mensaje de estado si no trae artefactos)."""
    partes = [p for a in tarea.get("artifacts") or [] for p in a.get("parts", [])]
    partes = partes or ((tarea.get("status") or {}).get("message") or {}).get("parts", [])
    texto = "\n".join(p["text"] for p in partes if p.get("kind") == "text")
    datos: dict = {}
    for p in partes:
        if p.get("kind") == "data" and isinstance(p.get("data"), dict):
            datos.update(p["data"])
    return texto, datos


# ---------- Servidor ----------

def tarjeta(*, nombre: str, descripcion: str, url: str, version: str, habilidades: list[dict]) -> dict:
    """Agent card (A2A 0.3) con autenticación por cabecera X-API-Key."""
    return {
        "protocolVersion": PROTOCOLO, "name": nombre, "description": descripcion, "url": url,
        "preferredTransport": "JSONRPC", "version": version,
        "capabilities": {"streaming": False, "pushNotifications": False},
        "defaultInputModes": ["text/plain", "application/json"],
        "defaultOutputModes": ["text/plain", "application/json"],
        "skills": habilidades,
        "securitySchemes": {"apiKey": {"type": "apiKey", "in": "header", "name": "X-API-Key"}},
        "security": [{"apiKey": []}],
    }


def error_rpc(id_, codigo: int, mensaje_: str) -> dict:
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": codigo, "message": mensaje_}}


def tarea_respuesta(id_, mensaje_entrada: dict, *, estado: str, texto: str, datos: dict | None = None,
                    nombre_artefacto: str = "resultado") -> dict:
    """Respuesta JSON-RPC con la Task terminada (estado "completed" o "failed")."""
    partes = [{"kind": "text", "text": texto}] + ([{"kind": "data", "data": datos}] if datos else [])
    tarea = {
        "kind": "task", "id": uuid.uuid4().hex, "contextId": mensaje_entrada.get("contextId") or str(uuid.uuid4()),
        "status": {"state": estado, "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "artifacts": [{"artifactId": uuid.uuid4().hex, "name": nombre_artefacto, "parts": partes}],
        "history": [mensaje_entrada],
    }
    return {"jsonrpc": "2.0", "id": id_, "result": tarea}
