"""El agente llama a la agenda por MCP: servidor stdio real como subproceso (sin modelo)."""
from types import SimpleNamespace

from src.soporte import tools


def _runtime(usuario):
    return SimpleNamespace(config={"configurable": {"usuario": usuario}})


def test_listar_salas_por_mcp():
    r = tools.llamar_agenda("listar_salas", {})
    assert [s["id"] for s in r["salas"]] == ["R1", "R2", "R3"]


def test_cancelar_ajena_por_mcp_queda_bloqueada():
    tools.llamar_agenda("listar_salas", {})  # crea el archivo con los ejemplos
    r = tools.cancelar_reserva.func(codigo="RES-0002", runtime=_runtime("api-intruso"))
    assert r["bloqueado"] is True


def test_el_usuario_lo_pone_el_canal_no_el_modelo():
    # El esquema que ve el modelo no tiene "usuario": no puede reservar a nombre de otra persona.
    for herramienta in (tools.reservar_sala, tools.mis_reservas, tools.cancelar_reserva):
        assert "usuario" not in herramienta.tool_call_schema.model_json_schema()["properties"]
        assert "runtime" not in herramienta.tool_call_schema.model_json_schema()["properties"]


def test_servidor_mcp_caido_da_error_claro(monkeypatch):
    monkeypatch.setattr(tools.sys, "executable", "/no/existe/python")
    r = tools.llamar_agenda("listar_salas", {})
    assert "no está disponible" in r["error"]
