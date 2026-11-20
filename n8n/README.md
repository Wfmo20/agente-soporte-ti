# Flujos de n8n

Dos flujos para importar en n8n (nube). Cada uno usa credenciales de n8n (cifradas): ninguna clave queda en los JSON.

| Archivo | Qué hace | Rol en la pauta |
|---|---|---|
| `telegram_voz.json` | Bot de Telegram con **texto y notas de voz**: transcribe la voz con Gemini y llama a `/chat` del agente principal. | Canal de usuario (voz) |
| `notificador_a2a.json` | **Agente A2A** que avisa al técnico por Telegram y devuelve un ticket `TK-AAAAMMDD-NNNN`. Lo llama el agente evaluador. | Ampliación "Flujo adicional A2A con n8n" |

## 1. Telegram con voz → /chat

```
Telegram Trigger ─┬─► Despertar evaluador (GET /health, 2 s, ignora errores)
                 └─► Autorizar y clasificar ─► Según el tipo ─┬─ texto ─► Texto escrito ──────────────────────────┐
                                                             ├─ voz ───► Descargar audio ─► Audio a base64 ─►     │
                                                             │           Transcribir con Gemini ─► Texto de la voz ┤
                                                             └─ no_autorizado ─► Responder no autorizado          │
                     Mensaje para el agente ◄─────────────────────────────────────────────────────────────────────┘
                       └─► Llamar al agente (/chat) ─┬─► Responder            ("🎤 Entendí: «…»" + respuesta)
                                                     └─► Responder error     (servicio caído o sin respuesta)
```

1. **Bot:** en Telegram, @BotFather → `/newbot` → copia el token (un bot propio para este proyecto).
2. **Importar:** *Create workflow* → menú `⋯` → **Import from File** → `n8n/telegram_voz.json`.
3. **Credenciales** (nodos en rojo → *Credential* → *Create new*):

   | Nodo(s) | Tipo | Valor |
   |---|---|---|
   | Telegram Trigger, Descargar audio, Responder… | **Telegram API** | token del bot |
   | Transcribir con Gemini | **Header Auth** | Name `x-goog-api-key` · Value: `GOOGLE_API_KEY` (clave Vertex AI express: endpoint `aiplatform.googleapis.com`) |
   | Llamar al agente (/chat) | **Header Auth** | Name `X-API-Key` · Value: `API_KEY` del servicio principal |

   - Usa la **misma** credencial *Telegram API* (la del bot nuevo) en **todos** los nodos de Telegram: si un nodo
     queda con la de otro bot, Telegram responde `chat not found`.
   - Las dos *Header Auth* son **credenciales distintas** (`x-goog-api-key` y `X-API-Key`): no reutilizar la misma.
4. **Autorizados:** nodo **Autorizar y clasificar** → reemplaza `PEGA_AQUI_TU_CHAT_ID` (varios: `['111', '222']`).
   Si no sabes tu chat_id, escríbele al bot: te responde "Tu chat_id es …".
   El nodo **Despertar evaluador** existe porque Render gratis duerme los servicios: las llamadas A2A del agente
   principal (también en Render) recibían 502 sin despertar al evaluador; este GET externo lo despierta mientras
   el agente procesa el mensaje.
5. Revisa la URL del nodo **Llamar al agente (/chat)** (la de Render) → **Save** → **Active**.

## 2. Notificador de técnicos (agente A2A)

```
POST /webhook/notificador-tecnico  (Header Auth X-API-Key)
  └─► Validar encargo (JSON-RPC message/send, arma ticket y aviso) ─► ¿Encargo válido?
        ├─ sí ─► Avisar al técnico (Telegram) ─┬─ ok    ─► Respuesta A2A completada ─┐
        │                                      └─ error ─► Respuesta A2A fallida  ───┤─► Responder al evaluador
        └─ no ─► Error JSON-RPC ─────────────────────────────────────────────────────┘
GET /webhook/notificador-tecnico/agent-card ─► Armar tarjeta ─► Responder tarjeta
```

1. **Importar** `n8n/notificador_a2a.json`.
2. **Credenciales:**
   - **Encargo A2A (POST)** → *Header Auth*: Name `X-API-Key` · Value: una clave nueva larga (= `N8N_API_KEY` del evaluador).
   - **Avisar al técnico (Telegram)** → la misma *Telegram API* del bot del punto 1.
3. **Técnico:** nodo **Validar encargo** → reemplaza `PEGA_AQUI_CHAT_ID_DEL_TECNICO` por el chat_id del técnico
   (debe haberle escrito `/start` al bot).
4. **Save** → **Active**. Copia la **Production URL** del nodo *Encargo A2A (POST)*
   (`https://<tu-cuenta>.app.n8n.cloud/webhook/notificador-tecnico`):
   - En Render, servicio **evaluador-soporte-ti** → Environment: `N8N_A2A_URL` = esa URL y `N8N_API_KEY` = la clave del paso 2.
   - En el nodo **Armar tarjeta**, reemplaza `PEGA_AQUI_LA_PRODUCTION_URL_DEL_WEBHOOK_POST` por esa URL.

### Probar el notificador solo

```bash
curl -s https://<tu-cuenta>.app.n8n.cloud/webhook/notificador-tecnico \
  -H 'X-API-Key: <N8N_API_KEY>' -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":"1","method":"message/send","params":{"message":{"role":"user","messageId":"m1",
       "parts":[{"kind":"text","text":"Caso de prueba"},{"kind":"data","data":{"usuario":"prueba","resumen":"Proyector R3 sin imagen",
       "prioridad":"critica","categoria":"sala_clases"}}]}}}'
```

Respuesta esperada: `result.status.state = "completed"` y una parte `data` con `ticket`; el técnico recibe el aviso.

### Probar de punta a punta

Escribe al bot (o envía a `/chat`): "Se me cayó café en el notebook y ahora no enciende".

1. El agente principal delega al evaluador (A2A).
2. El evaluador decide `requiere_humano` y encarga el aviso a n8n (A2A).
3. n8n avisa al técnico y devuelve el ticket.
4. El usuario recibe la respuesta con el `TK-…`.

En n8n → **Executions** quedan el encargo recibido y el aviso enviado. Si n8n está apagado, el evaluador usa su
respaldo (`DER-…`) y el usuario igual recibe una respuesta clara.
