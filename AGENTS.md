# AGENTS.md · Reglas del proyecto

Proyecto en **Python 3.12** con entorno virtual `.venv`. Configuración en `.env` (copiar desde `.env.example`);
**nunca** poner claves ni valores reales en el código.

## Estructura

```
src/{nombre_agente}/      ← un agente por carpeta: soporte/ (principal) y evaluador/ (especialista A2A)
  graph.py                    el grafo (solo nodos, aristas y flujo)
  prompts.py                  un prompt por cada nodo
  tools.py                    las herramientas del agente
src/agenda_mcp/           ← servidor MCP de la agenda de salas (no es un agente)
src/comun/                ← Postgres, registro de ejecuciones y cliente/servidor A2A
api/app.py                ← la API del agente principal (FastAPI)
api/evaluador_app.py      ← el servicio A2A del evaluador (segundo servicio en Render)
evals/                    ← casos de evaluación versionados y sus resultados
n8n/                      ← flujos de n8n (Telegram con voz, notificador A2A)
main.py                   ← punto de entrada por consola
scripts/                  ← scripts sueltos
tests/                    ← pruebas (pytest)
Procfile · .python-version · requirements.txt   ← despliegue en Render
```

## Reglas

1. **Agentes:** cada agente va en `src/{nombre_agente}/` con `graph.py`, `prompts.py` y `tools.py`.
   - Cada nodo tiene **su propio prompt** en `prompts.py`.
   - **Nada de reglas ni prompts dentro de `graph.py`**: el grafo solo arma el flujo e importa los prompts.
2. **Ejecución por consola**, siempre desde la raíz del proyecto:
   - `python main.py {nombre_agente} "mensaje"` → ejecuta el agente con ese mensaje.
   - Flag `--saltos` → además imprime los nodos por los que pasó el grafo.
   - Flag `--diagrama` → imprime el diagrama Mermaid del grafo **sin ejecutarlo**.
3. **API:** el agente principal va en `api/app.py` y el evaluador en `api/evaluador_app.py`:
   `uvicorn api.app:app --reload --port 8000` · `uvicorn api.evaluador_app:app --reload --port 8001`
4. **Scripts sueltos** en `scripts/`; **pruebas** en `tests/` y se ejecutan con `pytest`.
5. **Render:** `render.yaml` define los dos servicios (blueprint).
   - `Procfile` con: `web: uvicorn api.app:app --host 0.0.0.0 --port $PORT`
   - `.python-version` con: `3.12`
   - `requirements.txt` **siempre actualizado**: después de instalar algo, ejecutar
     `.venv/bin/python -m pip freeze > requirements.txt` (Windows: `.venv\Scripts\python.exe -m pip freeze > requirements.txt`)
     y quitar `pytest`, `pluggy` e `iniconfig`: las herramientas de desarrollo van en `requirements-dev.txt`.
6. **`.gitignore`** con: `.env`, `.venv`, `__pycache__`, `.langgraph_api` y `.datos_locales`.
7. **Manuales:** si cambia un archivo de `src/soporte/datos/manuales/`, volver a ejecutar `python scripts/indexar_manual.py`.

## Variables de entorno (`.env`)

Ver `.env.example`: cada variable trae su comentario (para qué sirve y en qué servicio va).
