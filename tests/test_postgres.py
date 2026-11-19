"""Pruebas contra un Postgres real (sin modelo): agenda, registro, derivaciones y memoria persistente.

Usan TEST_DATABASE_URL (una base de pruebas, NO la de Render), ej.:
    TEST_DATABASE_URL=postgresql://localhost:5432/soporte_ti_test pytest tests/test_postgres.py -v
"""
import os
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from src.agenda_mcp import agenda
from src.comun import db, registro
from src.evaluador import tools as ev_tools
from src.soporte import memoria

URL = os.environ.get("TEST_DATABASE_URL", "")
pytestmark = pytest.mark.skipif(not URL, reason="Falta TEST_DATABASE_URL")


@pytest.fixture(autouse=True)
def base(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", URL)
    monkeypatch.setenv("DB_SCHEMA", "prueba_" + uuid.uuid4().hex[:6])  # esquema nuevo por prueba
    db.cerrar()
    db.pool()
    yield
    with db.pool().connection() as conn:
        conn.execute(f"DROP SCHEMA {db.esquema()} CASCADE")
    db.cerrar()


def _dia(n):
    dia = agenda.hoy() + timedelta(days=n)
    return (dia + timedelta(days=1) if dia.weekday() == 6 else dia).isoformat()


def test_agenda_en_postgres():
    agenda.reiniciar_ejemplos()
    agenda.reiniciar_ejemplos()  # idempotente
    assert agenda._buscar("RES-0001")["usuario"] == "coordinacion-academica"
    r = agenda.reservar_sala("R2", _dia(3), "10:00", "11:00", "Reunión", "api-a")
    assert r["codigo"] == "RES-0101"
    assert agenda.cancelar_reserva("RES-0101", "api-b")["bloqueado"] is True
    assert agenda.cancelar_reserva("RES-0101", "api-a")["estado"] == "cancelada"


def test_dos_reservas_simultaneas_del_mismo_bloque_solo_una_pasa():
    fecha = _dia(4)
    with ThreadPoolExecutor(4) as ex:
        resultados = list(ex.map(lambda u: agenda.reservar_sala("R3", fecha, "15:00", "16:00", "x", u),
                                 [f"api-{i}" for i in range(4)]))
    assert sum("codigo" in r for r in resultados) == 1


def test_registro_y_derivaciones_en_postgres():
    registro.guardar({"id": "EJ-prueba", "ruta": "soporte", "estado": "ok"})
    assert registro.buscar("EJ-prueba")["ruta"] == "soporte"
    assert registro.listar(1)[0]["id"] == "EJ-prueba"
    assert ev_tools.registrar_derivacion({"resumen": "x"}) == "DER-0001"


def test_memoria_persistente_retoma_el_hilo():
    saver, donde = memoria.crear_checkpointer()
    assert donde == "postgres"
    from src.soporte.graph import compilar

    config = {"configurable": {"thread_id": "hilo-1"}}
    compilar(saver).update_state(config, {"messages": [HumanMessage("Me llamo Ana"), AIMessage("Hola Ana")],
                                          "ruta": "generica"}, as_node="respuesta_generica")
    # "Reinicio": un checkpointer nuevo sobre la misma base recupera el hilo
    db.cerrar()
    otro, _ = memoria.crear_checkpointer()
    estado = compilar(otro).get_state(config).values
    assert estado["ruta"] == "generica" and estado["messages"][0].content == "Me llamo Ana"
