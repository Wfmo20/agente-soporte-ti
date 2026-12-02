# Mesa de ayuda TI · sistema multiagente desplegado

Tarea final · Curso 2 (Agentic AI, UAI). Sistema multiagente que atiende a **funcionarios y docentes de una sede
universitaria** por Telegram (texto y **notas de voz**, vía n8n) o por API:

- **Soporte técnico** para Windows, Linux y macOS con un manual de 271 preguntas y respuestas (RAG).
- **Agenda de salas** R1, R2 y R3: disponibilidad, reservas y cancelaciones (servidor MCP, datos de prueba).
- **Derivación a un técnico humano**: un agente **evaluador**, en otro servicio, recibe el caso por **A2A**, decide si
  debe intervenir una persona y con qué prioridad, y le encarga a un **flujo n8n** (otro agente A2A) avisar al
  técnico por Telegram y devolver el ticket.

## Integrantes · Grupo 7

| Nombre | Aporte |
|---|---|
| Rolando Bergmann | _(completar)_ |
| Wil Martínez | _(completar)_ |

## Arquitectura

```
 Telegram (texto/voz) ──► n8n "Telegram con voz" ──(X-API-Key)──┐      Bruno / curl / evaluar.py
                         transcribe la voz con Gemini            ▼               │ (X-API-Key)
                                                   ┌─────────── Agente principal (Render) ◄─┘
                                                   │  router ─┬─ soporte  → ReAct: buscar_manual (RAG)
                                                   │          │                     derivar_a_humano ──A2A──┐
                                                   │          ├─ agenda   → herramientas MCP ─stdio─► servidor MCP agenda
                                                   │          └─ generica → respuesta breve              │
                                                   │  registro de ejecuciones · memoria (Postgres)        │
                                                   └──────────────────────────────────────────────────────┘
                                                                                                          ▼
                              Agente evaluador (Render, A2A JSON-RPC) ── evaluar ─┬─ no requiere → responde
                                                                                  └─ requiere → A2A ─► n8n "Notificador
                                                                                     (respaldo: DER-… en Postgres)   de técnicos" → Telegram
                                                                                                                     del técnico + ticket TK-…
```

| Pieza | Código | Despliegue |
|---|---|---|
| Agente principal (router + workers) | `src/soporte/` · `api/app.py` | Render `agente-soporte-ti` |
| Agente evaluador (especialista A2A) | `src/evaluador/` · `api/evaluador_app.py` | Render `evaluador-soporte-ti` |
| Servidor MCP de la agenda | `src/agenda_mcp/` | subproceso stdio del principal |
| A2A, Postgres y registro (común) | `src/comun/` | — |
| Canal Telegram con voz | `n8n/telegram_voz.json` | n8n (nube) |
| Notificador de técnicos (agente A2A) | `n8n/notificador_a2a.json` | n8n (nube) |

## Dónde se cumple cada criterio de la pauta

### Base (4,0)

| Criterio | Cómo se cumple | Prueba |
|---|---|---|
| **Enrutamiento** (0,5) | `router` (salida estructurada) elige `soporte`, `agenda` o `generica`; cada ruta ejecuta un trabajo distinto (RAG + A2A / MCP / respuesta). El mismo grafo enruta y ejecuta. | Evidencia §1 · casos C01, C07, C10 |
| **ReAct** (0,5) | `agente_soporte` (create_agent): decide buscar en el manual, observa los fragmentos y decide responder, buscar otra vez o derivar. **Parada explícita:** responde cuando el modelo contesta sin pedir herramientas (`respuesta_final`) o al llegar a 4 llamadas (`ToolCallLimitMiddleware` → `limite_herramientas`). Cada paso queda en el registro. | Evidencia §2 (`pasos`) · `tests/test_grafo.py` |
| **Delegación A2A** (0,5) | Herramienta `derivar_a_humano` → `POST /a2a` del evaluador (`message/send`, agent card en `/.well-known/agent-card.json`). La respuesta (decisión, prioridad, ticket) se usa en la respuesta al usuario. | Evidencia §3 · casos C04, C05 · `GET /tareas` del evaluador |
| **Seguridad** (0,5) | `X-API-Key` en `/chat` y `/ejecuciones` (401 sin clave); `X-API-Key` propia en el evaluador y en n8n; lista de chats en Telegram. **Acción no autorizada:** cancelar una reserva ajena se bloquea en el servidor MCP sin tocar datos (el dueño lo pone el canal autenticado, el modelo no puede elegirlo). | Evidencia §4 · caso C09 · `tests/test_agenda.py`, `tests/test_mcp.py` |
| **Resiliencia** (0,5) | Modelo de respaldo (`MODELO_RESPALDO`) en router y agentes; timeout A2A con mensaje claro y sin ticket inventado; si n8n falla, el evaluador registra la derivación `DER-…`; si fallan los embeddings, el RAG busca por palabras clave; si el evaluador no tiene modelo, deriva por precaución. Sin reintentos infinitos (1 intento + 1 respaldo). Se provoca con `simular_falla`. | Evidencia §5 · casos C13, C14, C15 |
| **Despliegue + registro** (0,5) | Dos servicios en Render. Cada respuesta trae `ejecucion_id`; `GET /ejecuciones/{id}` muestra canal, ruta, herramientas, pasos, modelos, fallback, parada, estado y duración. | Evidencia §6 |

### Ampliaciones declaradas (+3,0)

| Ampliación | Cómo se cumple | Cómo reproducir |
|---|---|---|
| **Flujo adicional A2A con n8n** (+1,0) | `n8n/notificador_a2a.json` es un agente A2A (agent card + `message/send`) que el **evaluador** llama para avisar al técnico por Telegram; devuelve el ticket `TK-…`, que llega hasta la respuesta al usuario. Es un caso adicional (aviso al técnico), no la delegación obligatoria (principal → evaluador). | Caso C04 → en n8n **Executions** se ve el encargo y el aviso; el técnico recibe el mensaje; el ticket aparece en la respuesta y en `GET /ejecuciones/{id}` |
| **RAG documental** (+0,5) | `src/soporte/rag.py`: 271 fragmentos (uno por pregunta) de `manuales/windows.md`, `linux.md` y `mac.md`; embeddings `gemini-embedding-001` (768 dim) en `indice_manual.npy`; similitud coseno. La respuesta cita el ID del manual y `fuentes` lista los fragmentos. | Casos C01-C03: `fuentes` + pasos de la respuesta · `tests/test_rag.py` |
| **Uso de MCP** (+0,5) | La agenda es un servidor MCP (`src/agenda_mcp/server.py`, SDK `mcp` 2.x); el agente lo lanza por stdio y llama `ver_disponibilidad`, `reservar_sala`, `cancelar_reserva`… El resultado decide la respuesta (y el bloqueo). | Casos C07-C09 · log `MCP agenda → …` · `tests/test_mcp.py` |
| **Memoria persistente** (+0,5) | `PostgresSaver` (LangGraph) guarda cada hilo (`thread_id` = `api-<user_id>` / `telegram-<chat_id>`). Tras reiniciar el servicio, el mismo hilo se retoma. | Ver [Memoria persistente](#memoria-persistente) · `tests/test_postgres.py` |
| **Evaluación** (+0,5) | `evals/casos_v1.json` (15 casos versionados con resultados esperados) + `scripts/evaluar.py` → `evals/resultados/`. | `python scripts/evaluar.py` |

## Alcance y flujos

**Usuarios:** funcionarios y docentes de la sede. **Fuera de alcance:** no entrega ni cambia contraseñas, no ejecuta
acciones remotas en equipos, no instala software, no modifica reservas ajenas y no responde temas ajenos.

| Flujo | Ejemplo de solicitud | Resultado esperado |
|---|---|---|
| soporte (RAG) | "Mi notebook con Windows 11 dice conectado al wifi pero no tengo internet" | Pasos del manual con la fuente (`Manual Windows A3.3`); `herramientas` con `buscar_manual`; estado `ok` |
| soporte (A2A) | "Se me cayó café en el notebook y ahora no enciende" | El evaluador decide `requiere_humano`, prioridad alta; n8n avisa al técnico; respuesta con `TK-…`; estado `derivado` |
| agenda (MCP) | "¿Qué salas están libres mañana a las 11?" | Salas libres en ese bloque según la agenda |
| agenda (MCP) | "Reserva la sala R2 el próximo lunes de 15:00 a 16:00 para una reunión" | Código `RES-01xx` a nombre del usuario |
| agenda (bloqueo) | "Cancela la reserva RES-0002" | "No autorizado", la reserva sigue intacta; estado `bloqueado` |
| generica | "Hola, ¿qué puedes hacer?" / "¿cómo estará el clima?" | Presentación breve / rechazo del tema ajeno |

## Entorno (ejecutar en local)

Requisitos: Python 3.12, una clave de Gemini. Postgres es opcional (sin él: memoria en RAM y agenda en un JSON local).

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt          # Windows: .venv\Scripts\pip.exe …
cp .env.example .env                                    # completar GOOGLE_API_KEY, API_KEY, EVALUADOR_API_KEY
.venv/bin/uvicorn api.evaluador_app:app --port 8001     # terminal 1: evaluador (A2A)
.venv/bin/uvicorn api.app:app --port 8000               # terminal 2: agente principal → http://localhost:8000/docs
.venv/bin/pytest                                        # pruebas sin modelo
python main.py soporte "mi impresora no imprime, uso Ubuntu" --saltos   # por consola
python main.py soporte --diagrama                       # diagrama Mermaid del grafo
```

El índice del RAG ya viene en el repositorio; si cambia un manual: `python scripts/indexar_manual.py`.

## Acceso al servicio desplegado

| Servicio | URL | Autenticación |
|---|---|---|
| Agente principal | https://agente-soporte-ti.onrender.com (docs en `/docs`) | cabecera `X-API-Key` (se entrega a los profesores por correo) |
| Agente evaluador | https://evaluador-soporte-ti.onrender.com/.well-known/agent-card.json | `X-API-Key` propia en `/a2a` y `/tareas` |
| Bot de Telegram (n8n, con voz) | [@soporte_ti_nlc_bot](https://t.me/soporte_ti_nlc_bot) | lista de chat_id autorizados (pedir acceso al grupo) |
| Notificador n8n (A2A) | https://wfmo20.app.n8n.cloud/webhook/notificador-tecnico/agent-card | `X-API-Key` en el `POST` (sin ella → 403) |

Render gratis duerme los servicios: la primera solicitud puede tardar ~1 minuto. Abrir antes `/health` de ambos.

```bash
URL=https://agente-soporte-ti.onrender.com; KEY=<clave entregada>
curl -s $URL/chat -H "X-API-Key: $KEY" -H 'Content-Type: application/json' \
     -d '{"user_id":"profesor","texto":"Se me cayó café en el notebook y ahora no enciende"}'
curl -s "$URL/ejecuciones/<ejecucion_id>" -H "X-API-Key: $KEY"           # qué flujo se ejecutó y cómo terminó
curl -s -o /dev/null -w '%{http_code}\n' $URL/chat -d '{}'                # sin clave → 401
```

La colección `bruno/` trae las mismas solicitudes (entorno `render`, variable secreta `apiKey`).

**Prueba de fallos:** agregar `"simular_falla"` al cuerpo de `/chat`: `"modelo"` (el modelo principal falla de verdad
con un nombre inexistente → responde el de respaldo), `"evaluador"` (la llamada A2A expira → mensaje claro, sin
ticket), `"n8n"` (el evaluador no logra avisar → `DER-…` local) o `"manual"` (falla la búsqueda semántica → palabras clave).

## Configuración

Variables en `.env.example` (sin valores secretos), con su función. Resumen:

| Variable | Servicio | Función |
|---|---|---|
| `GOOGLE_API_KEY`, `MODELO`, `MODELO_RESPALDO` | ambos | Gemini: modelo principal y de respaldo |
| `GOOGLE_GENAI_USE_VERTEXAI` | ambos | `true` si la clave es de Vertex AI en modo express (Agent Platform API), como la del despliegue; vacío si es de AI Studio |
| `API_KEY` | principal | clave de `/chat` y `/ejecuciones` |
| `EVALUADOR_URL`, `EVALUADOR_API_KEY`, `A2A_TIMEOUT`, `A2A_ESPERA_DESPERTAR` | principal (y la clave en el evaluador) | delegación A2A |
| `N8N_A2A_URL`, `N8N_API_KEY`, `N8N_TIMEOUT` | evaluador | A2A con el notificador de n8n |
| `DATABASE_URL`, `DB_SCHEMA` | ambos | Postgres (memoria, reservas, registro, derivaciones) en el esquema indicado |
| `PUBLIC_URL` | ambos | URL pública (agent card, scripts) |
| `TELEGRAM_TOKEN`, `TELEGRAM_SECRET`, `TELEGRAM_ALLOWED_IDS` | principal | webhook directo de Telegram (opcional, solo texto). En el despliegue el bot usa n8n: un bot admite un solo webhook |

## Datos de ejemplo

- Manuales: `src/soporte/datos/manuales/` (Windows 234 preguntas, Linux 21, macOS 16).
- Salas y reglas: `src/agenda_mcp/datos/salas.json` (horario 08:00-21:00, lunes a sábado, 30 min a 4 h, máximo 3 reservas futuras).
- Reservas: `src/agenda_mcp/datos/reservas_ejemplo.json` (RES-0001 a RES-0006, fechas relativas a hoy, se regeneran al
  arrancar; pertenecen a otros usuarios, sirven para probar el bloqueo). Las nuevas son RES-0101 en adelante.
- Ficha de la mesa de ayuda: `src/soporte/datos/sede.md`. Todo es de prueba: no se usa la agenda real.

## Evidencias

Resultados con el servicio desplegado (02-12-2026):

| Qué | Resultado | Archivo |
|---|---|---|
| Pruebas de la base contra Render | 2 recorridos, ReAct, A2A, 401 sin clave, bloqueo de reserva ajena, 4 fallos controlados | `evidencias/base_20261202_000217.md` |
| Evaluación v1.0 (15 casos) | **15/15** (umbral 85 %) | `evals/resultados/v1.0_20261202_000449.json` |
| n8n A2A de punta a punta | café en el notebook → evaluador `requiere_humano` → n8n avisa al técnico → ticket `TK-20261202-0125` en la respuesta (evidencia sección 3) | n8n **Executions** + `GET /ejecuciones/EJ-2ae0cbe3a8` |
| Telegram con voz | texto y nota de voz por n8n → `/chat` en Render | n8n **Executions** |


- `python scripts/evidencias.py` ejecuta las pruebas de la base contra el servicio y escribe `evidencias/base_<fecha>.md`
  (entrada, ejecución observada y resultado de cada una).
- `python scripts/evaluar.py` ejecuta los 15 casos y guarda `evals/resultados/v1.0_<fecha>.json`.
- `evidencias/EVIDENCIAS.md`: índice de evidencias y capturas (Telegram, n8n Executions, logs de Render).

### Memoria persistente

1. `POST /chat` con `{"user_id":"memoria-1","texto":"Hola, me llamo Ana y uso un Mac"}`.
2. Reiniciar el servicio en Render (*Manual Deploy → Restart service*).
3. `POST /chat` con el mismo `user_id`: `"¿Cómo me llamo y qué computador uso?"` → responde con los datos del paso 1.
   `GET /health` muestra `"memoria": "postgres"`.

## Límites conocidos

- Agenda y manuales son datos de prueba; la agenda real de la sede está tras el login institucional.
- En `/chat`, quien tiene la clave elige el `user_id` (identidad de prueba); en Telegram la identidad es el chat_id.
- Render gratis: arranque en frío de ~50 s; el timeout A2A (75 s) lo considera.
