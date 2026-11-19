"""Agente principal de la mesa de ayuda TI: el mismo grafo enruta (router) y ejecuta el trabajo (workers).

    router ─┬─ soporte  → agente_soporte  (ReAct: manual RAG + derivación A2A al evaluador)
            ├─ agenda   → agente_agenda   (herramientas de la agenda de salas por MCP)
            └─ generica → respuesta_generica

Resiliencia: cada llamada al modelo tiene un modelo de respaldo (MODELO_RESPALDO). El agente ReAct se detiene
cuando responde sin pedir herramientas o al llegar a MAX_HERRAMIENTAS llamadas.
"""
import json
import logging
import os
from pathlib import Path
from typing import Annotated, Literal, TypedDict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import ModelFallbackMiddleware, ToolCallLimitMiddleware
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

from src.agenda_mcp.agenda import DIAS, ahora
from src.soporte import prompts, tools

# Solo el .env de la raíz del proyecto (sin buscar en carpetas superiores).
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

MODELO = os.environ.get("MODELO", "gemini-3.5-flash-lite")
MODELO_RESPALDO = os.environ.get("MODELO_RESPALDO", "gemini-3.1-flash-lite")
MODELO_FALLA = "modelo-inexistente-falla-simulada"  # simular_falla="modelo": el primario falla de verdad
HISTORIAL_MAX = 12  # mensajes del historial que ven el router y los agentes
MAX_HERRAMIENTAS = 4  # condición de parada del ciclo ReAct (llamadas a herramientas por mensaje)
log = logging.getLogger("uvicorn.error")


class Decision(BaseModel):
    ruta: Literal["soporte", "agenda", "generica"] = Field(description="Qué flujo atiende el mensaje.")
    motivo: str = Field(description="Una frase: por qué esa ruta.")


class Estado(TypedDict, total=False):
    mensaje: str
    ruta: str
    motivo: str
    respuesta: str
    herramientas: list[str]  # llamadas hechas, con argumentos (trazabilidad)
    pasos: list[dict]  # ciclo ReAct: acción → observación → … → respuesta
    modelos: list[str]  # modelos que respondieron (si aparece el de respaldo, hubo fallback)
    parada: str  # respuesta_final | limite_herramientas
    fuentes: list[str]  # fragmentos del manual usados
    derivacion: dict | None  # resultado de la delegación A2A al evaluador
    bloqueado: bool  # una herramienta bloqueó una acción no autorizada
    messages: Annotated[list[AnyMessage], add_messages]


_cache: dict = {}


def _modelo(nombre: str) -> ChatGoogleGenerativeAI:
    """Los modelos se crean al primer uso, así --diagrama funciona sin GOOGLE_API_KEY."""
    if nombre not in _cache:
        _cache[nombre] = ChatGoogleGenerativeAI(model=nombre, temperature=0, timeout=40, max_retries=1)
    return _cache[nombre]


def _conf(config: RunnableConfig) -> dict:
    return (config or {}).get("configurable", {})


def _nombre_primario(config: RunnableConfig) -> str:
    return MODELO_FALLA if _conf(config).get("simular_falla") == "modelo" else MODELO


def _con_respaldo(config: RunnableConfig, llamar):
    """Ejecuta `llamar(modelo)` con el modelo principal y, si falla, una sola vez con el de respaldo.
    Devuelve (resultado, nombre del modelo que respondió). Si los dos fallan, la excepción sube (mensaje claro)."""
    primario = _nombre_primario(config)
    try:
        return llamar(_modelo(primario)), primario
    except Exception as e:  # noqa: BLE001
        log.warning("Modelo %s falló (%s): se usa el de respaldo %s", primario, type(e).__name__, MODELO_RESPALDO)
        return llamar(_modelo(MODELO_RESPALDO)), MODELO_RESPALDO


def _agente(nombre: str, prompt: str, herramientas: list, config: RunnableConfig):
    primario = _nombre_primario(config)
    clave = (nombre, primario, prompt)
    if clave not in _cache:
        _cache[clave] = create_agent(
            _modelo(primario), herramientas, system_prompt=prompt, name=nombre,
            middleware=[ModelFallbackMiddleware(_modelo(MODELO_RESPALDO)),
                        ToolCallLimitMiddleware(run_limit=MAX_HERRAMIENTAS, exit_behavior="end")])
    return _cache[clave]


def _json(texto) -> dict:
    try:
        datos = json.loads(texto) if isinstance(texto, str) else texto
        return datos if isinstance(datos, dict) else {}
    except ValueError:
        return {}


# ---------- Nodos ----------

def router(estado: Estado, config: RunnableConfig) -> dict:
    historial = estado.get("messages", [])[-HISTORIAL_MAX:]
    # "ruta" viene del checkpoint: es la del mensaje anterior. Ayuda con respuestas cortas ("sí", "la R2").
    sistema = prompts.ROUTER + (prompts.RUTA_ANTERIOR.format(ruta=estado["ruta"]) if estado.get("ruta") else "")
    entrada = [SystemMessage(sistema), *historial, HumanMessage(estado["mensaje"])]
    decision, modelo = _con_respaldo(config, lambda m: m.with_structured_output(Decision).invoke(entrada))
    return {"ruta": decision.ruta, "motivo": decision.motivo, "modelos": [modelo], "herramientas": [], "pasos": [],
            "fuentes": [], "derivacion": None, "bloqueado": False, "parada": "",
            "messages": [HumanMessage(estado["mensaje"])]}


def _atender(estado: Estado, config: RunnableConfig, nombre: str, prompt: str, herramientas: list) -> dict:
    """Corre el agente ReAct, arma la traza (pasos) y guarda en la memoria solo la respuesta final."""
    entrada = estado["messages"][-HISTORIAL_MAX:]
    try:
        resultado = _agente(nombre, prompt, herramientas, config).invoke(
            {"messages": entrada}, {**config, "recursion_limit": 5 * MAX_HERRAMIENTAS + 10})  # red de seguridad
        mensajes = resultado["messages"][len(entrada):]
    except GraphRecursionError:
        mensajes = [AIMessage(prompts.LIMITE_PASOS)]

    pasos, usadas, fuentes, modelos = [], [], [], []
    derivacion, bloqueado, llamadas = None, False, {}
    for m in mensajes:
        if isinstance(m, AIMessage):
            if m.response_metadata.get("model_name"):
                modelos.append(m.response_metadata["model_name"])
            for llamada in m.tool_calls:
                llamadas[llamada["id"]] = llamada["name"]
                args = ", ".join(f"{k}={v!r}" for k, v in llamada["args"].items())
                usadas.append(f"{llamada['name']}({args})")
                pasos.append({"tipo": "accion", "herramienta": llamada["name"], "args": llamada["args"]})
        elif isinstance(m, ToolMessage):
            datos = _json(m.content)
            herramienta = llamadas.get(m.tool_call_id, m.name)
            pasos.append({"tipo": "observacion", "herramienta": herramienta, "resultado": str(m.content)[:400]})
            bloqueado = bloqueado or bool(datos.get("bloqueado"))
            if herramienta == "buscar_manual":
                fuentes += [f["fuente"] for f in datos.get("fragmentos", [])]
            if herramienta == "derivar_a_humano":
                derivacion = datos
    for u in usadas:
        log.info("%s → %s", nombre, u)

    final = mensajes[-1] if mensajes else None
    # ToolCallLimitMiddleware (exit_behavior="end") cierra con "Tool call limit reached: …".
    limite = final is not None and (isinstance(final, ToolMessage) or final.text.startswith("Tool call limit")
                                    or final.text == prompts.LIMITE_PASOS)
    if limite:
        texto, parada = prompts.LIMITE_PASOS, "limite_herramientas"
    else:
        texto, parada = (final.text.strip() if final is not None else "") or prompts.SIN_RESPUESTA, "respuesta_final"
    pasos.append({"tipo": "respuesta", "parada": parada})
    return {"respuesta": texto, "herramientas": usadas, "pasos": pasos, "parada": parada, "fuentes": fuentes,
            "derivacion": derivacion, "bloqueado": bloqueado, "modelos": estado.get("modelos", []) + modelos,
            "messages": [AIMessage(texto)]}


def agente_soporte(estado: Estado, config: RunnableConfig) -> dict:
    return _atender(estado, config, "agente_soporte", prompts.AGENTE_SOPORTE, tools.TOOLS_SOPORTE)


def agente_agenda(estado: Estado, config: RunnableConfig) -> dict:
    momento = ahora()
    hoy = f"{DIAS[momento.weekday()]} {momento.date().isoformat()}, {momento.strftime('%H:%M')}"
    return _atender(estado, config, "agente_agenda", prompts.AGENTE_AGENDA.format(hoy=hoy), tools.TOOLS_AGENDA)


def respuesta_generica(estado: Estado, config: RunnableConfig) -> dict:
    entrada = [SystemMessage(prompts.RESPUESTA_GENERICA.format(sede=tools.SEDE)), *estado["messages"][-HISTORIAL_MAX:]]
    mensaje, modelo = _con_respaldo(config, lambda m: m.invoke(entrada))
    texto = mensaje.text.strip() or "¡Hola! Te ayudo con problemas de Windows, Linux y Mac, y con la reserva de salas."
    return {"respuesta": texto, "herramientas": [], "pasos": [{"tipo": "respuesta", "parada": "respuesta_final"}],
            "parada": "respuesta_final", "modelos": estado.get("modelos", []) + [modelo],
            "messages": [AIMessage(texto)]}


DESTINOS = {
    "soporte": "agente_soporte",
    "agenda": "agente_agenda",
    "generica": "respuesta_generica",
}


def elegir_destino(estado: Estado) -> str:
    return DESTINOS[estado["ruta"]]


constructor = StateGraph(Estado)
constructor.add_node("router", router)
constructor.add_node("agente_soporte", agente_soporte)
constructor.add_node("agente_agenda", agente_agenda)
constructor.add_node("respuesta_generica", respuesta_generica)
constructor.add_edge(START, "router")
constructor.add_conditional_edges("router", elegir_destino, list(DESTINOS.values()))
for nodo in DESTINOS.values():
    constructor.add_edge(nodo, END)


def compilar(checkpointer=None):
    """Compila el grafo. La API lo hace al arrancar (lifespan) con el checkpointer de memoria.py."""
    return constructor.compile(checkpointer=checkpointer or MemorySaver())


def __getattr__(nombre: str):
    """`graph` (main.py, scripts y pruebas) se compila recién cuando se pide, no al importar el módulo."""
    if nombre == "graph":
        if "graph" not in _cache:
            from src.soporte.memoria import crear_checkpointer

            _cache["graph"] = compilar(crear_checkpointer()[0])
        return _cache["graph"]
    raise AttributeError(nombre)
