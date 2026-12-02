# Evidencias

| Prueba de la pauta | Evidencia | Cómo repetirla |
|---|---|---|
| Dos recorridos, ReAct, A2A, seguridad, fallos, registro | `base_20261202_000217.md` | `python scripts/evidencias.py` |
| Evaluación (15 casos versionados) | `../evals/resultados/v1.0_20261202_000449.json` (15/15) | `python scripts/evaluar.py` |
| Pruebas automáticas sin modelo | `pytest.txt` | `pytest -v` (Postgres: `TEST_DATABASE_URL=… pytest tests/test_postgres.py`) |
| Telegram con voz (n8n) | `n8n_telegram_texto.jpg` (ruta texto), `n8n_telegram_voz.jpg` (ruta voz: descarga → transcripción Gemini → /chat), `n8n_telegram_voz_respuesta.jpg` (respuesta con «🎤 Entendí») | nota de voz al bot |
| n8n A2A: encargo, ejecución y resultado | `n8n_notificador_flujo.jpg` (encargo POST → validar → aviso Telegram → respuesta A2A) y `n8n_notificador_detalle.jpg` (Task A2A `completed` con ticket `TK-20261119-0066`); ejecución más reciente: `TK-20261202-0125` en `base_20261202_000217.md` sección 3 | caso C04 |
| Registro en el servicio desplegado | `render_logs_registro.jpg` (una línea `EJ-…` por ejecución: ruta, estado, parada, herramientas, modelos) + `render_deploys.jpg` | cualquier `/chat` |
| Memoria persistente tras reinicio | `memoria_20261119.md` (mismo hilo respondido por otra instancia tras redespliegue) | README › Memoria persistente |

Las pruebas generadas (base y evaluación) se ejecutaron contra el servicio desplegado en Render el 19-11-2026.
