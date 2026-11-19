"""Grafo del agente principal con modelos falsos (sin Gemini): enrutamiento, ReAct, parada y fallback."""
import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool

from src.soporte import graph


class Falso(GenericFakeChatModel):
    nombre: str = "falso"

    def bind_tools(self, tools, **kwargs):
        return self

    def with_structured_output(self, esquema, **kwargs):
        from langchain_core.runnables import RunnableLambda

        return RunnableLambda(lambda _: esquema(ruta="soporte", motivo="Problema con el computador."))

    def _generate(self, *args, **kwargs):
        resultado = super()._generate(*args, **kwargs)
        resultado.generations[0].message.response_metadata["model_name"] = self.nombre
        return resultado


class Roto(Falso):
    def _generate(self, *args, **kwargs):
        raise RuntimeError("404 modelo no existe")

    def with_structured_output(self, esquema, **kwargs):
        raise RuntimeError("404 modelo no existe")


@tool
def buscar_manual(consulta: str, sistema: str) -> dict:
    """falso"""
    return {"modo": "semantico", "fragmentos": [{"id": "windows:A3.3", "fuente": "manuales/windows.md › A3.3 — Wifi"}]}


@tool
def cancelar_reserva(codigo: str) -> dict:
    """falso"""
    return {"error": "No autorizado", "bloqueado": True}


def _llamada(nombre, args, i):
    return AIMessage("", tool_calls=[{"name": nombre, "args": args, "id": f"c{i}"}])


@pytest.fixture
def modelos(monkeypatch):
    """Registra respuestas por nombre de modelo; el de falla simulada siempre lanza."""
    tabla = {}

    def fabricar(nombre):
        if nombre == graph.MODELO_FALLA:
            return Roto(messages=iter([]), nombre=nombre)
        return Falso(messages=iter(tabla.get(nombre, [])), nombre=nombre)

    graph._cache.clear()
    monkeypatch.setattr(graph, "_modelo", fabricar)
    monkeypatch.setattr(graph.tools, "TOOLS_SOPORTE", [buscar_manual])
    monkeypatch.setattr(graph.tools, "TOOLS_AGENDA", [cancelar_reserva])
    yield tabla
    graph._cache.clear()


def _correr(config_extra=None):
    g = graph.compilar()
    config = {"configurable": {"thread_id": "t1", "usuario": "api-x", **(config_extra or {})}}
    return g.invoke({"mensaje": "mi wifi no tiene internet"}, config)


def test_react_accion_observacion_respuesta(modelos):
    modelos[graph.MODELO] = [_llamada("buscar_manual", {"consulta": "wifi", "sistema": "windows"}, 1),
                             AIMessage("Sigue estos pasos (Manual Windows A3.3)")]
    e = _correr()
    assert e["ruta"] == "soporte" and e["parada"] == "respuesta_final"
    assert [p["tipo"] for p in e["pasos"]] == ["accion", "observacion", "respuesta"]
    assert e["fuentes"] == ["manuales/windows.md › A3.3 — Wifi"]
    assert e["modelos"][-1] == graph.MODELO


def test_parada_por_limite_de_herramientas(modelos):
    modelos[graph.MODELO] = [_llamada("buscar_manual", {"consulta": f"q{i}", "sistema": ""}, i) for i in range(10)]
    e = _correr()
    assert e["parada"] == "limite_herramientas" and e["respuesta"] == graph.prompts.LIMITE_PASOS
    assert sum(p["tipo"] == "accion" for p in e["pasos"]) == graph.MAX_HERRAMIENTAS + 1  # la última se bloquea


def test_falla_del_modelo_principal_activa_respaldo(modelos):
    modelos[graph.MODELO_RESPALDO] = [AIMessage("Respuesta del respaldo")]
    e = _correr({"simular_falla": "modelo"})
    assert e["respuesta"] == "Respuesta del respaldo"
    assert e["modelos"] == [graph.MODELO_RESPALDO, graph.MODELO_RESPALDO]  # router y agente


def test_accion_bloqueada_queda_marcada(modelos, monkeypatch):
    monkeypatch.setattr(Falso, "with_structured_output", lambda self, esquema, **k: __import__(
        "langchain_core.runnables", fromlist=["RunnableLambda"]).RunnableLambda(
        lambda _: esquema(ruta="agenda", motivo="Cancelar reserva.")))
    modelos[graph.MODELO] = [_llamada("cancelar_reserva", {"codigo": "RES-0001"}, 1),
                             AIMessage("No estás autorizado: no se canceló.")]
    e = _correr()
    assert e["ruta"] == "agenda" and e["bloqueado"] is True
