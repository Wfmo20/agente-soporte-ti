"""Delegación A2A: servicio del evaluador (con grafo falso), cliente A2A y herramienta derivar_a_humano."""
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

import api.evaluador_app as ev_app
from src.comun import a2a
from src.soporte import tools

CLAVE = "clave-evaluador"


class GrafoEvaluadorFalso:
    def __init__(self):
        self.entradas = []

    def invoke(self, entrada):
        self.entradas.append(entrada)
        return {"modelo": "falso", "evaluacion": {"requiere_humano": True, "prioridad": "alta", "categoria": "hardware",
                                                  "motivo": "Equipo no enciende.", "recomendacion": "No lo enchufes.",
                                                  "modo": "modelo"},
                "notificacion": {"ticket": "TK-0042", "notificado": True, "canal_aviso": "telegram"}}


@pytest.fixture
def evaluador(monkeypatch):
    monkeypatch.setenv("EVALUADOR_API_KEY", CLAVE)
    with TestClient(ev_app.app) as c:
        c.app.state.grafo = GrafoEvaluadorFalso()
        yield c


def _cuerpo(texto="El notebook no enciende", datos=None, metodo="message/send"):
    return {"jsonrpc": "2.0", "id": "1", "method": metodo,
            "params": {"message": a2a.mensaje(texto, datos or {"resumen": texto, "usuario": "api-x"})}}


def test_tarjeta_publica_declara_habilidad_y_seguridad(evaluador):
    card = evaluador.get("/.well-known/agent-card.json").json()
    assert card["name"] == "evaluador-soporte" and card["url"].endswith("/a2a")
    assert card["skills"][0]["id"] == "evaluar_derivacion"
    assert card["securitySchemes"]["apiKey"]["name"] == "X-API-Key"


@pytest.mark.parametrize("cabeceras", [{}, {"X-API-Key": "otra"}])
def test_a2a_sin_clave_da_401_y_no_evalua(evaluador, cabeceras):
    assert evaluador.post("/a2a", json=_cuerpo(), headers=cabeceras).status_code == 401
    assert evaluador.app.state.grafo.entradas == []


def test_message_send_completa_con_ticket(evaluador):
    r = evaluador.post("/a2a", json=_cuerpo(), headers={"X-API-Key": CLAVE}).json()
    tarea = r["result"]
    assert tarea["status"]["state"] == "completed"
    texto, datos = a2a.leer(tarea)
    assert datos["ticket"] == "TK-0042" and datos["requiere_humano"] is True and "TK-0042" in texto
    assert evaluador.app.state.grafo.entradas[0]["encargo"]["usuario"] == "api-x"
    # la tarea quedó en el registro del evaluador
    assert evaluador.get("/tareas", headers={"X-API-Key": CLAVE}).json()[0]["decision"]["ticket"] == "TK-0042"


def test_metodo_desconocido_da_error_jsonrpc(evaluador):
    r = evaluador.post("/a2a", json=_cuerpo(metodo="tasks/cancel"), headers={"X-API-Key": CLAVE}).json()
    assert r["error"]["code"] == -32601


def test_derivar_a_humano_usa_la_respuesta_del_evaluador(evaluador, monkeypatch):
    monkeypatch.setenv("EVALUADOR_URL", "http://evaluador")
    monkeypatch.setenv("EVALUADOR_API_KEY", CLAVE)
    monkeypatch.setattr(a2a.httpx, "post", lambda url, json, headers, timeout: evaluador.post(
        url.replace("http://evaluador", ""), json=json, headers=headers))
    runtime = SimpleNamespace(config={"configurable": {"usuario": "api-docente-1", "canal": "api"}})
    r = tools.derivar_a_humano.func(resumen="no enciende", sistema="windows", pasos_intentados="ninguno", runtime=runtime)
    assert r["decision"]["ticket"] == "TK-0042" and r["encargo"]["usuario"] == "api-docente-1"
    assert "Requiere técnico" in r["respuesta_especialista"]


def test_timeout_del_evaluador_no_inventa_ticket(monkeypatch):
    monkeypatch.setenv("EVALUADOR_URL", "http://10.255.255.1")  # no responde: la llamada real expira
    runtime = SimpleNamespace(config={"configurable": {"usuario": "api-x", "simular_falla": "evaluador"}})
    r = tools.derivar_a_humano.func(resumen="no enciende", sistema="windows", pasos_intentados="", runtime=runtime)
    assert r["derivacion"] == "no_realizada" and "timeout" in r["error"] and "ticket" not in r


def test_cliente_a2a_rechaza_tarea_fallida(monkeypatch):
    respuesta = httpx.Response(200, json={"jsonrpc": "2.0", "id": "1", "result": {"status": {"state": "failed"}}})
    monkeypatch.setattr(a2a.httpx, "post", lambda *a, **k: respuesta)
    with pytest.raises(a2a.ErrorA2A, match="failed"):
        a2a.enviar("http://x/a2a", "hola")


def test_cliente_a2a_reintenta_mientras_el_especialista_despierta(monkeypatch):
    ok = httpx.Response(200, json={"jsonrpc": "2.0", "id": "1", "result": {"status": {"state": "completed"}}})
    respuestas = [httpx.Response(502), httpx.Response(503), ok]
    monkeypatch.setattr(a2a.httpx, "post", lambda *a, **k: respuestas.pop(0))
    monkeypatch.setattr(a2a.time, "sleep", lambda s: None)
    assert a2a.enviar("http://x/a2a", "hola", espera_despertar=60)["status"]["state"] == "completed"


def test_cliente_a2a_sin_espera_no_reintenta_502(monkeypatch):
    monkeypatch.setattr(a2a.httpx, "post", lambda *a, **k: httpx.Response(502))
    with pytest.raises(a2a.ErrorA2A, match="HTTP 502"):
        a2a.enviar("http://x/a2a", "hola")
