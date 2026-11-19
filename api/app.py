"""API de la mesa de ayuda TI: expone el agente principal (router + workers) por HTTP y Telegram.

Levantar (desde la raíz):  uvicorn api.app:app --reload --port 8000
Documentación interactiva:  http://localhost:8000/docs
"""
import hmac
import logging
import os
import threading
import time
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

import httpx
from dotenv import load_dotenv
from fastapi import Body, Depends, FastAPI, Header, HTTPException, Request
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from src.comun import registro  # noqa: E402

MODELO = os.environ.get("MODELO", "gemini-3.5-flash-lite")
MODELO_RESPALDO = os.environ.get("MODELO_RESPALDO", "gemini-3.1-flash-lite")
log = logging.getLogger("uvicorn.error")
LARGO_MAXIMO = 1000  # caracteres por mensaje: acota costo y abuso
# httpx registra cada URL en nivel INFO, y la de Telegram lleva el token: se silencia.
logging.getLogger("httpx").setLevel(logging.WARNING)

DESCRIPCION = """
API de la **mesa de ayuda TI** de la sede. Cada mensaje pasa por el **agente principal** (LangGraph + Gemini),
que primero decide el flujo (router) y luego hace el trabajo (worker):

| Ruta | Qué hace |
|---|---|
| `soporte` | Ciclo **ReAct** con el manual de Windows, Linux y macOS (**RAG**) y **delegación A2A** al agente evaluador, que decide si interviene un técnico y lo avisa por **n8n**. |
| `agenda` | Disponibilidad, reservas y cancelaciones de las salas R1, R2 y R3 por **MCP** (datos de prueba). |
| `generica` | Saludos, qué hace el chat y temas ajenos. |

Cada respuesta trae su `ejecucion_id`: el detalle del flujo (pasos, herramientas, modelo, parada y estado)
queda en `GET /ejecuciones/{id}`. La conversación se recuerda por `user_id` (Postgres).

**Acceso:** `/chat` y `/ejecuciones` exigen la cabecera `X-API-Key` (botón **Authorize** arriba a la derecha).
"""

TAGS = [
    {"name": "salud", "description": "Revisar que la API está arriba, qué modelos usa y dónde guarda la memoria."},
    {"name": "chat", "description": "Enviar un mensaje y obtener ruta, respuesta y trazabilidad."},
    {"name": "registro", "description": "Registro de ejecuciones: qué flujo se ejecutó y cómo terminó."},
]


# ---------- Modelos de entrada y salida ----------

class HealthResponse(BaseModel):
    ok: bool = Field(examples=[True])
    modelo: str = Field(description="Modelo principal.", examples=["gemini-3.5-flash-lite"])
    modelo_respaldo: str = Field(description="Modelo que responde si el principal falla.", examples=["gemini-3.1-flash-lite"])
    memoria: str = Field(description="Dónde se guardan las conversaciones: postgres o ram.", examples=["postgres"])
    evaluador: str = Field(description="URL del agente evaluador (A2A).", examples=["https://evaluador.onrender.com"])


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100,
                         description="Identificador del usuario. Mismo user_id = misma conversación y mismas reservas.",
                         examples=["docente-1"])
    texto: str = Field(min_length=1, max_length=LARGO_MAXIMO,
                       description=f"Mensaje del usuario (máximo {LARGO_MAXIMO} caracteres).",
                       examples=["El wifi de mi notebook Windows dice conectado pero no tengo internet"])
    simular_falla: Literal["modelo", "evaluador", "n8n", "manual"] | None = Field(
        default=None,
        description="Solo para la prueba de resiliencia: `modelo` (el modelo principal falla → respaldo), "
                    "`evaluador` (timeout A2A), `n8n` (el evaluador no logra avisar por n8n) o `manual` "
                    "(falla la búsqueda semántica → palabras clave).")


class ChatResponse(BaseModel):
    ejecucion_id: str = Field(description="Id del registro de esta ejecución (GET /ejecuciones/{id}).", examples=["EJ-3f9a1c2b7d"])
    ruta: Literal["soporte", "agenda", "generica"] = Field(examples=["soporte"])
    motivo: str = Field(description="Por qué el router eligió esa ruta.")
    respuesta: str = Field(description="Respuesta para el usuario.")
    herramientas: list[str] = Field(description="Herramientas usadas con sus argumentos.",
                                    examples=[["buscar_manual(consulta='wifi sin internet', sistema='windows')"]])
    fuentes: list[str] = Field(default_factory=list, description="Fragmentos del manual usados (RAG).")
    derivacion: dict | None = Field(default=None, description="Encargo y respuesta del agente evaluador (A2A).")
    parada: str = Field(description="Cómo terminó el ciclo: respuesta_final o limite_herramientas.")
    modelos: list[str] = Field(description="Modelos que respondieron (si aparece el de respaldo, hubo fallback).")
    estado: str = Field(description="ok, derivado, derivacion_fallida, bloqueado o limite.")


class ErrorResponse(BaseModel):
    detail: str = Field(examples=["El modelo no respondió. Intenta de nuevo en unos segundos. (EJ-3f9a1c2b7d)"])


# ---------- Acceso ----------

_api_key = APIKeyHeader(name="X-API-Key", auto_error=False, description="Valor de API_KEY del servidor.")


def verificar_api_key(clave: str | None = Depends(_api_key)) -> None:
    """Valida X-API-Key contra API_KEY (comparación en tiempo constante). Sin API_KEY configurada, nadie entra."""
    esperada = os.environ.get("API_KEY", "")
    if not esperada:
        log.error("API_KEY no está configurada: se rechaza todo")
        raise HTTPException(status_code=503, detail="El servicio no tiene configurado el acceso (API_KEY).")
    if not clave or not hmac.compare_digest(clave.encode(), esperada.encode()):
        log.warning("Acceso rechazado (X-API-Key %s)", "ausente" if not clave else "incorrecta")
        raise HTTPException(status_code=401, detail="Falta X-API-Key o no es válida.")


def chats_autorizados() -> set[str]:
    """chat_id de Telegram autorizados (TELEGRAM_ALLOWED_IDS, separados por coma)."""
    return {c.strip() for c in os.environ.get("TELEGRAM_ALLOWED_IDS", "").split(",") if c.strip()}


# ---------- Ejecución y registro ----------

def _estado_final(e: dict) -> str:
    derivacion = e.get("derivacion") or {}
    decision = derivacion.get("decision") or {}
    if e.get("bloqueado"):
        return "bloqueado"
    if derivacion.get("error"):
        return "derivacion_fallida"
    if decision.get("ticket") or decision.get("derivacion_local"):
        return "derivado"
    if e.get("parada") == "limite_herramientas":
        return "limite"
    return "ok"


def ejecutar(grafo, texto: str, *, thread_id: str, usuario: str, canal: str, simular_falla: str | None = None
             ) -> tuple[dict, dict]:
    """Corre el agente y registra la ejecución. Devuelve (estado del grafo, registro). Si falla, registra y relanza."""
    ejecucion = registro.nuevo_id()
    config = {"configurable": {"thread_id": thread_id, "usuario": usuario, "canal": canal,
                               "simular_falla": simular_falla}}
    inicio = time.monotonic()
    base = {"id": ejecucion, "servicio": "principal", "canal": canal, "usuario": usuario, "mensaje": texto[:200],
            "simular_falla": simular_falla}
    try:
        e = grafo.invoke({"mensaje": texto}, config)
    except Exception as error:
        registro.guardar({**base, "estado": "error", "error": type(error).__name__,
                          "duracion_ms": round((time.monotonic() - inicio) * 1000)})
        raise ErrorEjecucion(ejecucion) from error
    modelos = e.get("modelos") or []
    datos = {**base, "ruta": e["ruta"], "motivo": e["motivo"], "herramientas": e.get("herramientas") or [],
             "pasos": e.get("pasos") or [], "fuentes": e.get("fuentes") or [], "derivacion": e.get("derivacion"),
             "modelos": modelos, "fallback": any(MODELO_RESPALDO in m for m in modelos),
             "parada": e.get("parada", ""), "estado": _estado_final(e), "respuesta": e["respuesta"][:500],
             "duracion_ms": round((time.monotonic() - inicio) * 1000)}
    registro.guardar(datos)
    log.info("%s %s → ruta=%s estado=%s parada=%s herramientas=%s modelos=%s", ejecucion, canal, datos["ruta"],
             datos["estado"], datos["parada"], len(datos["herramientas"]), ",".join(modelos))
    return e, datos


class ErrorEjecucion(Exception):
    def __init__(self, ejecucion_id: str):
        super().__init__(ejecucion_id)
        self.ejecucion_id = ejecucion_id


# ---------- App ----------

@asynccontextmanager
async def lifespan(app: FastAPI):
    # El grafo se compila UNA sola vez, al arrancar la app (no en cada request ni al importar).
    from src.agenda_mcp.agenda import reiniciar_ejemplos
    from src.soporte.graph import compilar
    from src.soporte.memoria import crear_checkpointer

    checkpointer, app.state.memoria = crear_checkpointer()
    app.state.grafo = compilar(checkpointer)
    try:
        reiniciar_ejemplos()  # reservas de ejemplo con fechas relativas a hoy
    except Exception:
        log.exception("No se pudieron regenerar las reservas de ejemplo")
    log.info("Agente principal listo (modelo %s, respaldo %s, memoria en %s)", MODELO, MODELO_RESPALDO, app.state.memoria)
    yield
    if app.state.memoria == "postgres":
        from src.comun import db

        db.cerrar()


app = FastAPI(title="Mesa de ayuda TI · Agente principal", version="1.0.0", description=DESCRIPCION,
              openapi_tags=TAGS, lifespan=lifespan)


@app.get("/health", tags=["salud"], response_model=HealthResponse, summary="Estado de la API")
def health(request: Request) -> HealthResponse:
    return HealthResponse(ok=True, modelo=MODELO, modelo_respaldo=MODELO_RESPALDO, memoria=request.app.state.memoria,
                          evaluador=os.environ.get("EVALUADOR_URL", "") or "(sin configurar)")


@app.post(
    "/chat", tags=["chat"], response_model=ChatResponse, summary="Enviar un mensaje al agente principal",
    dependencies=[Depends(verificar_api_key)],
    responses={
        401: {"model": ErrorResponse, "description": "Falta la cabecera `X-API-Key` o no es válida."},
        422: {"description": "Body inválido: falta `user_id` o `texto`, vienen vacíos o el texto es demasiado largo."},
        502: {"model": ErrorResponse, "description": "Fallaron el modelo principal y el de respaldo."},
        503: {"model": ErrorResponse, "description": "El servidor no tiene `API_KEY` configurada."},
    },
)
def chat(pedido: ChatRequest, request: Request) -> ChatResponse:
    # Prefijo "api-": con la API key no se puede leer ni seguir una conversación de Telegram ("telegram-<chat_id>").
    usuario = f"api-{pedido.user_id}"
    try:
        e, datos = ejecutar(request.app.state.grafo, pedido.texto, thread_id=usuario, usuario=usuario, canal="api",
                            simular_falla=pedido.simular_falla)
    except ErrorEjecucion as error:
        # El detalle (stack trace) queda solo en el log del servidor, nunca en la respuesta.
        log.exception("Falló el agente para user_id=%s", pedido.user_id)
        raise HTTPException(status_code=502, detail=f"El modelo no respondió. Intenta de nuevo en unos segundos. "
                                                    f"({error.ejecucion_id})")
    return ChatResponse(ejecucion_id=datos["id"], ruta=datos["ruta"], motivo=datos["motivo"], respuesta=e["respuesta"],
                        herramientas=datos["herramientas"], fuentes=datos["fuentes"], derivacion=datos["derivacion"],
                        parada=datos["parada"], modelos=datos["modelos"], estado=datos["estado"])


@app.get("/ejecuciones", tags=["registro"], summary="Últimas ejecuciones", dependencies=[Depends(verificar_api_key)])
def ejecuciones(limite: int = 20) -> list[dict]:
    return registro.listar(max(1, min(limite, 100)))


@app.get("/ejecuciones/{ejecucion_id}", tags=["registro"], summary="Detalle de una ejecución",
         dependencies=[Depends(verificar_api_key)])
def ejecucion(ejecucion_id: str) -> dict:
    datos = registro.buscar(ejecucion_id)
    if datos is None:
        raise HTTPException(status_code=404, detail="No existe esa ejecución.")
    return datos


# ---------- Telegram (webhook directo, solo texto; la voz entra por n8n) ----------

def enviar_a_telegram(chat_id: int, texto: str) -> None:
    """Le contesta al usuario en Telegram (sendMessage de la Bot API)."""
    token = os.environ.get("TELEGRAM_TOKEN", "")
    try:
        r = httpx.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": texto},
                       timeout=15)
        r.raise_for_status()
    except httpx.HTTPError:
        # No se loguea la excepción completa: su mensaje incluye la URL con el token.
        log.error("No se pudo enviar el mensaje a Telegram (chat_id=%s)", chat_id)


NO_AUTORIZADO = ("No estás autorizado para usar este bot. Tu chat_id es {chat_id}: pídele al administrador que lo "
                 "agregue a TELEGRAM_ALLOWED_IDS.")
MUY_LARGO = f"Tu mensaje es muy largo. Escríbeme tu consulta en menos de {LARGO_MAXIMO} caracteres."
FALLA_MODELO = "Tuve un problema para responderte (el modelo no respondió). Intenta de nuevo en unos segundos."

_vistos: deque[int] = deque(maxlen=1000)  # últimos update_id atendidos
_vistos_lock = threading.Lock()


def ya_atendido(update_id: int | None) -> bool:
    """True si el update ya se atendió. Telegram reintenta el webhook si tardamos (ej. arranque en frío de
    Render), y sin esto se responde dos veces o se reserva dos veces la misma sala."""
    if update_id is None:
        return False
    with _vistos_lock:
        if update_id in _vistos:
            return True
        _vistos.append(update_id)
        return False


def atender_telegram(grafo, update: dict[str, Any], enviar=None) -> None:
    """Procesa un update de Telegram: autoriza el chat, pasa el texto por el agente y contesta.

    La usan el webhook (/telegram) y el modo local por polling (scripts/bot_local.py).
    """
    enviar = enviar or enviar_a_telegram
    if ya_atendido(update.get("update_id")):
        log.info("Update %s repetido: se ignora", update.get("update_id"))
        return
    mensaje = update.get("message") or {}
    texto = mensaje.get("text")
    chat_id = (mensaje.get("chat") or {}).get("id")
    if not texto or chat_id is None:
        return  # stickers, fotos, voz (la atiende n8n), ediciones, etc.

    if str(chat_id) not in chats_autorizados():
        log.warning("Telegram chat_id=%s rechazado (no está en TELEGRAM_ALLOWED_IDS)", chat_id)
        enviar(chat_id, NO_AUTORIZADO.format(chat_id=chat_id))
        return
    if texto.strip() == "/start":
        texto = "hola"
    if len(texto) > LARGO_MAXIMO:
        enviar(chat_id, MUY_LARGO)
        return

    usuario = f"telegram-{chat_id}"
    try:
        e, _ = ejecutar(grafo, texto, thread_id=usuario, usuario=usuario, canal="telegram")
        respuesta = e["respuesta"]
    except ErrorEjecucion:
        log.exception("Falló el agente para el chat de Telegram %s", chat_id)
        respuesta = FALLA_MODELO
    enviar(chat_id, respuesta[:4000])  # Telegram acepta hasta 4096 caracteres por mensaje


@app.post("/telegram", include_in_schema=False)
def telegram(request: Request, update: dict[str, Any] = Body(default_factory=dict),
             secreto: str | None = Header(default=None, alias="X-Telegram-Bot-Api-Secret-Token")) -> dict:
    # Solo Telegram conoce el secreto (se lo dimos en setWebhook): si no coincide, no viene de Telegram.
    esperado = os.environ.get("TELEGRAM_SECRET", "")
    if not esperado or not secreto or not hmac.compare_digest(secreto.encode(), esperado.encode()):
        log.warning("Webhook /telegram rechazado: secreto ausente o incorrecto")
        raise HTTPException(status_code=403, detail="Secreto de Telegram inválido.")
    atender_telegram(request.app.state.grafo, update, enviar_a_telegram)
    # 200 siempre (salvo secreto inválido): si no, Telegram reintenta el mismo update.
    return {"ok": True}
