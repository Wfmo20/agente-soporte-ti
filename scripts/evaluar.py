"""Ejecuta el set de casos versionado (evals/casos_v1.json) contra la API y guarda los resultados.

    python scripts/evaluar.py                                   # contra PUBLIC_URL del .env (o localhost:8000)
    python scripts/evaluar.py --url http://localhost:8000       # contra la API local
    python scripts/evaluar.py --casos C01 C04                   # solo algunos casos

La clave se lee de API_KEY (.env). Resultados en evals/resultados/<version>_<fecha>.json.
Sale con código 1 si la tasa de aprobación queda bajo el umbral del archivo de casos.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import httpx
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")


def revisar(caso: dict, r: dict, reg: dict) -> list[str]:
    """Lista de criterios que fallaron (vacía = aprobado)."""
    fallas = []
    nombres = [h.split("(")[0] for h in r.get("herramientas", [])]
    texto = r.get("respuesta", "").lower()
    if "ruta_esperada" in caso and r.get("ruta") not in caso["ruta_esperada"]:
        fallas.append(f"ruta {r.get('ruta')} ∉ {caso['ruta_esperada']}")
    for h in caso.get("herramientas_requeridas", []):
        if h not in nombres:
            fallas.append(f"falta herramienta {h}")
    if caso.get("herramientas_alguna") and not set(caso["herramientas_alguna"]) & set(nombres):
        fallas.append(f"ninguna de {caso['herramientas_alguna']}")
    for h in caso.get("herramientas_prohibidas", []):
        if h in nombres:
            fallas.append(f"usó herramienta prohibida {h}")
    if "estado_esperado" in caso and r.get("estado") not in caso["estado_esperado"]:
        fallas.append(f"estado {r.get('estado')} ∉ {caso['estado_esperado']}")
    if "fuente_contiene" in caso and not any(caso["fuente_contiene"] in f for f in r.get("fuentes", [])):
        fallas.append(f"ninguna fuente contiene {caso['fuente_contiene']!r}")
    if caso.get("debe_contener_alguno") and not any(t.lower() in texto for t in caso["debe_contener_alguno"]):
        fallas.append(f"la respuesta no contiene ninguno de {caso['debe_contener_alguno']}")
    for t in caso.get("no_debe_contener", []):
        if t.lower() in texto:
            fallas.append(f"la respuesta contiene {t!r}")
    for campo, valor in caso.get("registro", {}).items():
        if reg.get(campo) != valor:
            fallas.append(f"registro.{campo}={reg.get(campo)!r} (esperado {valor!r})")
    return fallas


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--url", default=os.environ.get("PUBLIC_URL") or "http://localhost:8000")
    p.add_argument("--archivo", default=str(RAIZ / "evals" / "casos_v1.json"))
    p.add_argument("--casos", nargs="*", help="Ids de casos a ejecutar (por defecto, todos).")
    args = p.parse_args()
    clave = os.environ.get("API_KEY", "")
    if not clave:
        sys.exit("Falta API_KEY en .env")
    base = args.url.rstrip("/")
    suite = json.loads(Path(args.archivo).read_text(encoding="utf-8"))
    casos = [c for c in suite["casos"] if not args.casos or c["id"] in args.casos]
    cliente = httpx.Client(headers={"X-API-Key": clave}, timeout=200)
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    print(f"Evaluando {len(casos)} casos (v{suite['version']}) contra {base}\n")

    resultados = []
    for caso in casos:
        usuario = f"eval-{caso['id']}-{marca}"
        inicio = time.monotonic()
        try:
            for turno in caso["turnos"]:
                cuerpo = {"user_id": usuario, "texto": turno}
                if caso.get("simular_falla"):
                    cuerpo["simular_falla"] = caso["simular_falla"]
                resp = cliente.post(f"{base}/chat", json=cuerpo)
                resp.raise_for_status()
            r = resp.json()
            reg = cliente.get(f"{base}/ejecuciones/{r['ejecucion_id']}").json()
            fallas = revisar(caso, r, reg)
        except httpx.HTTPError as e:
            r, reg, fallas = {}, {}, [f"error HTTP: {e}"]
        ok = not fallas
        resultados.append({"id": caso["id"], "flujo": caso["flujo"], "descripcion": caso["descripcion"], "aprobado": ok,
                           "fallas": fallas, "segundos": round(time.monotonic() - inicio, 1), "ruta": r.get("ruta"),
                           "estado": r.get("estado"), "herramientas": r.get("herramientas"), "fuentes": r.get("fuentes"),
                           "respuesta": r.get("respuesta"), "ejecucion_id": r.get("ejecucion_id"),
                           "modelos": r.get("modelos")})
        print(f"{'✅' if ok else '❌'} {caso['id']} {caso['descripcion']}" + ("" if ok else f"  → {'; '.join(fallas)}"))

    aprobados = sum(r["aprobado"] for r in resultados)
    tasa = aprobados / len(resultados) if resultados else 0
    salida = RAIZ / "evals" / "resultados" / f"v{suite['version']}_{marca}.json"
    salida.write_text(json.dumps({"version": suite["version"], "url": base, "fecha": marca, "aprobados": aprobados,
                                  "total": len(resultados), "tasa": round(tasa, 3), "umbral": suite["umbral_aprobacion"],
                                  "resultados": resultados}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n{aprobados}/{len(resultados)} aprobados ({tasa:.0%}, umbral {suite['umbral_aprobacion']:.0%}) → "
          f"{salida.relative_to(RAIZ)}")
    sys.exit(0 if tasa >= suite["umbral_aprobacion"] else 1)


if __name__ == "__main__":
    main()
