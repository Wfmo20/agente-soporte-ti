"""Agente evaluador (especialista A2A): decide si un caso de soporte necesita un técnico humano.

    evaluar ─┬─ requiere humano → notificar (A2A a n8n: aviso al técnico + ticket; respaldo: DER-… local)
             └─ no requiere     → fin

Lo expone api/evaluador_app.py por A2A (POST /a2a, message/send).
"""
import logging
import os
from pathlib import Path
from typing import Literal, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from src.evaluador import prompts, tools

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

MODELO = os.environ.get("MODELO", "gemini-3.5-flash-lite")
MODELO_RESPALDO = os.environ.get("MODELO_RESPALDO", "gemini-3.1-flash-lite")
log = logging.getLogger("uvicorn.error")


class Evaluacion(BaseModel):
    requiere_humano: bool = Field(description="True si debe intervenir un técnico.")
    prioridad: Literal["baja", "media", "alta", "critica"]
    categoria: Literal["hardware", "cuenta_acceso", "red", "software", "seguridad", "sala_clases", "otro"]
    motivo: str = Field(description="Una frase: por qué esa decisión.")
    recomendacion: str = Field(description="Qué hacer mientras tanto (1-2 frases).")


class Estado(TypedDict, total=False):
    texto: str  # texto del encargo A2A
    encargo: dict  # datos del encargo (usuario, canal, resumen, sistema, pasos_intentados)
    evaluacion: dict
    notificacion: dict | None
    modelo: str


_cache: dict = {}


def _modelo(nombre: str) -> ChatGoogleGenerativeAI:
    if nombre not in _cache:
        _cache[nombre] = ChatGoogleGenerativeAI(model=nombre, temperature=0, timeout=40, max_retries=1)
    return _cache[nombre]


def evaluar(estado: Estado) -> dict:
    encargo = estado.get("encargo") or {}
    caso = "\n".join(f"{k}: {v}" for k, v in encargo.items() if k not in {"simular_falla"}) or estado.get("texto", "")
    entrada = [SystemMessage(prompts.EVALUAR), HumanMessage(f"Encargo recibido:\n{estado.get('texto', '')}\n\n{caso}")]
    for nombre in (MODELO, MODELO_RESPALDO):
        try:
            evaluacion = _modelo(nombre).with_structured_output(Evaluacion).invoke(entrada)
            return {"evaluacion": {**evaluacion.model_dump(), "modo": "modelo"}, "modelo": nombre}
        except Exception as e:  # noqa: BLE001
            log.warning("Evaluador: el modelo %s falló (%s)", nombre, type(e).__name__)
    # Ruta de respaldo: sin modelo no se puede evaluar; por precaución el caso se deriva (nunca se pierde).
    return {"modelo": "ninguno", "evaluacion": {
        "requiere_humano": True, "prioridad": "media", "categoria": "otro", "modo": "respaldo_reglas",
        "motivo": "La evaluación automática no está disponible; se deriva por precaución.",
        "recomendacion": "Un técnico revisará el caso."}}


def notificar(estado: Estado) -> dict:
    encargo, ev = estado.get("encargo") or {}, estado["evaluacion"]
    caso = {"usuario": encargo.get("usuario", "desconocido"), "canal": encargo.get("canal", ""),
            "resumen": encargo.get("resumen") or estado.get("texto", ""), "sistema": encargo.get("sistema", ""),
            "pasos_intentados": encargo.get("pasos_intentados", ""), "prioridad": ev["prioridad"],
            "categoria": ev["categoria"], "motivo": ev["motivo"]}
    return {"notificacion": tools.notificar_tecnico(caso, simular_falla=encargo.get("simular_falla") == "n8n")}


def elegir(estado: Estado) -> str:
    return "notificar" if estado["evaluacion"]["requiere_humano"] else END


constructor = StateGraph(Estado)
constructor.add_node("evaluar", evaluar)
constructor.add_node("notificar", notificar)
constructor.add_edge(START, "evaluar")
constructor.add_conditional_edges("evaluar", elegir, ["notificar", END])
constructor.add_edge("notificar", END)
graph = constructor.compile()
