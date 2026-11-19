"""Servidor MCP de la agenda de salas (transporte stdio).

El agente principal lo lanza como subproceso y llama sus herramientas con el protocolo MCP
(src/soporte/tools.py → llamar_agenda). Probarlo a mano:

    python -m src.agenda_mcp.server        # queda esperando mensajes MCP por stdin (Ctrl+C para salir)

No imprimir nada por stdout: es el canal del protocolo. Los logs van a stderr.
"""
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer

from src.agenda_mcp import agenda

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

servidor = MCPServer(
    "agenda-salas",
    instructions="Agenda de salas de la sede (datos de prueba): disponibilidad, reservas y cancelaciones.",
)


@servidor.tool()
def listar_salas() -> dict:
    """Salas disponibles (capacidad y equipamiento), horario de la sede y reglas de reserva."""
    return agenda.listar_salas()


@servidor.tool()
def ver_disponibilidad(fecha: str, sala: str = "") -> dict:
    """Bloques ocupados y libres de un día (fecha AAAA-MM-DD). Opcional: una sala (R1, R2 o R3)."""
    return agenda.ver_disponibilidad(fecha, sala)


@servidor.tool()
def reservar_sala(sala: str, fecha: str, inicio: str, fin: str, motivo: str, usuario: str) -> dict:
    """Reserva una sala (fecha AAAA-MM-DD, horas HH:MM). `usuario` = dueño autenticado de la reserva."""
    return agenda.reservar_sala(sala, fecha, inicio, fin, motivo, usuario)


@servidor.tool()
def mis_reservas(usuario: str) -> dict:
    """Reservas futuras del usuario autenticado."""
    return agenda.mis_reservas(usuario)


@servidor.tool()
def cancelar_reserva(codigo: str, usuario: str) -> dict:
    """Cancela una reserva por código (RES-0001). Solo el dueño puede cancelarla."""
    return agenda.cancelar_reserva(codigo, usuario)


if __name__ == "__main__":
    servidor.run()  # stdio
