"""Herramientas del agente principal.

- Soporte técnico: `buscar_manual` (RAG sobre los manuales) y `derivar_a_humano` (delegación A2A al agente
  evaluador, que decide si interviene un técnico y, si corresponde, lo avisa por n8n).
- Agenda de salas: se llaman por MCP al servidor src/agenda_mcp/server.py (subproceso stdio).

El usuario (dueño de las reservas y quien pide la derivación) sale de la configuración de la ejecución, que arma
el canal autenticado (API o Telegram). El modelo nunca lo elige: así no puede actuar a nombre de otra persona.
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path

from langchain.tools import ToolRuntime
from langchain_core.tools import tool
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from src.comun import a2a
from src.soporte import rag

log = logging.getLogger("uvicorn.error")
RAIZ = Path(__file__).resolve().parents[2]
TIMEOUT_A2A = float(os.environ.get("A2A_TIMEOUT", "75"))  # Render gratis tarda ~50 s en despertar
ESPERA_DESPERTAR = float(os.environ.get("A2A_ESPERA_DESPERTAR", "60"))  # reintentos si responde 502/503/504
TIMEOUT_MCP = 25
SEDE = (Path(__file__).resolve().parent / "datos" / "sede.md").read_text(encoding="utf-8")


def _conf(runtime: ToolRuntime) -> dict:
    return (runtime.config or {}).get("configurable", {})


# ---------- Soporte técnico ----------

@tool
def buscar_manual(consulta: str, sistema: str, runtime: ToolRuntime) -> dict:
    """Busca en los manuales de soporte (Windows, Linux, macOS) los fragmentos más relevantes para el problema.
    consulta: el problema con las palabras del usuario (ej. "wifi conectado sin internet").
    sistema: "windows", "linux" o "mac" ("" si no se sabe).
    Devuelve fragmentos con su fuente (archivo › ID — título) y el modo de búsqueda usado."""
    return rag.buscar(consulta, sistema, k=3, forzar_falla=_conf(runtime).get("simular_falla") == "manual")


@tool
def derivar_a_humano(resumen: str, sistema: str, pasos_intentados: str, runtime: ToolRuntime) -> dict:
    """Encarga por A2A al agente EVALUADOR que decida si el caso necesita un técnico humano. Si lo necesita,
    el evaluador avisa al técnico y devuelve el número de ticket.
    resumen: el problema en una o dos frases. sistema: windows, linux, mac u otro.
    pasos_intentados: lo que el usuario ya probó (o "ninguno")."""
    conf = _conf(runtime)
    url = os.environ.get("EVALUADOR_URL", "").rstrip("/")
    if not url:
        return {"error": "El evaluador no está configurado (EVALUADOR_URL). No se derivó el caso.",
                "derivacion": "no_realizada"}
    encargo = {"usuario": conf.get("usuario", "desconocido"), "canal": conf.get("canal", "api"),
               "resumen": resumen, "sistema": sistema, "pasos_intentados": pasos_intentados}
    if conf.get("simular_falla") == "n8n":
        encargo["simular_falla"] = "n8n"  # el evaluador provoca la falla de su llamada a n8n
    # Falla provocada para la demostración de resiliencia: el plazo es tan corto que la llamada real expira.
    simulada = conf.get("simular_falla") == "evaluador"
    timeout = 0.001 if simulada else TIMEOUT_A2A
    try:
        tarea = a2a.enviar(f"{url}/a2a", f"Evalúa si este caso de soporte requiere un técnico humano: {resumen}",
                           encargo, api_key=os.environ.get("EVALUADOR_API_KEY", ""), timeout=timeout,
                           context_id=conf.get("thread_id"), espera_despertar=0 if simulada else ESPERA_DESPERTAR)
    except a2a.ErrorA2A as e:
        log.warning("A2A evaluador falló: %s", e)
        return {"error": f"El agente evaluador no respondió ({e}). El caso NO quedó derivado y no hay ticket.",
                "derivacion": "no_realizada", "especialista": "evaluador-soporte", "encargo": encargo}
    texto, datos = a2a.leer(tarea)
    return {"especialista": "evaluador-soporte", "tarea_a2a": tarea.get("id"), "encargo": encargo,
            "respuesta_especialista": texto, "decision": datos}


# ---------- Agenda (por MCP) ----------

async def _mcp(nombre: str, argumentos: dict) -> dict:
    # env completo: por defecto el SDK solo pasa variables "seguras" y el servidor necesita DATABASE_URL.
    parametros = StdioServerParameters(command=sys.executable, args=["-m", "src.agenda_mcp.server"],
                                       cwd=str(RAIZ), env=dict(os.environ))
    async with stdio_client(parametros) as (lectura, escritura):
        async with ClientSession(lectura, escritura) as sesion:
            await sesion.initialize()
            resultado = await sesion.call_tool(nombre, argumentos, read_timeout_seconds=TIMEOUT_MCP)
    texto = "".join(getattr(c, "text", "") for c in resultado.content)
    if resultado.is_error:
        return {"error": f"La agenda devolvió un error: {texto[:200]}"}
    return json.loads(texto)


def llamar_agenda(nombre: str, argumentos: dict) -> dict:
    """Llama una herramienta del servidor MCP de la agenda. Nunca lanza: si falla, devuelve un error claro."""
    try:
        resultado = asyncio.run(asyncio.wait_for(_mcp(nombre, argumentos), TIMEOUT_MCP + 5))
    except Exception:  # noqa: BLE001
        log.exception("MCP agenda: falló %s", nombre)
        return {"error": "La agenda no está disponible en este momento. No inventes horarios ni reservas; "
                         "pide al usuario que intente más tarde."}
    log.info("MCP agenda → %s(%s)", nombre, ", ".join(f"{k}={v!r}" for k, v in argumentos.items() if k != "usuario"))
    return resultado


@tool
def listar_salas() -> dict:
    """Salas de la sede (capacidad y equipamiento), horario y reglas de reserva."""
    return llamar_agenda("listar_salas", {})


@tool
def ver_disponibilidad(fecha: str, sala: str = "") -> dict:
    """Bloques ocupados y libres de un día. fecha: AAAA-MM-DD. sala: R1, R2 o R3 ("" = todas)."""
    return llamar_agenda("ver_disponibilidad", {"fecha": fecha, "sala": sala})


@tool
def reservar_sala(sala: str, fecha: str, inicio: str, fin: str, motivo: str, runtime: ToolRuntime) -> dict:
    """Reserva una sala a nombre del usuario actual. fecha AAAA-MM-DD, inicio y fin HH:MM, motivo breve.
    Llamar SOLO cuando el usuario confirmó sala, fecha, horario y motivo."""
    return llamar_agenda("reservar_sala", {"sala": sala, "fecha": fecha, "inicio": inicio, "fin": fin,
                                           "motivo": motivo, "usuario": _conf(runtime).get("usuario", "")})


@tool
def mis_reservas(runtime: ToolRuntime) -> dict:
    """Reservas futuras del usuario actual (código, sala, fecha y horario)."""
    return llamar_agenda("mis_reservas", {"usuario": _conf(runtime).get("usuario", "")})


@tool
def cancelar_reserva(codigo: str, runtime: ToolRuntime) -> dict:
    """Cancela una reserva por su código (ej. RES-0101). Solo se pueden cancelar las reservas propias."""
    return llamar_agenda("cancelar_reserva", {"codigo": codigo, "usuario": _conf(runtime).get("usuario", "")})


TOOLS_SOPORTE = [buscar_manual, derivar_a_humano]
TOOLS_AGENDA = [listar_salas, ver_disponibilidad, reservar_sala, mis_reservas, cancelar_reserva]
