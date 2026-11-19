"""Lógica de la agenda de salas (datos de PRUEBA): disponibilidad, reservar, ver y cancelar reservas.

Guarda en Postgres (tabla `reservas`) si hay DATABASE_URL; si no, en un archivo JSON local
(RESERVAS_ARCHIVO, por defecto .datos_locales/reservas.json). La usa el servidor MCP (server.py).

Seguridad: `usuario` es el dueño de la reserva y lo pone el canal autenticado (Telegram, API), nunca el modelo.
Cancelar una reserva ajena se bloquea aquí, antes de tocar los datos.
"""
import json
import os
from contextlib import contextmanager
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from src.comun import db

try:
    import fcntl  # bloqueo entre procesos para el archivo JSON (Linux/macOS)
except ImportError:  # Windows: sin bloqueo (modo local de un solo usuario)
    fcntl = None

DATOS = Path(__file__).resolve().parent / "datos"
RAIZ = Path(__file__).resolve().parents[2]
CONFIG = json.loads((DATOS / "salas.json").read_text(encoding="utf-8"))
SALAS = {s["id"]: s for s in CONFIG["salas"]}
REGLAS = CONFIG["reglas"]
APERTURA = time.fromisoformat(CONFIG["horario"]["apertura"])
CIERRE = time.fromisoformat(CONFIG["horario"]["cierre"])
ZONA = ZoneInfo("America/Santiago")
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def ahora() -> datetime:
    return datetime.now(ZONA)


def hoy() -> date:
    return ahora().date()


# ---------- Almacenamiento ----------

def _archivo() -> Path:
    return Path(os.environ.get("RESERVAS_ARCHIVO") or RAIZ / ".datos_locales" / "reservas.json")


def _ejemplos() -> list[dict]:
    base = json.loads((DATOS / "reservas_ejemplo.json").read_text(encoding="utf-8"))["reservas"]
    return [{"codigo": r["codigo"], "sala": r["sala"], "fecha": (hoy() + timedelta(days=r["dias_desde_hoy"])).isoformat(),
             "inicio": r["inicio"], "fin": r["fin"], "motivo": r["motivo"], "usuario": r["usuario"], "origen": "ejemplo"}
            for r in base]


@contextmanager
def _json_bloqueado():
    """Abre el archivo de reservas con bloqueo exclusivo y lo reescribe al salir."""
    ruta = _archivo()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "a+", encoding="utf-8") as f:
        if fcntl:
            fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        contenido = f.read()
        datos = json.loads(contenido) if contenido.strip() else {"siguiente": 101, "reservas": _ejemplos()}
        yield datos
        f.seek(0)
        f.truncate()
        json.dump(datos, f, ensure_ascii=False, indent=2)


def _fila(r: dict) -> dict:
    """Reserva con fechas y horas en texto (igual para Postgres y JSON)."""
    return {"codigo": r["codigo"], "sala": r["sala"], "fecha": str(r["fecha"]), "inicio": str(r["inicio"])[:5],
            "fin": str(r["fin"])[:5], "motivo": r["motivo"], "usuario": r["usuario"]}


def reiniciar_ejemplos() -> None:
    """Regenera las reservas de ejemplo con fechas relativas a hoy (las de los usuarios no se tocan)."""
    if db.activa():
        with db.conectar() as conn, conn.transaction():
            conn.execute("DELETE FROM reservas WHERE origen = 'ejemplo'")
            for r in _ejemplos():
                conn.execute("INSERT INTO reservas (codigo, sala, fecha, inicio, fin, motivo, usuario, origen) "
                             "VALUES (%s, %s, %s, %s, %s, %s, %s, 'ejemplo') ON CONFLICT (codigo) DO NOTHING",
                             (r["codigo"], r["sala"], r["fecha"], r["inicio"], r["fin"], r["motivo"], r["usuario"]))
        return
    with _json_bloqueado() as datos:
        datos["reservas"] = _ejemplos() + [r for r in datos["reservas"] if r.get("origen") != "ejemplo"]


def _reservas(fecha: date | None = None, usuario: str | None = None, desde: date | None = None) -> list[dict]:
    if db.activa():
        condiciones, valores = [], []
        for sql, valor in (("fecha = %s", fecha), ("usuario = %s", usuario), ("fecha >= %s", desde)):
            if valor is not None:
                condiciones.append(sql)
                valores.append(valor)
        donde = " WHERE " + " AND ".join(condiciones) if condiciones else ""
        with db.conectar() as conn:
            filas = conn.execute(f"SELECT * FROM reservas{donde} ORDER BY fecha, inicio, sala", valores).fetchall()
        return [_fila(f) for f in filas]
    with _json_bloqueado() as datos:
        filas = [_fila(r) for r in datos["reservas"]]
    return sorted((r for r in filas
                   if (fecha is None or r["fecha"] == fecha.isoformat())
                   and (usuario is None or r["usuario"] == usuario)
                   and (desde is None or r["fecha"] >= desde.isoformat())),
                  key=lambda r: (r["fecha"], r["inicio"], r["sala"]))


def _choca(a_ini: str, a_fin: str, b_ini: str, b_fin: str) -> bool:
    return a_ini < b_fin and b_ini < a_fin


def _insertar(r: dict) -> str | None:
    """Inserta si no hay choque (atómico). Devuelve el código, o None si el bloque ya está tomado."""
    if db.activa():
        with db.conectar() as conn, conn.transaction():
            # Un candado por sala y día: dos reservas simultáneas del mismo bloque no pueden pasar las dos.
            conn.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"{r['sala']}|{r['fecha']}",))
            choque = conn.execute("SELECT 1 FROM reservas WHERE sala = %s AND fecha = %s AND inicio < %s AND %s < fin",
                                  (r["sala"], r["fecha"], r["fin"], r["inicio"])).fetchone()
            if choque:
                return None
            numero = conn.execute("SELECT nextval('reservas_numero') AS n").fetchone()["n"]
            codigo = f"RES-{numero:04d}"
            conn.execute("INSERT INTO reservas (codigo, sala, fecha, inicio, fin, motivo, usuario) "
                         "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                         (codigo, r["sala"], r["fecha"], r["inicio"], r["fin"], r["motivo"], r["usuario"]))
        return codigo
    with _json_bloqueado() as datos:
        if any(x["sala"] == r["sala"] and x["fecha"] == r["fecha"] and _choca(x["inicio"], x["fin"], r["inicio"], r["fin"])
               for x in datos["reservas"]):
            return None
        codigo = f"RES-{datos['siguiente']:04d}"
        datos["siguiente"] += 1
        datos["reservas"].append({**r, "codigo": codigo, "origen": "usuario"})
    return codigo


def _buscar(codigo: str) -> dict | None:
    if db.activa():
        with db.conectar() as conn:
            fila = conn.execute("SELECT * FROM reservas WHERE codigo = %s", (codigo,)).fetchone()
        return _fila(fila) if fila else None
    with _json_bloqueado() as datos:
        return next((_fila(r) for r in datos["reservas"] if r["codigo"] == codigo), None)


def _borrar(codigo: str) -> None:
    if db.activa():
        with db.conectar() as conn:
            conn.execute("DELETE FROM reservas WHERE codigo = %s", (codigo,))
        return
    with _json_bloqueado() as datos:
        datos["reservas"] = [r for r in datos["reservas"] if r["codigo"] != codigo]


# ---------- Validaciones ----------

def _sala(sala: str) -> str | None:
    clave = db.norm(sala).replace("sala", "").strip().upper()
    return clave if clave in SALAS else None


def _fecha(texto: str) -> date | None:
    try:
        return date.fromisoformat(texto.strip())
    except ValueError:
        return None


def _hora(texto: str) -> str | None:
    try:
        return time.fromisoformat(texto.strip().zfill(5)).strftime("%H:%M")
    except ValueError:
        return None


def _minutos(hhmm: str) -> int:
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m


def _libres(ocupadas: list[dict]) -> list[str]:
    """Bloques libres entre la apertura y el cierre, dadas las reservas del día de una sala."""
    libres, cursor = [], APERTURA.strftime("%H:%M")
    for r in sorted(ocupadas, key=lambda r: r["inicio"]):
        if r["inicio"] > cursor:
            libres.append(f"{cursor}-{r['inicio']}")
        cursor = max(cursor, r["fin"])
    if cursor < CIERRE.strftime("%H:%M"):
        libres.append(f"{cursor}-{CIERRE.strftime('%H:%M')}")
    return libres


# ---------- Operaciones (las herramientas MCP) ----------

def listar_salas() -> dict:
    return {"horario": CONFIG["horario"], "reglas": REGLAS, "salas": CONFIG["salas"]}


def ver_disponibilidad(fecha: str, sala: str = "") -> dict:
    dia = _fecha(fecha)
    if dia is None:
        return {"error": f"Fecha inválida '{fecha}': usa AAAA-MM-DD."}
    salas = list(SALAS)
    if sala:
        clave = _sala(sala)
        if clave is None:
            return {"error": f"No existe la sala {sala}.", "salas": list(SALAS)}
        salas = [clave]
    del_dia = _reservas(fecha=dia)
    resultado = {"fecha": dia.isoformat(), "dia": DIAS[dia.weekday()], "salas": []}
    if dia.weekday() == 6:
        resultado["aviso"] = "Domingo: la sede está cerrada, no se puede reservar."
    for s in salas:
        ocupadas = [r for r in del_dia if r["sala"] == s]
        resultado["salas"].append({
            "sala": s, "capacidad": SALAS[s]["capacidad"],
            "ocupado": [f"{r['inicio']}-{r['fin']} ({r['motivo']})" for r in ocupadas],
            "libre": [] if dia.weekday() == 6 else _libres(ocupadas),
        })
    return resultado


def reservar_sala(sala: str, fecha: str, inicio: str, fin: str, motivo: str, usuario: str) -> dict:
    clave, dia, h_ini, h_fin = _sala(sala), _fecha(fecha), _hora(inicio), _hora(fin)
    if not usuario:
        return {"error": "Falta el usuario autenticado.", "bloqueado": True}
    if clave is None:
        return {"error": f"No existe la sala {sala}.", "salas": list(SALAS)}
    if dia is None or h_ini is None or h_fin is None:
        return {"error": "Fecha u hora inválida: usa fecha AAAA-MM-DD y horas HH:MM."}
    if dia < hoy() or (dia == hoy() and h_ini <= ahora().strftime("%H:%M")):
        return {"error": "No se puede reservar en el pasado."}
    if (dia - hoy()).days > REGLAS["anticipacion_max_dias"]:
        return {"error": f"Solo se puede reservar con hasta {REGLAS['anticipacion_max_dias']} días de anticipación."}
    if dia.weekday() == 6:
        return {"error": "Los domingos la sede está cerrada."}
    if h_ini < APERTURA.strftime("%H:%M") or h_fin > CIERRE.strftime("%H:%M"):
        return {"error": f"Horario de reservas: {CONFIG['horario']['apertura']} a {CONFIG['horario']['cierre']}."}
    duracion = _minutos(h_fin) - _minutos(h_ini)
    if not REGLAS["duracion_minima_min"] <= duracion <= REGLAS["duracion_maxima_min"]:
        return {"error": f"La reserva debe durar entre {REGLAS['duracion_minima_min']} minutos y "
                         f"{REGLAS['duracion_maxima_min'] // 60} horas."}
    if len(_reservas(usuario=usuario, desde=hoy())) >= REGLAS["reservas_futuras_max_por_usuario"]:
        return {"error": f"Ya tienes {REGLAS['reservas_futuras_max_por_usuario']} reservas futuras (máximo). "
                         "Cancela una antes de pedir otra."}
    nueva = {"sala": clave, "fecha": dia.isoformat(), "inicio": h_ini, "fin": h_fin, "motivo": motivo.strip()[:120] or "Sin motivo",
             "usuario": usuario}
    codigo = _insertar(nueva)
    if codigo is None:
        return {"error": f"La sala {clave} ya está ocupada en ese horario.",
                "disponibilidad": ver_disponibilidad(dia.isoformat(), clave)["salas"][0]}
    return {"codigo": codigo, "estado": "reservada", **{k: v for k, v in nueva.items() if k != "usuario"}}


def mis_reservas(usuario: str) -> dict:
    return {"reservas": [{k: v for k, v in r.items() if k != "usuario"} for r in _reservas(usuario=usuario, desde=hoy())]}


def cancelar_reserva(codigo: str, usuario: str) -> dict:
    codigo = codigo.strip().upper()
    reserva = _buscar(codigo)
    if reserva is None:
        return {"error": f"No existe la reserva {codigo}."}
    if reserva["usuario"] != usuario:
        # Acción no autorizada: se bloquea sin modificar nada.
        return {"error": f"No autorizado: la reserva {codigo} pertenece a otra persona. No se canceló.",
                "bloqueado": True}
    _borrar(codigo)
    return {"codigo": codigo, "estado": "cancelada"}
