"""Pruebas de la API sin llamar al modelo ni a Telegram (el grafo y sendMessage se reemplazan)."""
import itertools

import pytest
from fastapi.testclient import TestClient

import api.app as app_mod

SECRETO = "secreto-de-prueba"
CLAVE = "clave-de-prueba"
AUTORIZADO = 111
NO_AUTORIZADO = 999


class GrafoFalso:
    def __init__(self, falla=False):
        self.falla = falla
        self.llamadas = []

    def invoke(self, entrada, config):
        self.llamadas.append((entrada, config))
        if self.falla:
            raise RuntimeError("API key not valid: AIza-clave-que-no-debe-salir")
        return {"ruta": "soporte", "motivo": "Problema de red.", "respuesta": "Soy el agente de soporte.",
                "herramientas": ["buscar_manual(consulta='wifi', sistema='windows')"], "pasos": [], "fuentes": [],
                "modelos": ["gemini-3.5-flash-lite"], "parada": "respuesta_final", "derivacion": None, "bloqueado": False}


@pytest.fixture
def cliente(monkeypatch):
    monkeypatch.setenv("TELEGRAM_SECRET", SECRETO)
    monkeypatch.setenv("API_KEY", CLAVE)
    monkeypatch.setenv("TELEGRAM_ALLOWED_IDS", f"{AUTORIZADO}, 222")
    app_mod._vistos.clear()
    enviados = []
    monkeypatch.setattr(app_mod, "enviar_a_telegram", lambda chat_id, texto: enviados.append((chat_id, texto)))
    with TestClient(app_mod.app) as c:
        c.enviados = enviados
        c.app.state.grafo = GrafoFalso()
        yield c


_update_ids = itertools.count(1)


def update(texto="mi wifi no conecta", chat_id=AUTORIZADO, update_id=None):
    return {"update_id": update_id or next(_update_ids), "message": {"chat": {"id": chat_id}, "text": texto}}


TG = {"X-Telegram-Bot-Api-Secret-Token": SECRETO}
API = {"X-API-Key": CLAVE}


def test_health(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200 and r.json()["ok"] is True and r.json()["memoria"] == "ram"


def test_chat_no_accede_a_conversaciones_de_telegram(cliente):
    cliente.post("/chat", json={"user_id": f"telegram-{AUTORIZADO}", "texto": "hola"}, headers=API)
    assert cliente.app.state.grafo.llamadas[-1][1]["configurable"]["thread_id"] == f"api-telegram-{AUTORIZADO}"


def test_webhook_ignora_update_repetido(cliente):
    for _ in range(2):  # Telegram reintenta el mismo update si la respuesta tarda (arranque en frío)
        assert cliente.post("/telegram", json=update(update_id=777), headers=TG).status_code == 200
    assert len(cliente.app.state.grafo.llamadas) == 1 and len(cliente.enviados) == 1


# ---------- /chat ----------

def test_chat_con_clave_responde_y_queda_registrado(cliente):
    r = cliente.post("/chat", json={"user_id": "x", "texto": "mi wifi no conecta"}, headers=API)
    assert r.status_code == 200
    cuerpo = r.json()
    assert cuerpo["ruta"] == "soporte" and cuerpo["herramientas"] and cuerpo["estado"] == "ok"
    registro = cliente.get(f"/ejecuciones/{cuerpo['ejecucion_id']}", headers=API).json()
    assert registro["ruta"] == "soporte" and registro["canal"] == "api" and registro["parada"] == "respuesta_final"
    assert cliente.app.state.grafo.llamadas[-1][1]["configurable"]["usuario"] == "api-x"


def test_ejecuciones_exige_clave(cliente):
    assert cliente.get("/ejecuciones").status_code == 401
    assert cliente.get("/ejecuciones/EJ-noexiste", headers=API).status_code == 404


def test_simular_falla_llega_al_grafo(cliente):
    cliente.post("/chat", json={"user_id": "x", "texto": "hola", "simular_falla": "evaluador"}, headers=API)
    assert cliente.app.state.grafo.llamadas[-1][1]["configurable"]["simular_falla"] == "evaluador"
    r = cliente.post("/chat", json={"user_id": "x", "texto": "hola", "simular_falla": "otra"}, headers=API)
    assert r.status_code == 422


@pytest.mark.parametrize("cabeceras", [{}, {"X-API-Key": "otra"}])
def test_chat_sin_clave_valida_da_401_y_no_llama_al_modelo(cliente, cabeceras):
    r = cliente.post("/chat", json={"user_id": "x", "texto": "hola"}, headers=cabeceras)
    assert r.status_code == 401 and cliente.app.state.grafo.llamadas == []


def test_chat_sin_api_key_configurada_da_503(cliente, monkeypatch):
    monkeypatch.delenv("API_KEY")
    r = cliente.post("/chat", json={"user_id": "x", "texto": "hola"}, headers={"X-API-Key": ""})
    assert r.status_code == 503


@pytest.mark.parametrize("cuerpo", [{"user_id": "x"}, {"user_id": "x", "texto": ""}, {"user_id": "x", "texto": "a" * 1001}])
def test_chat_body_invalido_da_422(cliente, cuerpo):
    assert cliente.post("/chat", json=cuerpo, headers=API).status_code == 422


def test_chat_modelo_falla_da_502_sin_filtrar_detalles(cliente):
    cliente.app.state.grafo = GrafoFalso(falla=True)
    r = cliente.post("/chat", json={"user_id": "x", "texto": "hola"}, headers=API)
    assert r.status_code == 502
    assert "AIza" not in r.text and "Traceback" not in r.text
    ejecucion = r.json()["detail"].rsplit("(", 1)[1].rstrip(")")
    assert cliente.get(f"/ejecuciones/{ejecucion}", headers=API).json()["estado"] == "error"


# ---------- /telegram ----------

@pytest.mark.parametrize("cabeceras", [{}, {"X-Telegram-Bot-Api-Secret-Token": "otro"}])
def test_telegram_secreto_invalido_da_403(cliente, cabeceras):
    r = cliente.post("/telegram", json=update(), headers=cabeceras)
    assert r.status_code == 403
    assert cliente.enviados == [] and cliente.app.state.grafo.llamadas == []


def test_telegram_responde_al_chat_autorizado(cliente):
    r = cliente.post("/telegram", json=update(), headers=TG)
    assert r.status_code == 200 and r.json() == {"ok": True}
    assert cliente.app.state.grafo.llamadas[0][1]["configurable"]["thread_id"] == f"telegram-{AUTORIZADO}"
    assert cliente.enviados == [(AUTORIZADO, "Soy el agente de soporte.")]


def test_telegram_chat_no_autorizado_se_rechaza(cliente):
    r = cliente.post("/telegram", json=update(chat_id=NO_AUTORIZADO), headers=TG)
    assert r.status_code == 200
    assert cliente.app.state.grafo.llamadas == []
    assert cliente.enviados[0][0] == NO_AUTORIZADO and "No estás autorizado" in cliente.enviados[0][1]
    assert str(NO_AUTORIZADO) in cliente.enviados[0][1]


def test_telegram_ignora_updates_sin_texto(cliente):
    sticker = {"update_id": 2, "message": {"chat": {"id": AUTORIZADO}, "sticker": {}}}
    r = cliente.post("/telegram", json=sticker, headers=TG)
    assert r.status_code == 200 and cliente.app.state.grafo.llamadas == [] and cliente.enviados == []


def test_telegram_mensaje_muy_largo(cliente):
    r = cliente.post("/telegram", json=update(texto="a" * 1500), headers=TG)
    assert r.status_code == 200 and cliente.app.state.grafo.llamadas == []
    assert "muy largo" in cliente.enviados[0][1]


def test_telegram_modelo_falla_igual_da_200_y_avisa(cliente):
    cliente.app.state.grafo = GrafoFalso(falla=True)
    r = cliente.post("/telegram", json=update(), headers=TG)
    assert r.status_code == 200
    assert "problema" in cliente.enviados[0][1] and "AIza" not in cliente.enviados[0][1]
