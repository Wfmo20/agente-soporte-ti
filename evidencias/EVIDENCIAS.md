# Evidencias

| Prueba de la pauta | Evidencia | Cómo repetirla |
|---|---|---|
| Dos recorridos, ReAct, A2A, seguridad, fallos, registro | `base_<fecha>.md` (generado) | `python scripts/evidencias.py` |
| Evaluación (15 casos versionados) | `../evals/resultados/v1.0_<fecha>.json` | `python scripts/evaluar.py` |
| Pruebas automáticas sin modelo | `pytest.txt` | `pytest -v` (Postgres: `TEST_DATABASE_URL=… pytest tests/test_postgres.py`) |
| Telegram con voz (n8n) | `telegram_voz_*.png` (capturas) | nota de voz al bot |
| n8n A2A: encargo, ejecución y resultado | `n8n_notificador_*.png` (Executions) + aviso al técnico | caso C04 |
| Registro en el servicio desplegado | `render_logs_*.png` + `GET /ejecuciones/{id}` | cualquier `/chat` |
| Memoria persistente tras reinicio | `memoria_*.png` / salida de curl | README › Memoria persistente |

_Pendiente: generar con el servicio desplegado y agregar las capturas._
