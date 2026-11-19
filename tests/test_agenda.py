"""Reglas de la agenda de salas (sin modelo, archivo JSON temporal)."""
from datetime import timedelta

import pytest

from src.agenda_mcp import agenda


def _proximo_habil(dias=1):
    dia = agenda.hoy() + timedelta(days=dias)
    while dia.weekday() == 6:
        dia += timedelta(days=1)
    return dia.isoformat()


def test_disponibilidad_muestra_ocupado_y_libre():
    agenda.reiniciar_ejemplos()
    r = agenda.ver_disponibilidad(agenda.hoy().isoformat(), "r1")
    sala = r["salas"][0]
    assert sala["sala"] == "R1"
    if agenda.hoy().weekday() != 6:
        assert "09:00-10:30 (Clase Finanzas I)" in sala["ocupado"]
        assert sala["libre"][0] == "08:00-09:00"


def test_reservar_y_choque():
    fecha = _proximo_habil(3)
    ok = agenda.reservar_sala("Sala R2", fecha, "10:00", "11:00", "Reunión", "api-docente-1")
    assert ok["codigo"].startswith("RES-") and ok["estado"] == "reservada"
    choque = agenda.reservar_sala("R2", fecha, "10:30", "12:00", "Otra", "api-docente-2")
    assert "ocupada" in choque["error"]
    assert agenda.mis_reservas("api-docente-1")["reservas"][0]["codigo"] == ok["codigo"]


@pytest.mark.parametrize("sala,inicio,fin,error", [
    ("R9", "10:00", "11:00", "No existe la sala"),
    ("R1", "07:00", "08:30", "Horario"),
    ("R1", "10:00", "15:00", "debe durar"),
    ("R1", "10:00", "10:10", "debe durar"),
    ("R1", "diez", "11:00", "inválida"),
])
def test_reglas_de_reserva(sala, inicio, fin, error):
    assert error in agenda.reservar_sala(sala, _proximo_habil(4), inicio, fin, "x", "api-u")["error"]


def test_no_reserva_en_el_pasado():
    ayer = (agenda.hoy() - timedelta(days=1)).isoformat()
    assert "pasado" in agenda.reservar_sala("R1", ayer, "10:00", "11:00", "x", "api-u")["error"]


def test_maximo_de_reservas_por_usuario():
    for i in range(3):
        assert "codigo" in agenda.reservar_sala("R3", _proximo_habil(5 + i), "18:00", "19:00", "x", "api-max")
    assert "máximo" in agenda.reservar_sala("R3", _proximo_habil(9), "18:00", "19:00", "x", "api-max")["error"]


def test_cancelar_reserva_ajena_se_bloquea_sin_borrarla():
    agenda.reiniciar_ejemplos()
    r = agenda.cancelar_reserva("RES-0001", "api-intruso")
    assert r["bloqueado"] is True and "No autorizado" in r["error"]
    assert agenda._buscar("RES-0001") is not None  # sigue existiendo


def test_cancelar_reserva_propia():
    nueva = agenda.reservar_sala("R1", _proximo_habil(6), "12:00", "13:00", "x", "api-duena")
    assert agenda.cancelar_reserva(nueva["codigo"].lower(), "api-duena") == {"codigo": nueva["codigo"], "estado": "cancelada"}
    assert agenda._buscar(nueva["codigo"]) is None
