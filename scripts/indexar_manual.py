"""Arma el índice del RAG: embeddings de cada pregunta de los manuales (Windows, Linux, macOS).

    python scripts/indexar_manual.py

Escribe src/soporte/datos/indice_manual.npy (vectores) e indice_manual.json (metadatos y huella del contenido).
Volver a ejecutarlo cada vez que cambie un manual (el agente avisa en el log si el índice quedó desactualizado).
"""
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import numpy as np  # noqa: E402
from dotenv import load_dotenv  # noqa: E402

load_dotenv(RAIZ / ".env")

from src.soporte import rag  # noqa: E402

LOTE = 100  # textos por llamada a Gemini

fragmentos = rag.fragmentar()
print(f"{len(fragmentos)} fragmentos: " + ", ".join(f"{s} {sum(f['sistema'] == s for f in fragmentos)}" for s in rag.MANUALES))
partes = []
for inicio in range(0, len(fragmentos), LOTE):
    lote = fragmentos[inicio:inicio + LOTE]
    partes.append(rag.embeddings([f"{f['titulo']}\n{f['texto']}" for f in lote], "RETRIEVAL_DOCUMENT"))
    print(f"  embeddings {inicio + len(lote)}/{len(fragmentos)}")
    time.sleep(1)
vectores = np.vstack(partes)
np.save(rag.INDICE_NPY, vectores)
rag.INDICE_JSON.write_text(json.dumps({
    "modelo": rag.MODELO_EMBEDDINGS, "dimensiones": rag.DIMENSIONES, "huella": rag.huella(fragmentos),
    "fragmentos": [{"id": f["id"], "fuente": f["fuente"], "titulo": f["titulo"]} for f in fragmentos],
}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Índice listo: {vectores.shape} → {rag.INDICE_NPY.relative_to(RAIZ)}")
