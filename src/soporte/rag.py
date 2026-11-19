"""RAG documental sobre los manuales de soporte (Windows, Linux y macOS).

- Fragmentos: una pregunta del manual por fragmento (cada `### <ID> — <título>`), con su sección como metadato.
- Índice: embeddings de Gemini (gemini-embedding-001, 768 dimensiones) guardados en datos/indice_manual.npy
  (vectores) y datos/indice_manual.json (metadatos). Se arma con: python scripts/indexar_manual.py
- Búsqueda: similitud coseno con la consulta. Si Gemini no responde (o falta el índice), se usa una búsqueda
  por palabras clave como respaldo y se informa el modo usado: nunca se inventa contenido.
"""
import hashlib
import json
import logging
import math
import os
import re
from collections import Counter
from pathlib import Path

import numpy as np

from src.comun.db import norm

log = logging.getLogger("uvicorn.error")
DATOS = Path(__file__).resolve().parent / "datos"
MANUALES = {"windows": "windows.md", "linux": "linux.md", "mac": "mac.md"}
INDICE_JSON = DATOS / "indice_manual.json"
INDICE_NPY = DATOS / "indice_manual.npy"
MODELO_EMBEDDINGS = "gemini-embedding-001"
DIMENSIONES = 768
LARGO_EMBEDDING = 6000  # caracteres por fragmento que se envían a embeddings
LARGO_RESPUESTA = 1800  # caracteres por fragmento que se devuelven al agente

_PREGUNTA = re.compile(r"^### ([A-Z]\d+\.\d+) — (.+)$")


def fragmentar() -> list[dict]:
    """Corta cada manual por pregunta (H3 con ID). Ignora encabezados dentro de bloques de código y apéndices."""
    fragmentos = []
    for sistema, archivo in MANUALES.items():
        seccion, actual, en_codigo = "", None, False
        for linea in (DATOS / "manuales" / archivo).read_text(encoding="utf-8").splitlines():
            if linea.startswith("```"):
                en_codigo = not en_codigo
            if not en_codigo:
                if linea.startswith("# APÉNDICE"):
                    break
                if linea.startswith("## "):
                    seccion = linea[3:].strip()
                m = _PREGUNTA.match(linea)
                if m or (linea.startswith("## ") and actual):
                    if actual:
                        fragmentos.append(actual)
                    actual = None
                if m:
                    actual = {"id": f"{sistema}:{m.group(1)}", "sistema": sistema, "fuente": f"manuales/{archivo}",
                              "seccion": seccion, "titulo": f"{m.group(1)} — {m.group(2).strip()}", "lineas": [linea]}
                    continue
            if actual:
                actual["lineas"].append(linea)
        if actual:
            fragmentos.append(actual)
    for f in fragmentos:
        f["texto"] = "\n".join(f.pop("lineas")).strip().rstrip("-").strip()
    return fragmentos


def huella(fragmentos: list[dict]) -> str:
    """Hash del contenido: si cambia un manual, el índice queda desactualizado."""
    return hashlib.sha256("".join(f["id"] + f["texto"] for f in fragmentos).encode()).hexdigest()[:16]


# ---------- Embeddings ----------

_cache: dict = {}


def _cliente():
    """Un solo cliente por proceso (si se crea uno por llamada, se cierra antes de usarlo)."""
    if "cliente" not in _cache:
        from google import genai
        from google.genai import types

        _cache["cliente"] = genai.Client(http_options=types.HttpOptions(timeout=15_000))  # milisegundos
    return _cache["cliente"]


def embeddings(textos: list[str], tarea: str) -> np.ndarray:
    """Vectores normalizados (para que el producto punto sea la similitud coseno)."""
    from google.genai import types

    respuesta = _cliente().models.embed_content(
        model=MODELO_EMBEDDINGS, contents=[t[:LARGO_EMBEDDING] for t in textos],
        config=types.EmbedContentConfig(task_type=tarea, output_dimensionality=DIMENSIONES))
    vectores = np.array([e.values for e in respuesta.embeddings], dtype=np.float32)
    return vectores / np.linalg.norm(vectores, axis=1, keepdims=True)


# ---------- Índice ----------

def _indice() -> tuple[list[dict], np.ndarray | None]:
    """(fragmentos, vectores). Sin índice o con índice desactualizado, vectores = None (modo palabras clave)."""
    if "indice" not in _cache:
        fragmentos, vectores = fragmentar(), None
        try:
            meta = json.loads(INDICE_JSON.read_text(encoding="utf-8"))
            if meta["huella"] != huella(fragmentos):
                log.warning("El índice del manual está desactualizado: ejecuta scripts/indexar_manual.py")
            else:
                vectores = np.load(INDICE_NPY)
        except FileNotFoundError:
            log.warning("No existe el índice del manual: búsqueda solo por palabras clave")
        _cache["indice"] = (fragmentos, vectores)
    return _cache["indice"]


def _palabras(texto: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", norm(texto)) if len(w) > 2]


def _por_palabras(consulta: str, fragmentos: list[dict]) -> list[float]:
    """Puntaje tipo TF-IDF simple (respaldo cuando no hay embeddings)."""
    terminos = set(_palabras(consulta))
    documentos = [Counter(_palabras(f["titulo"] + " " + f["texto"])) for f in fragmentos]
    total = len(documentos)
    idf = {t: math.log((total + 1) / (1 + sum(1 for d in documentos if t in d))) + 1 for t in terminos}
    return [sum(idf[t] * (1 + math.log(d[t])) for t in terminos if t in d) for d in documentos]


def buscar(consulta: str, sistema: str = "", k: int = 4, forzar_falla: bool = False) -> dict:
    """Los k fragmentos más parecidos a la consulta, con su fuente y puntaje."""
    fragmentos, vectores = _indice()
    sistema = norm(sistema).replace("macos", "mac").replace("ubuntu", "linux")
    candidatos = [i for i, f in enumerate(fragmentos) if not sistema or f["sistema"] == sistema]
    if not candidatos:
        return {"error": f"Sistema '{sistema}' no reconocido: usa windows, linux o mac.", "fragmentos": []}

    modo, aviso = "semantico", None
    try:
        if vectores is None:
            raise RuntimeError("índice no disponible")
        if forzar_falla or os.environ.get("SIMULAR_FALLA_EMBEDDINGS") == "1":
            raise TimeoutError("falla simulada del servicio de embeddings")
        q = embeddings([consulta], "RETRIEVAL_QUERY")[0]
        puntajes = (vectores[candidatos] @ q).tolist()
    except Exception as e:  # noqa: BLE001  — cualquier falla de Gemini activa el respaldo
        log.warning("Búsqueda semántica no disponible (%s): respaldo por palabras clave", e)
        modo, aviso = "palabras_clave", "La búsqueda semántica falló; se usó búsqueda por palabras clave."
        puntajes = _por_palabras(consulta, [fragmentos[i] for i in candidatos])

    orden = sorted(zip(candidatos, puntajes), key=lambda x: x[1], reverse=True)[:k]
    resultado = {"modo": modo, "fragmentos": [
        {"id": fragmentos[i]["id"], "fuente": f"{fragmentos[i]['fuente']} › {fragmentos[i]['titulo']}",
         "puntaje": round(float(p), 3), "texto": fragmentos[i]["texto"][:LARGO_RESPUESTA]}
        for i, p in orden if p > 0]}
    if aviso:
        resultado["aviso"] = aviso
    return resultado
