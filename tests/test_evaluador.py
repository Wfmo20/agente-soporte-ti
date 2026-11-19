"""Agente evaluador sin modelo: aviso por n8n (A2A) y ruta de respaldo."""
from src.comun import a2a
from src.evaluador import graph, tools

CASO = {"usuario": "api-x", "resumen": "El notebook se mojó y no enciende", "prioridad": "alta",
        "categoria": "hardware", "motivo": "hardware"}


def test_n8n_entrega_ticket(monkeypatch):
    monkeypatch.setenv("N8N_A2A_URL", "http://n8n/webhook/a2a")
    tarea = a2a.tarea_respuesta("1", a2a.mensaje("x"), estado="completed", texto="Técnico avisado",
                                datos={"ticket": "TK-20261119-0007", "notificado": True, "canal": "telegram"})["result"]
    monkeypatch.setattr(a2a, "enviar", lambda *a, **k: tarea)
    r = tools.notificar_tecnico(CASO)
    assert r["ticket"] == "TK-20261119-0007" and r["notificado"] and r["canal_aviso"] == "telegram"


def test_sin_n8n_registra_derivacion_local():
    r = tools.notificar_tecnico(CASO)  # N8N_A2A_URL vacía
    assert r["ticket"] is None and r["derivacion_local"].startswith("DER-") and r["notificado"] is False


def test_n8n_sin_ticket_no_se_da_por_avisado(monkeypatch):
    monkeypatch.setenv("N8N_A2A_URL", "http://n8n/webhook/a2a")
    tarea = a2a.tarea_respuesta("1", a2a.mensaje("x"), estado="completed", texto="ok", datos={"otra": 1})["result"]
    monkeypatch.setattr(a2a, "enviar", lambda *a, **k: tarea)
    assert tools.notificar_tecnico(CASO)["derivacion_local"].startswith("DER-")


def test_sin_modelo_deriva_por_precaucion(monkeypatch):
    class Roto:
        def with_structured_output(self, *_):
            raise RuntimeError("402 sin saldo")

    monkeypatch.setattr(graph, "_modelo", lambda nombre: Roto())
    r = graph.graph.invoke({"texto": "no enciende", "encargo": {"resumen": "no enciende"}})
    assert r["evaluacion"]["modo"] == "respaldo_reglas" and r["evaluacion"]["requiere_humano"] is True
    assert r["notificacion"]["derivacion_local"].startswith("DER-")
