# Evidencias

| Prueba de la pauta | Evidencia | Cómo repetirla |
|---|---|---|
| Dos recorridos, ReAct, A2A, seguridad, fallos, registro | `base_20261119_170602.md` | `python scripts/evidencias.py` |
| Evaluación (15 casos versionados) | `../evals/resultados/v1.0_20261119_162201.json` (15/15) | `python scripts/evaluar.py` |
| Pruebas automáticas sin modelo | `pytest.txt` | `pytest -v` (Postgres: `TEST_DATABASE_URL=… pytest tests/test_postgres.py`) |
| Telegram con voz (n8n) | `telegram_voz_*.png` (capturas) | nota de voz al bot |
| n8n A2A: encargo, ejecución y resultado | `n8n_notificador_*.png` (Executions) + aviso al técnico | caso C04 |
| Registro en el servicio desplegado | `render_logs_*.png` + `GET /ejecuciones/{id}` | cualquier `/chat` |
| Memoria persistente tras reinicio | `memoria_*.png` / salida de curl | README › Memoria persistente |

Las pruebas generadas (base y evaluación) se ejecutaron contra el servicio desplegado en Render el 19-11-2026.

_Pendiente: agregar las capturas (`*.png`) de Telegram, n8n Executions, logs de Render y memoria tras reinicio._
