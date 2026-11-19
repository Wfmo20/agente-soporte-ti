"""Servicio A2A del agente EVALUADOR (segundo servicio de Render).

Levantar (desde la raíz):  uvicorn api.evaluador_app:app --reload --port 8001

- GET  /.well-known/agent-card.json   tarjeta del agente (pública, como exige A2A)
- POST /a2a                            JSON-RPC `message/send` (cabecera X-API-Key = EVALUADOR_API_KEY)
- GET  /tareas                         últimas tareas atendidas: encargo, decisión y aviso (X-API-Key)
"""
import hmac
import logging
import os
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import Body, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from src.comun import a2a, registro  # noqa: E402

log = logging.getLogger("uvicorn.error")
VERSION = "1.0.0"
HABILIDADES = [{
    "id": "evaluar_derivacion",
    "name": "Evaluar si un caso de soporte requiere un técnico",
    "description": "Recibe un caso (resumen, sistema, pasos intentados) y decide si interviene un técnico, con "
                   "prioridad y categoría. Si corresponde, avisa al técnico vía n8n y devuelve el ticket.",
    "tags": ["soporte-ti", "triage", "derivacion"],
    "examples": ["El notebook no enciende después de que se le cayó café encima",
                 "Necesito que me restablezcan la contraseña de la cuenta institucional"],
}]

app = FastAPI(title="Evaluador de soporte TI (A2A)", version=VERSION,
              description="Agente especialista: decide si un caso de soporte necesita un técnico humano.")


def _verificar(clave: str | None) -> None:
    esperada = os.environ.get("EVALUADOR_API_KEY", "")
    if not esperada:
        raise HTTPException(status_code=503, detail="El servicio no tiene configurado el acceso (EVALUADOR_API_KEY).")
    if not clave or not hmac.compare_digest(clave.encode(), esperada.encode()):
        log.warning("Evaluador: acceso rechazado (X-API-Key %s)", "ausente" if not clave else "incorrecta")
        raise HTTPException(status_code=401, detail="Falta X-API-Key o no es válida.")


def _grafo(request: Request):
    """El grafo se importa al primer uso (las pruebas lo reemplazan en app.state.grafo)."""
    if getattr(request.app.state, "grafo", None) is None:
        from src.evaluador.graph import graph

        request.app.state.grafo = graph
    return request.app.state.grafo


@app.get("/health", tags=["salud"])
def health() -> dict:
    return {"ok": True, "agente": "evaluador-soporte", "version": VERSION}


@app.get("/.well-known/agent-card.json", tags=["a2a"])
def tarjeta(request: Request) -> dict:
    base = os.environ.get("PUBLIC_URL", "").rstrip("/") or str(request.base_url).rstrip("/")
    return a2a.tarjeta(nombre="evaluador-soporte", descripcion=app.description, url=f"{base}/a2a",
                       version=VERSION, habilidades=HABILIDADES)


def _resumen(resultado: dict) -> str:
    ev, notif = resultado["evaluacion"], resultado.get("notificacion")
    if not ev["requiere_humano"]:
        return f"No requiere técnico (prioridad {ev['prioridad']}): {ev['motivo']} {ev['recomendacion']}"
    if notif and notif.get("ticket"):
        aviso = f"Técnico avisado por {notif['canal_aviso']}. Ticket {notif['ticket']}."
    else:
        aviso = (f"No se pudo avisar al técnico en línea; la derivación quedó registrada como "
                 f"{notif['derivacion_local']} para revisión de soporte TI.") if notif else ""
    return f"Requiere técnico (prioridad {ev['prioridad']}, {ev['categoria']}): {ev['motivo']} {aviso}"


@app.post("/a2a", tags=["a2a"])
def a2a_endpoint(request: Request, cuerpo: dict[str, Any] = Body(default_factory=dict),
                 x_api_key: str | None = Header(default=None)):
    _verificar(x_api_key)
    id_ = cuerpo.get("id")
    if cuerpo.get("jsonrpc") != "2.0" or cuerpo.get("method") != "message/send":
        return JSONResponse(a2a.error_rpc(id_, -32601, "Método no soportado: usa message/send."))
    mensaje = (cuerpo.get("params") or {}).get("message") or {}
    partes = mensaje.get("parts") or []
    texto = "\n".join(p.get("text", "") for p in partes if p.get("kind") == "text").strip()
    datos = next((p["data"] for p in partes if p.get("kind") == "data" and isinstance(p.get("data"), dict)), {})
    if not texto and not datos:
        return JSONResponse(a2a.error_rpc(id_, -32602, "El mensaje no trae texto ni datos."))

    inicio, ejecucion = time.monotonic(), registro.nuevo_id().replace("EJ-", "EV-")
    try:
        resultado = _grafo(request).invoke({"texto": texto, "encargo": datos})
    except Exception:
        log.exception("Evaluador: falló el grafo")
        registro.guardar({"id": ejecucion, "servicio": "evaluador", "estado": "error", "encargo": datos})
        return JSONResponse(a2a.tarea_respuesta(id_, mensaje, estado="failed", texto="El evaluador no pudo procesar el caso."))
    ev, notif = resultado["evaluacion"], resultado.get("notificacion")
    salida = {**{k: ev[k] for k in ("requiere_humano", "prioridad", "categoria", "motivo", "recomendacion")},
              "modo_evaluacion": ev.get("modo"), "ticket": (notif or {}).get("ticket"),
              "notificado": (notif or {}).get("notificado", False), "canal_aviso": (notif or {}).get("canal_aviso"),
              "derivacion_local": (notif or {}).get("derivacion_local"), "ejecucion_evaluador": ejecucion}
    registro.guardar({"id": ejecucion, "servicio": "evaluador", "estado": "ok", "encargo": datos,
                      "decision": salida, "modelo": resultado.get("modelo"), "n8n": notif,
                      "duracion_ms": round((time.monotonic() - inicio) * 1000)})
    log.info("Evaluador %s → requiere_humano=%s prioridad=%s ticket=%s", ejecucion, ev["requiere_humano"],
             ev["prioridad"], salida["ticket"] or salida["derivacion_local"])
    return a2a.tarea_respuesta(id_, mensaje, estado="completed", texto=_resumen(resultado), datos=salida,
                               nombre_artefacto="evaluacion")


@app.get("/tareas", tags=["registro"])
def tareas(limite: int = 20, x_api_key: str | None = Header(default=None)) -> list[dict]:
    _verificar(x_api_key)
    return [e for e in registro.listar(max(1, min(limite, 100)) * 3) if e.get("servicio") == "evaluador"][:limite]
