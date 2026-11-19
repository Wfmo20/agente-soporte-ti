"""RAG documental: troceado de los manuales, índice y respaldo por palabras clave (sin llamar a Gemini)."""
import json

import pytest

from src.soporte import rag


def test_fragmentos_por_pregunta_con_ids_unicos():
    fragmentos = rag.fragmentar()
    ids = [f["id"] for f in fragmentos]
    assert len(ids) == len(set(ids))
    assert {f["sistema"] for f in fragmentos} == {"windows", "linux", "mac"}
    assert sum(f["sistema"] == "windows" for f in fragmentos) == 234  # el manual declara 234 preguntas
    assert all(f["texto"].startswith("### ") for f in fragmentos)


def test_indice_al_dia_con_los_manuales():
    if not rag.INDICE_JSON.exists():
        pytest.skip("Falta el índice: python scripts/indexar_manual.py")
    meta = json.loads(rag.INDICE_JSON.read_text(encoding="utf-8"))
    assert meta["huella"] == rag.huella(rag.fragmentar())


def test_falla_de_embeddings_usa_palabras_clave():
    r = rag.buscar("apt dice could not get lock al instalar", "linux", forzar_falla=True)
    assert r["modo"] == "palabras_clave" and "aviso" in r
    assert r["fragmentos"][0]["id"] == "linux:L4.1"
    assert r["fragmentos"][0]["fuente"].startswith("manuales/linux.md › L4.1")


def test_filtra_por_sistema():
    r = rag.buscar("olvidé mi contraseña", "macOS", forzar_falla=True)
    assert r["fragmentos"] and all(f["id"].startswith("mac:") for f in r["fragmentos"])
    assert rag.buscar("x", "android")["error"]
