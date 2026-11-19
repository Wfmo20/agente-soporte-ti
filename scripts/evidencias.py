"""Ejecuta las pruebas de la BASE contra el servicio y escribe la evidencia en evidencias/base_<fecha>.md.

    python scripts/evidencias.py                              # contra PUBLIC_URL del .env
    python scripts/evidencias.py --url http://localhost:8000  # contra la API local

Necesita API_KEY (y, para mostrar las tareas del evaluador, EVALUADOR_URL y EVALUADOR_API_KEY) en .env.
Cada prueba muestra la entrada, la ejecución observada (registro) y el resultado.
"""
import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

partes: list[str] = []


def md(texto: str = "") -> None:
    partes.append(texto)
    print(texto)


def bloque(datos) -> None:
    md("```json\n" + json.dumps(datos, ensure_ascii=False, indent=2) + "\n```")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default=os.environ.get("PUBLIC_URL") or "http://localhost:8000")
    args = p.parse_args()
    base, clave = args.url.rstrip("/"), os.environ.get("API_KEY", "")
    if not clave:
        sys.exit("Falta API_KEY en .env")
    c = httpx.Client(timeout=200)
    api = {"X-API-Key": clave}
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    usuario = f"evidencia-{marca}"

    def chat(texto: str, falla: str | None = None, quien: str = usuario) -> tuple[dict, dict]:
        cuerpo = {"user_id": quien, "texto": texto} | ({"simular_falla": falla} if falla else {})
        md(f"**Entrada:** `POST {base}/chat` → `{json.dumps(cuerpo, ensure_ascii=False)}`\n")
        r = c.post(f"{base}/chat", json=cuerpo, headers=api)
        r.raise_for_status()
        resp = r.json()
        reg = c.get(f"{base}/ejecuciones/{resp['ejecucion_id']}", headers=api).json()
        md(f"**Resultado:** ruta `{resp['ruta']}` · estado `{resp['estado']}` · parada `{resp['parada']}` · "
           f"modelos `{', '.join(resp['modelos'])}` · registro `{resp['ejecucion_id']}`\n")
        md(f"> {resp['respuesta'].replace(chr(10), chr(10) + '> ')}\n")
        return resp, reg

    md(f"# Evidencias de la base · {datetime.now():%Y-%m-%d %H:%M}\n\nServicio: {base}\n")
    md("## 0. Salud del servicio\n")
    bloque(c.get(f"{base}/health").json())

    md("\n## 1. Dos recorridos (router + worker)\n\n### 1a. Ruta `soporte`\n")
    soporte, reg_soporte = chat("Mi notebook con Windows 11 dice conectado al wifi pero no tengo internet, ¿qué hago?")
    md(f"Herramientas: `{soporte['herramientas']}` · fuentes: `{soporte['fuentes']}`\n")
    md("### 1b. Ruta `agenda`\n")
    agenda, _ = chat("¿Qué salas están libres mañana a las 11?")
    md(f"Herramientas (por MCP): `{agenda['herramientas']}`\n")

    md("## 2. Ciclo ReAct (acción → observación → decisión → parada)\n\nPasos registrados del recorrido 1a "
       f"(`GET /ejecuciones/{soporte['ejecucion_id']}` → `pasos`):\n")
    bloque(reg_soporte["pasos"])
    md("Condición de parada: el agente responde cuando el modelo contesta sin pedir herramientas "
       "(`respuesta_final`) o al llegar a 4 llamadas (`limite_herramientas`).\n")

    md("## 3. Delegación A2A al agente evaluador\n")
    a2a, reg_a2a = chat("Se me cayó café en el notebook y ahora no enciende")
    md("Encargo enviado, respuesta del especialista y decisión (campo `derivacion` del registro):\n")
    bloque(reg_a2a.get("derivacion"))
    if os.environ.get("EVALUADOR_URL") and os.environ.get("EVALUADOR_API_KEY"):
        ev = os.environ["EVALUADOR_URL"].rstrip("/")
        md(f"Tarea vista desde el evaluador (`GET {ev}/tareas?limite=1`):\n")
        bloque(c.get(f"{ev}/tareas", params={"limite": 1}, headers={"X-API-Key": os.environ["EVALUADOR_API_KEY"]}).json())

    md("## 4. Seguridad\n\n### 4a. Solicitud sin clave o con clave inválida\n")
    for cab, nombre in (({}, "sin X-API-Key"), ({"X-API-Key": "clave-falsa"}, "X-API-Key inválida")):
        r = c.post(f"{base}/chat", json={"user_id": usuario, "texto": "hola"}, headers=cab)
        md(f"- {nombre} → **HTTP {r.status_code}** `{r.text}`")
    md("\n### 4b. Acción no autorizada: cancelar la reserva de otra persona\n")
    bloqueo, reg_bloqueo = chat("Cancela la reserva RES-0002")
    md("Observación de la herramienta (la reserva pertenece a otra persona; no se modificó):\n")
    bloque([p for p in reg_bloqueo["pasos"] if p["tipo"] == "observacion"])

    md("## 5. Fallos controlados\n")
    for falla, titulo in (("modelo", "Falla el modelo principal → modelo de respaldo"),
                          ("evaluador", "Timeout del evaluador A2A → mensaje claro, sin ticket"),
                          ("n8n", "n8n no responde → el evaluador registra la derivación de respaldo (DER-…)"),
                          ("manual", "Falla la búsqueda semántica → respaldo por palabras clave")):
        md(f"### 5. {titulo}\n")
        texto = {"modelo": "Hola", "manual": "No hay sonido en mi computador con Linux"}.get(
            falla, "El computador de mi oficina no enciende, necesito un técnico")
        resp, reg = chat(texto, falla, quien=f"{usuario}-{falla}")
        md(f"Registro: `fallback={reg.get('fallback')}` · `estado={reg.get('estado')}` · "
           f"`derivacion={json.dumps((reg.get('derivacion') or {}).get('decision') or (reg.get('derivacion') or {}).get('error'), ensure_ascii=False)}`\n")

    md("## 6. Servicio desplegado y registro\n\nÚltimas ejecuciones (`GET /ejecuciones?limite=5`):\n")
    bloque([{k: e.get(k) for k in ("id", "creada", "canal", "ruta", "estado", "parada", "fallback", "duracion_ms")}
            for e in c.get(f"{base}/ejecuciones", params={"limite": 5}, headers=api).json()])

    salida = RAIZ / "evidencias" / f"base_{marca}.md"
    salida.write_text("\n".join(partes) + "\n", encoding="utf-8")
    print(f"\nEvidencia guardada en {salida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
