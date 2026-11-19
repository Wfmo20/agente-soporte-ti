---
creado: 2026-10-02
tags:
  - windows
  - soporte-ti
  - troubleshooting
  - rag
  - manual
tipo: manual
sistema-operativo: Windows 10 / Windows 11 / Windows Server 2019-2025
idioma: es
---

# Manual de Preguntas y Respuestas: Resolución de Problemas en Windows

**Alcance:** Nivel Básico · Nivel Intermedio · Nivel Experto
**Público objetivo:** usuarios finales, técnicos de soporte nivel 1/2 y administradores de sistemas.
**Plataformas cubiertas:** Windows 10, Windows 11, Windows Server 2019/2022/2025. Cuando una instrucción varía entre versiones, se indica explícitamente.

---

## Cómo debe usar este documento un agente RAG

### Estructura del documento

| Nivel de encabezado | Qué contiene | Recomendación de troceado (*chunking*) |
|---|---|---|
| `#` (H1) | Parte A / Parte B / Parte C / Apéndices | No trocear por H1: los fragmentos serían gigantes |
| `##` (H2) | Bloque temático (`A1. Arranque y inicio de sesión`) | Usar solo como **metadato de sección** |
| `###` (H3) | **Una pregunta completa** (`A1.4 — Cómo iniciar en modo seguro`) | **Trocear por H3** (recomendado). Máximo ~1 por fragmento |

**Formato de cada entrada (H3):**

```text
### <ID> — <Título de la pregunta>
**P:** <la pregunta, en palabras del usuario>
**R:** <respuesta directa / resumen>          (o empieza directamente con **Pasos:**, **Causas:**, **Errores:**…)
**Pasos:** <procedimiento numerado>
**Comandos:** <bloque de código con PowerShell/CMD>
**Advertencia / Notas / Verificación:** <impacto y validación>
```

- **`<ID>`** es estable y citable: `A3.1`, `B10.2`, `C1.3`. Úsalo para referencias cruzadas y para depurar qué fragmento respondió.
- **`**P:**`** contiene la reformulación de la pregunta con los términos que usaría el usuario: inclúyelo en la búsqueda.
- **`**R:**`** es la respuesta; si no aparece, la respuesta continúa en la etiqueta que siga (`**Pasos:**`, `**Causas:**`, `**Errores:**`, `**Reglas:**`, tabla…).
- Los **bloques de código** contienen comandos literales: repítelos sin modificar.
- Los **apéndices 1–3** (índice, glosario de sinónimos, códigos de error) **no son respuestas**: son material de *query expansion*. Úsalos para ampliar la consulta y derivar al ID correcto, y **cita la sección correspondiente**, no el apéndice.

Este manual contiene **234 preguntas y respuestas** en 3 niveles. Un fragmento recuperado debe poder responder por sí solo, sin consultar otros fragmentos.

### Reglas de recuperación y respuesta

1. **Detecta el nivel del usuario** antes de responder:
   - Si el usuario pide "paso a paso", "sin usar comandos", "explícame simple", "soy nuevo" → responde con el **Nivel Básico**.
   - Si el usuario menciona "servicio", "política de grupo", "registro", "DISM", "driver", "partición", "administrador de tareas" → responde con el **Nivel Intermedio**.
   - Si el usuario menciona "eventos", "minidump", "WinDbg", "ETW", "GPO", "WSL", "AppLocker", "WSUS", "Kerberos", "imagen WIM" → responde con el **Nivel Experto**.
   - Si no está claro, empieza por el Nivel Básico y ofrece ampliar a Intermedio o Experto.
2. **No mezcles niveles en una misma respuesta.** Da la respuesta del nivel detectado y, si el usuario insiste o el problema lo requiere, añade al final "Ampliación para nivel experto".
3. **Reproduce los comandos tal cual.** Respeta mayúsculas, sangrías y el carácter `|`. Indica siempre si el símbolo del sistema o PowerShell debe ejecutarse **como administrador**.
4. **Advertencia de seguridad antes de acciones destructivas.** Antes de cualquier comando que borre, formatee, sobrescriba o desactive seguridad (restablecer red, `clean`, `format`, borrar perfiles, desactivar Defender, editar el registro, desactivar BitLocker), advierte explícitamente: *«Esto puede causar pérdida de datos / debilitar la seguridad. Procede solo si comprendes el impacto»*.
5. **Orden de diagnóstico por defecto:** (a) confirmar el síntoma exacto, (b) reproducción, (c) cambios recientes, (d) aislamiento (¿falla en otro usuario/red/dispositivo?), (e) diagnóstico no intrusivo, (f) solución, (g) verificación, (h) prevención.
6. **Si la pregunta no coincide con ninguna entrada**, responde con el procedimiento genérico de diagnóstico de la sección *"Procedimiento maestro de diagnóstico"* más abajo y pide al usuario: mensaje de error exacto, captura, versión de Windows (`winver`), y qué cambió antes del fallo.
7. **Nunca inventes rutas, claves de registro o parámetros.** Si un valor no aparece en el manual, dilo y sugiere verificarlo en el equipo.

### Procedimiento maestro de diagnóstico (usar cuando no haya coincidencia exacta)

1. Pregunta: ¿cuál es el mensaje de error literal?, ¿desde cuándo?, ¿qué cambió (actualización, software nuevo, hardware nuevo)?, ¿se reproduce siempre?
2. Identifica el ámbito: un usuario / todos los usuarios / un equipo / toda la red / toda la organización.
3. Recopila datos básicos: `winver`, `msinfo32`, `ipconfig /all`, `Get-ComputerInfo` (PowerShell).
4. Aplica la menor intervención posible primero (reinicio, cambio de configuración, restablecimiento de un servicio).
5. Escala por capas: aplicación → usuario → equipo → red → organización.
6. Documenta la causa raíz y la solución aplicada.

---

# PARTE A — NIVEL BÁSICO

**Perfil:** usuario final sin conocimientos de command prompt. Todo se explica con rutas visibles, pasos con clics y aplicaciones de Windows incluidas. Solo se usan comandos cuando es inevitable, siempre con instrucciones de cómo abrirlo.

**Cómo abrir una aplicación en este nivel:** pulsa la tecla `Windows`, escribe el nombre y pulsa `Enter`. **Para ejecutar como administrador:** escribe el nombre, pulsa `Ctrl+Mayús+Enter` y acepta el aviso de Control de Cuentas de Usuario (UAC).

---

## A1. Arranque y inicio de sesión

### A1.1 — El equipo no enciende o se queda en pantalla negra

**P:** Enciendo el portátil/escritorio y la pantalla queda negra, sin el logotipo de Windows.

**R:** Diferencia tres casos: (1) **no hay señal de vídeo** → problema de monitor/cable/tarjeta; (2) **sí hay luz y ventiladores pero nada en pantalla** → problema de arranque o memoria; (3) **aparece el logotipo y luego pantalla negra** → problema de Windows o controlador de vídeo.
**Pasos:**
1. Desconecta todo lo externo (USB, dock, segundo monitor, impresora) salvo teclado y monitor. Muchos equipos no arrancan por un dispositivo USB defectuoso.
2. Apaga, desconecta la corriente (en portátiles: retira la batería si es extraíble) y espera 30 segundos. Vuelve a conectar y enciende.
3. Si no aparece el logotipo: prueba otro cable/monitor. En portátiles, prueba un monitor externo para descartar la pantalla.
4. Si escuchas pitidos o el LED de alerta parpadea en patrón, consulta el manual del fabricante: son códigos de hardware (RAM, GPU, placa).
5. Si el logotipo aparece pero Windows no carga: ve a **A1.4 (arranque en seguridad)** o **A1.5 (reparación de inicio)**.
6. Si todo falla, lleva a soporte con la descripción exacta de lo que ocurre y los pitidos/LED.

**Causas típicas:** cable suelto, monitor en la fuente equivocada, RAM mal asentada, SSD desconectado, sobrecalentamiento, fuente de alimentación dañada.

### A1.2 — El equipo arranca muy lento

**P:** Desde que pulso el botón de encendido hasta que puedo usar Windows pasan varios minutos.

**R:** Windows debería estar usable en 15–60 segundos con SSD. Tiempos mayores suelen deberse a discos duros mecánicos (HDD), programas de inicio excesivos, desfragmentación o índice en curso, o fallos de disco.
**Pasos:**
1. Abre **Administrador de tareas** (`Ctrl+Mayús+Esc`) → pestaña **Inicio**. Desactiva todo lo que no necesites al arrancar (la lista indica el "Impacto en el inicio").
2. Abre **Este equipo** y comprueba la letra **C:**. Si aparece la unidad con un disco duro mecánico, el cuello de botella es el disco: considera migrar a SSD.
3. Ejecuta **Limpieza de disco**: escribe `cleanmgr`, selecciona **C:**, marca todo lo temporal y acepta.
4. Revisa el espacio libre en **C:**: debe haber al menos un 15–20 % libre. Si está al 100 %, Windows no puede trabajar (ver **A12.1**).
5. Comprueba que no haya tareas de mantenimiento en curso: **Configuración → Sistema → Almacenamiento**.
6. Desactiva temporalmente el índice de búsqueda si el disco está al 100 %: escribe `services.msc`, busca **Windows Search**, propiedades → tipo de inicio **Deshabilitado** (revierte cuando el equipo esté estable).

**Verificación:** reinicia y cronometra. Si mejoró pero sigue lento, pasa a **B3 (rendimiento y procesos)**.

### A1.3 — Windows se queda en la pantalla de "Preparando Windows" o bucle de reinicio

**P:** El equipo se reinicia solo repetidamente o muestra "Preparando Windows" indefinidamente.

**R:** Casi siempre es una actualización interrumpida o un arranque dañado. Windows intenta deshacer el cambio fallido.
**Pasos:**
1. Espera 20–30 minutos: la primera fase puede tardar.
2. Si pasa de una hora o entra en bucle: fuerza el apagado (mantén el botón 10 s) 3 veces seguidas durante el arranque. Esto activa el **entorno de recuperación de Windows (WinRE)**.
3. En WinRE elige **Solucionar problemas → Opciones avanzadas** y prueba, en este orden:
   - **Reparación en tiempo de ejecución** (sfc)
   - **Reparación de la imagen de Windows** (DISM)
   - **Desinstalar actualizaciones recientes**
   - **Restaurar sistema** (si hay punto)
   - **Reparación de inicio**
   - **Restablecer este equipo → Conservar mis archivos**
4. Si ninguna funciona, ve a **A1.5**.

**Comandos (si entras a Símbolo del sistema desde WinRE):**
```text
sfc /scannow
DISM /Online /Cleanup-Image /RestoreHealth
```

### A1.4 — Cómo iniciar en modo seguro

**P:** Necesito arrancar Windows en modo seguro para aislar un problema.

**R:** El modo seguro carga solo controladores y servicios esenciales. Sirve para saber si el problema lo causa un programa o controlador externo.
**Pasos (Windows 10/11, desde Windows funcionando):**
1. **Configuración → Sistema → Recuperación → Reinicio ahora** (Windows 11) o **Actualización y seguridad → Recuperación** (Windows 10).
2. Elige **Solucionar problemas → Opciones avanzadas → Configuración de inicio → Reiniciar**.
3. Pulsa `4` (modo seguro) o `5` (modo seguro con red) desde el teclado.
**Pasos (alternativa rápida):** pulsa `Win+R`, escribe `msconfig`, pestaña **Arranque**, marca **Arranque seguro**, acepta y reinicia. **Recuerda desmarcarlo después.**
**Si Windows no arranca:** fuerza tres apagados seguidos → WinRE → **Configuración de inicio → Reiniciar** → `4`.
**Qué hacer en modo seguro:** prueba si el problema persiste. Si **desaparece**, la causa es un programa/controlador externo → desinstala lo instalado recientemente. Si **persiste**, es Windows o hardware → ve a **A1.5**; si el equipo arranca, continúa con **A2.1**, **A10.3** y **A16.1**.

**Nota:** En modo seguro la resolución de pantalla puede ser baja y el sonido puede no funcionar: es normal.

### A1.5 — Reparación de inicio cuando Windows no arranca

**P:** Windows muestra "Reparando errores de disco", "No se encontró ningún dispositivo de arranque" o entra en bucle azul.

**R:** Accede al entorno de recuperación y aplica las reparaciones en orden de menor a mayor impacto.
**Pasos:**
1. Fuerza tres apagados seguidos para entrar en **WinRE**.
2. **Solucionar problemas → Opciones avanzadas** y prueba en este orden:
   - **Reparación de inicio** (1–2 intentos)
   - **Símbolo del sistema** → ejecuta los comandos de abajo
   - **Desinstalar actualizaciones**
   - **Restaurar sistema**
   - **Restablecer este equipo → Conservar mis archivos**
3. Comandos de diagnóstico en el símbolo del sistema de WinRE:
```text
bootrec /fixmbr
bootrec /fixboot
bootrec /scanos
bootrec /rebuildbcd
chkdsk C: /f /r
```
4. **"No se encontró ningún dispositivo de arranque"** → entra al BIOS/UEFI (supr o `F2` al encender) y comprueba que el disco aparece y está primero en orden de arranque. Si el disco no aparece en BIOS, es fallo físico: no intentes formatear; consulta soporte.

**Advertencia:** `chkdsk /f /r` puede tardar horas. `bootrec` modifica el sector de arranque: solo ejecútalo si entiendes el riesgo.

### A1.6 — No recuerdo mi contraseña de Windows

**P:** No puedo iniciar sesión; olvidé la contraseña de mi cuenta.

**R:** Depende del tipo de cuenta:
- **Cuenta Microsoft**: restablécela desde otro dispositivo en `account.live.com/password/reset`.
- **Cuenta local**: usa la pista de contraseña (si se configuró) o un PIN anterior, o la cuenta de administrador alternativa.
- **Cuenta de dominio/trabajo**: pide al administrador que la restablezca.

**Pasos (cuenta local, desde otra cuenta de administrador en el mismo equipo):**
1. Inicia sesión con la otra cuenta de administrador.
2. `Win+R` → `netplwiz` → selecciona tu usuario → **Restablecer contraseña**.
**Si no hay otra cuenta:** ve a **A1.7 (PIN o huella)** o contacta soporte. **No uses herramientas de terceros de "bypass" en equipos corporativos**: viola la política de seguridad.

### A1.7 — El PIN o la huella dejo de funcionar

**P:** Windows Hello (PIN, rostro, huella) no me deja entrar o pide la contraseña constantemente.

**R:** Suele ser un cambio de cuenta Microsoft, una actualización, o datos biométricos desactualizados.
**Pasos:**
1. En la pantalla de inicio de sesión elige **Opciones de inicio de sesión → Contraseña** y entra con la contraseña completa.
2. Ve a **Configuración → Cuentas → Opciones de inicio de sesión**.
3. Elimina el PIN: **Quitar**. Confirma.
4. Vuelve a pulsar **Agregar** y configura el PIN de nuevo. Repite para huella/rostro.
5. Si falla, abre `services.msc` y comprueba que **Proveedor de credenciales biométricos de Windows** y **Servicio de inicio de sesión de Windows** estén en **Automático**.

### A1.8 — "Tu cuenta ha expirado" o "La cuenta está bloqueada"

**P:** Al iniciar sesión aparece "Su cuenta ha expirado", "La cuenta está bloqueada" o "La contraseña ha caducado".

**R:**

- **Equipo de dominio**: la contraseña o la cuenta tienen política de expiración. No puedes resolverlo localmente; contacta al administrador. Si es un AD local de prueba, desde otro admin: `net user usuario * /passwordreq:yes`.
- **Cuenta local**: inicia sesión con otra cuenta de administrador y desbloquea.
**Pasos (cuenta local, desde otra cuenta admin):**
1. `Win+R` → `lusrmgr.msc` (Windows Pro/Enterprise) → **Usuarios**.
2. Clic derecho en el usuario → **Propiedades** → desmarca **La cuenta está bloqueada**.
3. Pestaña **General**: desmarca **La contraseña caduca** y **La contraseña no puede cambiar**, según corresponda.
4. O bien, en el símbolo del sistema como administrador: `net user "usuario" /active:yes`.
**Nota:** en Windows 11 Home no existe `lusrmgr.msc`; usa `netplwiz` o PowerShell:
```powershell
Enable-LocalUser -Name "usuario"
```

### A1.9 — Pantalla azul (BSOD) al arrancar o usar el equipo

**P:** Windows muestra una pantalla azul con una cara triste y se reinicia.

**R:** Un BSOD (*Blue Screen of Death*) indica un error crítico de controlador o hardware. Anota siempre el **código de detención** (ej. `CRITICAL_PROCESS_DIED`, `IRQL_NOT_LESS_OR_EQUAL`, `WHEA_UNCORRECTABLE_ERROR`) y si aparece un código QR con un porcentaje.
**Pasos inmediatos:**
1. Si ocurre una vez, reinicia y continúa: pudo ser transitorio.
2. Si se repite: fuerza tres apagados → WinRE → **Solucionar problemas → Opciones avanzadas → Configuración de inicio → Reiniciar** → pulsa `5` (modo seguro con red) o `4`.
3. En modo seguro desinstala la última actualización de programa o controlador instalado.
4. Comprueba memoria y disco:
```text
mdsched.exe          (programa de diagnóstico de memoria de Windows; elegir reiniciar para comprobar)
chkdsk C: /f /r
```
5. Revisa los controladores recientes: **Administrador de dispositivos** → **Ver → Mostrar dispositivos ocultos** → busca iconos de advertencia. Desinstala el último controlador actualizado.
6. Si el código es `WHEA_UNCORRECTABLE_ERROR` o `MACHINE_CHECK_EXCEPTION`, es casi seguro hardware (CPU/RAM/temperatura).

**Nivel experto:** recupera el minidump en `C:\Windows\Minidump\` y analízalo con WinDbg → ver **C1**.

### A1.10 — El portátil no carga la batería o se apaga al quitar el cargador

**P:** El portátil no carga, carga muy lento, o se apaga en cuanto desconecto el cargador.

**Pasos:**
1. Comprueba LED del cargador y del conector. Prueba otro cargador o puerto si es posible.
2. Limpia el conector de carga con aire comprimido: la suciedad es la causa más frecuente.
3. Reinicia con el cargador desconectado y la batería fuera (si es extraíble): drena la estática.
4. **Configuración → Sistema → Almacenamiento → Opciones de energía y batería** (Windows 11) o **Panel de control → Opciones de energía**: revisa la configuración de batería; desactiva **Ahorro de batería** temporalmente para probar.
5. Comprueba la salud de la batería: `PowerShell` → `powercfg /batteryreport` → abre el HTML generado (`battery-report.html` en tu carpeta de usuario). Busca **Design Capacity** vs **Full Charge Capacity**. Si la capacidad real es < 50 % de la diseñada, la batería está agotada.
6. Actualiza el controlador de **Batería** en **Administrador de dispositivos → Baterías → Microsoft ACPI-Compliant Control Method Battery** → desinstalar, luego reiniciar.

---

## A2. Rendimiento general (equipo lento)

### A2.1 — El equipo va lento y el disco está al 100 %

**P:** El Administrador de tareas muestra Disco 100 % casi siempre y todo se traba.

**R:** Indica que un proceso está saturando el disco (índice de búsqueda, antivirus en escaneo, Windows Update, o un proceso atascado). Si además es un HDD, el efecto es peor.
**Pasos:**
1. `Ctrl+Mayús+Esc` → pestaña **Procesos** → ordena por **Disco**. Identifica el proceso que consume.
2. Si es **Antimalware Service Executable** (Defender): **Configuración → Privacidad y seguridad → Seguridad de Windows → Protección antivirus y contra amenazas → Opciones de protección** → desactiva **Protección en tiempo real** 10 minutos para probar (si mejora, programa el escaneo en horario de menor uso).
3. Si es **SearchIndexer / Windows Search**: `services.msc` → **Windows Search** → Tipo de inicio **Deshabilitado** (temporal).
4. Si es **Tiempo de ejecución de host: Servidor WMI** o **CompatTelRunner**: desinstala/limpia según **B6**.
5. Si es **System (Sistema)** o **Host de proceso: Trabajos de Windows (Tiempo de ejecución de red)**: es Windows Update; déjalo terminar.
6. Actualiza a SSD si aún usas HDD: es la mejora de rendimiento más grande posible.
7. Verifica el disco: `wmic diskdrive get status` debe decir `OK`; si dice `Pred Fail`, haz copia inmediata (ver **A12.3**).

### A2.2 — La memoria (RAM) está al 90-100 %

**P:** Administrador de tareas muestra Memoria al 100 % y el equipo se congela.

**Pasos:**
1. Ordena por **Memoria** en Procesos. Chrome/Edge con muchas pestañas es el culpable habitual.
2. Cierra aplicaciones. Usa la pestaña **Inicio** para desactivar programas innecesarios al arrancar.
3. Comprueba la RAM instalada: `Win+R` → `msinfo32` → **Resumen de equipo → Memoria instalada**.
4. Activa **Memoria virtual**: `Win+R` → `sysdm.cpl` → **Opciones avanzadas → Rendimiento → Configuración → Opciones avanzadas → Memoria virtual → Cambiar**. Desactiva administración automática, elige C:, **Tamaño personalizado**: inicial `4096`, máximo `8192` (MB). Reinicia.
5. Si la RAM es menor de 8 GB en uso moderno, amplíala.

### A2.3 — El equipo se congela o va a tirones

**P:** Windows se queda congelado unos segundos y luego "descongela".

**Pasos:**
1. Identifica si es **disco** (100 %), **memoria** (90 %+), **CPU** (100 %) o **GPU** en Administrador de tareas.
2. Si CPU al 100 %: identifica el proceso; desinstala programas que no uses; comprueba malware con **Seguridad de Windows → Protección antivirus → Escaneo rápido**.
3. Si GPU al 100 % sin usarla: cierra juegos/navegador con aceleración por hardware.
4. **Calor:** si el equipo se apaga o baja rendimiento tras un rato, limpia el ventilador con aire comprimido y revisa la temperatura con `msi Afterburner`/HWMonitor o la BIOS.
5. Actualiza Windows: **Configuración → Windows Update → Buscar actualizaciones**.
6. Ejecuta el solucionador integrado: **Configuración → Sistema → Solucionar problemas → Otros solucionadores de problemas → Mantenimiento → Ejecutar**.

### A2.4 — El ventilador está siempre a tope / el equipo hace mucho ruido

**P:** El ventilador está siempre a tope / el equipo hace mucho ruido

**Pasos:**
1. Revisa procesos con CPU alta (A2.3).
2. **Panel de control → Opciones de energía → Cambiar configuración del plan → Cambiar configuraciones avanzadas → Administración de energía del procesador → Estado máximo** → baja a 90 % en "conectado" para reducir calor en portátiles.
3. Limpia polvo del ventilador.
4. Si el ruido es un clic o zumbido constante y no es polvo: posible disco mecánico dañado → haz copia y ve a **A12.3**.

### A2.5 — Las aplicaciones tardan en abrir después de un tiempo de uso

**P:** Las aplicaciones tardan en abrir después de un tiempo de uso

**Pasos:**
1. Reinicia (no apagues): en Windows 10/11 el "apagado" puede hibernar el núcleo. Prueba **Reiniciar** real.
2. Desactiva programas de inicio (A1.2).
3. Vacía la papelera y ejecuta `cleanmgr`.
4. Comprueba el espacio libre de **C:** (mínimo 15 %).
5. Desfragmenta **solo si tienes HDD**: `Optimizar unidades` (escribe `dfrgui`). **Nunca desfragmentes un SSD**; Windows ya lo detecta y hace TRIM.
6. Revisa si hay un antivirus de terceros en escaneo constante.

---

## A3. Red e Internet

### A3.1 — No tengo conexión a Internet

**P:** Dice "Sin conexión a Internet" o "Sin conectividad a internet".

**R:** Sigue este orden, que separa problema de **dispositivo de red**, **router**, **DNS** o **equipos**.
**Pasos:**
1. Comprueba que el router esté encendido y los LEDs de Internet/WAN parpadeen. Reinícialo: apaga, espera 30 s, enciende, espera 2 minutos.
2. Determina el alcance: ¿falla solo en tu equipo, en todos los de la casa/oficina, o en todos los dispositivos (móvil)? Si falla en todos → problema del ISP o del router (llama al proveedor).
3. En Windows, ejecuta el solucionador: **Configuración → Red e Internet → Estado → Diagnóstico y reparación** (Win11) o **Configuración → Actualización y seguridad → Solucionar problemas → Conexiones a Internet** (Win10).
4. Reinicia la pila de red (Windows Pro/Enterprise o PowerShell como admin):
```powershell
ipconfig /release
ipconfig /renew
ipconfig /flushdns
netsh winsock reset
netsh int ip reset
```
Reinicia después.
5. Comprueba IP válida: `ipconfig /all`. Si ves `169.254.x.x` (APIPA), no se obtuvo IP del router → router DHCP apagado o cable malo.
6. Prueba por cable: conecta un cable Ethernet. Si por cable funciona y no por Wi-Fi → problema de la tarjeta Wi-Fi o del router.
7. Desactiva y activa la adaptador: **Panel de control → Centro de redes → Cambiar configuración del adaptador** → clic derecho → **Desactivar** / **Activar**.
8. Olvida la red Wi-Fi y vuelve a conectar: **Configuración → Red e Internet → Wi-Fi → Gestionar redes conocidas** → tu red → **Olvidar**; reconecta con la contraseña correcta.

### A3.2 — El Wi-Fi no aparece o no conecta

**P:** El Wi-Fi no aparece o no conecta

**Pasos:**
1. Comprueba que el Wi-Fi esté activado: teclado (suele ser `Fn+F2` o tecla con antena) o **Panel de control → Centro de redes → Cambiar adaptadores** → adaptador Wi-Fi activo.
2. **Administrador de dispositivos → Adaptadores de red** → busca iconos de advertencia. Si el adaptador desapareció, probablemente es controlador → ve a **B10**.
3. Reinicia el servicio: `services.msc` → **Configuración de autoconfiguración inalámbrica (WLAN AutoConfig)** → **Reiniciar**, tipo **Automático**.
4. Olvida la red y reconecta (paso 8 de A3.1).
5. Si la red aparece con señal débil o no autentifica: en el router prueba cambiar el canal Wi-Fi (1, 6, 11 en 2.4 GHz) y la banda (2.4 GHz llega más lejos, 5 GHz es más rápido).
6. Si es una red corporativa: pide al admin si requiere certificado, VPN o contraseña distinta.

### A3.3 — Se conecta al Wi-Fi pero no carga páginas

**P:** Dice "Conectado, sin acceso a Internet" o abro el navegador y no carga.

**R:** Casi siempre es **DNS** o **proxy/VPN**.
**Pasos:**
1. Prueba abrir `http://1.1.1.1` y `http://8.8.8.8` directamente en el navegador. Si **sí cargan** pero los nombres de página no → problema DNS → paso 3. Si **no cargan** → problema de conectividad real → vuelve a **A3.1**.
2. Desactiva VPN y proxy: **Configuración → Red e Internet → Proxy** → desactiva **Uso de un servidor proxy**. Desactiva la VPN.
3. Cambia el DNS (como administrador, PowerShell):
```powershell
Set-DnsClientServerAddress -InterfaceAlias "Wi-Fi" -ServerAddresses ("1.1.1.1","1.0.0.1")
```
   Equivalente gráfico: **Panel de control → Centro de redes → Adaptador → Propiedades → Protocolo de Internet versión 4 (TCP/IPv4) → Propiedades → Usar las siguientes direcciones DNS**: preferido `1.1.1.1`, alternativo `1.0.0.1` (o de Google `8.8.8.8` / `8.8.4.4`).
4. Limpia la caché DNS: `ipconfig /flushdns`.
5. Desactiva temporalmente el firewall: **Seguridad de Windows → Firewall y protección de red → cada perfil → Desactivar** (repruébalo inmediatamente después y reactiva).

### A3.4 — El internet va lento

**P:** El internet va lento

**Pasos:**
1. Mide: abre `speedtest.net` o `fast.com`. Compara con tu plan contratado.
2. Si es lento en **todos** los equipos → llámalo al ISP o reinicia el router.
3. Si solo en tu equipo:
   - Cierra descargas, actualizaciones, copias en la nube (OneDrive/Google Drive).
   - `Ctrl+Mayús+Esc` → pestaña **Red**: identifica qué proceso consume ancho de banda.
   - Desactiva actualizaciones de Windows temporalmente: **Configuración → Windows Update → Opciones avanzadas → pausar actualizaciones**.
   - Si usas Wi-Fi y estás lejos: acércate al router o usa cable.
   - Desactiva la aceleración por hardware del navegador si el vídeo se traba (Configuración del navegador → Sistema).
4. Si solo ciertas aplicaciones van lentas: puede ser el servidor remoto; pruébalas con otro dispositivo/red.

### A3.5 — No puedo ver otros equipos o carpetas compartidas en la red

**P:** No puedo ver otros equipos o carpetas compartidas en la red

**Pasos:**
1. Comprueba que todos estén en el mismo **grupo de trabajo** y red (misma IP de red, ej. `192.168.1.x`) → `ipconfig`.
2. Activa el descubrimiento: **Panel de control → Centro de redes → Cambiar configuración avanzada de compartición** → activar **Descubrimiento de red** y **Compartición de archivos e impresoras**. Aplica a la red privada.
3. Cambia la red a **Privada**: **Configuración → Red e Internet → tu conexión → Propiedades de red → Privada**. En redes **Públicas** Windows bloquea el descubrimiento.
4. Activa el servicio: `services.msc` → **Servidor**, **Estación de trabajo**, **Descubrimiento de redes SSDP**, **Publicación de recursos de dispositivo UPnP** → tipo **Automático** y **Iniciar**.
5. Prueba acceder por ruta directa: `Win+R` → `\\NOMBRE-DEL-EQUIPO` o `\\192.168.1.50`.
6. Activa credenciales: **Panel de control → Credenciales de Windows → Administrador de credenciales → Agregar credenciales de Windows** con usuario y contraseña del equipo remoto.
7. Firewall: **Seguridad de Windows → Firewall → Permitir una aplicación a través del firewall** → marca **Descubrimiento de red** y **Compartición de archivos e impresoras** en Red privada.

### A3.6 — No puedo conectarme a una VPN

**P:** No puedo conectarme a una VPN

**Pasos:**
1. Comprueba que tengas Internet **sin** VPN primero.
2. Verifica servidor, usuario y contraseña/OTP con el proveedor de VPN.
3. Protocolo: prueba a alternar entre SSTP, L2TP/IPsec y IKEv2 en la configuración de la VPN.
4. Puertos bloqueados: si usas OpenVPN, el puerto `1194/UDP` suele estar bloqueado por ISPs; prueba SSTP (puerto 443).
5. IPsec con clave precompartida: en **Panel de control → Centro de redes → adaptador VPN → Propiedades → Seguridad**, introduce la clave exacta.
6. Si es VPN corporativa con error `789`/`809`: problema de certificado o IKE → escala al nivel intermedio **B13**.
7. Desactiva temporalmente el firewall y el antivirus de terceros para descartarlos.

### A3.7 — El navegador dice "Tu conexión no es privada" o hay errores de certificado

**P:** El navegador dice "Tu conexión no es privada" o hay errores de certificado

**R:** El navegador no puede validar el certificado SSL del sitio. Puede ser: (a) el sitio tiene certificado caducado, (b) el antivirus/empresa inspecciona tráfico, (c) el reloj del equipo está mal, (d) un ataque MITM.
**Pasos:**
1. **Comprueba la fecha y hora**: doble clic en el reloj → **Ajustar fecha y hora automáticamente** + **Sincronizar ahora**. Un reloj desviado rompe todos los certificados.
2. Prueba en otro navegador y otro dispositivo. Si falla en todos → problema del sitio (espera o contacta al sitio).
3. Si solo falla en tu red corporativa: el firewall/proxy corporativo reemplaza certificados → usa la CA de la empresa (instálala desde el portal interno).
4. **Nunca hagas clic en "Continuar de todos modos"** en bancos, correo o intranets.
5. Si el antivirus tiene "inspección HTTPS", desactívala temporalmente para probar.

### A3.8 — Los puertos USB / el adaptador de red externo no funcionan

**P:** Los puertos USB / el adaptador de red externo no funcionan

**Pasos:**
1. Prueba otro puerto y otro dispositivo en el mismo puerto para descartar.
2. **Administrador de dispositivos → Controladores de bus serie universal** → cada **Controlador host USB** → clic derecho → **Deshabilitar dispositivo** y luego **Activar** (o Desinstalar y reiniciar para que Windows lo reinstale).
3. Desactiva el ahorro de energía de USB: **Administrador de dispositivos → Controladores de bus serie universal → cada Raíz USB → Propiedades → Administración de energía** → desmarca **Permitir que el equipo apague este dispositivo**.
4. Si es un adaptador USB de red o Thunderbolt, descarga el controlador del fabricante (ver **B10**).

---

## A4. Actualizaciones de Windows

### A4.1 — Windows Update falla con error

**P:** "No se pudieron instalar algunas actualizaciones" con códigos `0x80070002`, `0x80073712`, `0x800f0988`, `0x80248007`, `0x8024402f`.

**R:** Los errores más comunes y su arreglo:
- **`0x80070002` / `0x80070003`**: archivos de actualización corruptos o C: sin espacio.
- **`0x80073712`**: almacén de componentes dañado → DISM.
- **`0x800f0988`**: fallo al purgar la caché del componente.
- **`0x80248007` / `0x8024402f`**: error de servidor/temporal → espera 24 h.

**Pasos (orden recomendado):**
1. Comprueba espacio libre: mínimo **8–10 GB** en C: (ver **A12.1**).
2. Reinicia y reintenta.
3. Ejecuta los solucionadores: **Configuración → Windows Update → Historial → Solucionar problemas** y **Panel de control → Solucionadores de problemas → Sistema y seguridad → Windows Update → Ejecutar**.
4. Reinicia los componentes de Windows Update (PowerShell **como administrador**):
```powershell
net stop wuauserv
net stop cryptSvc
net stop bits
net stop msiserver
Rename-Item "$env:SoftwareDistribution\SoftwareDistribution.old"
Rename-Item "$env:SystemRoot\System32\catroot2\catroot2.old"
net start wuauserv
net start cryptSvc
net start bits
net start msiserver
```
5. Repara el almacén de componentes:
```text
DISM /Online /Cleanup-Image /StartComponentCleanup
DISM /Online /Cleanup-Image /RestoreHealth
sfc /scannow
```
6. Reinicia y reintenta Windows Update.
7. Si persiste, descarga el **paquete acumulativo manual** desde el **Catálogo de Microsoft Update** (`catalog.update.microsoft.com`), busca el KB y ejecuta el `.msu`.

**Advertencia:** el paso 4 renombra carpetas; no las borres, solo renómbralas. Hazlo solo siguiendo la secuencia.

### A4.2 — Windows Update sigue comprobando o tarda eternamente

**P:** Windows Update sigue comprobando o tarda eternamente

**Pasos:**
1. Deja pasar 15–30 minutos en segundo plano.
2. Ejecuta el paso 4 de **A4.1** (reinicio de componentes).
3. Reinicia el servicio **Bits** y **Windows Update** desde `services.msc`.
4. Comprueba que la hora sea correcta (A3.7 paso 1): Windows Update rechaza comunicarse si el reloj desvía > 15 minutos.
5. Desactiva temporalmente VPN/proxy: **Configuración → Red e internet → Proxy**.
6. Si estás en red corporativa con WSUS, el servidor es quien responde → escala al administrador (nivel experto **C17**).

### A4.3 — Una actualización dañó el equipo

**P:** Después de una actualización hay pantallas azules, programas que no abren o pérdida de rendimiento.

**Pasos:**
1. **Configuración → Windows Update → Historial de actualizaciones → Desinstalar actualizaciones** → selecciona el KB más reciente → **Desinstalar** (Windows 10: **Panel de control → Programas y características → Ver actualizaciones instaladas**).
2. Si no aparece o no deja: WinRE → **Solucionar problemas → Opciones avanzadas → Desinstalar actualizaciones** (ver **A1.3**).
3. Crea un punto de restauración antes de seguir: `sysdm.cpl` → **Protección del sistema** → **Crear** (ver **B16**).
4. Si el equipo no arranca → WinRE → **Desinstalar actualizaciones recientes**.
5. Pausa la actualización mientras verificas: **Configuración → Windows Update → Opciones avanzadas → Pausar actualizaciones** (máx. 5 semanas).
6. Reporta el error al fabricante con el código y el KB.

### A4.4 — Quiero posponer o controlar las actualizaciones

**P:** Quiero posponer o controlar las actualizaciones

**Pasos (Windows 10/11 Home/Pro):**
1. **Configuración → Windows Update → Opciones avanzadas → Pausar actualizaciones**.
2. Grupos de retraso (Pro/Enterprise): `gpedit.msc` → **Configuración del equipo → Plantillas administrativas → Componentes de Windows → Windows Update → Administrar la experiencia de usuario con las actualizaciones** → **Seleccionar cuándo recibir las actualizaciones de calidad**. También **Configurar las actualizaciones automáticas**.
3. Vía registro (nivel intermedio): `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU` → valor `AUOptions` = `2` (solo notificar), `3` (descargar y notificar), `4` (programado), `5` (permitir al administrador elegir).

**Advertencia:** retrasar actualizaciones de seguridad expone el equipo. No pases de 30 días sin parches de seguridad.

### A4.5 — Aparece "Este dispositivo no cumple los requisitos de Windows 11"

**P:** El PC no es elegible para Windows 11 (TPM 2.0, Secure Boot, CPU).

**R:** Windows 11 exige TPM 2.0, Secure Boot y un CPU de la lista soportada. **No recomendamos eludir los requisitos en equipos corporativos**: no recibirás soporte y puede romper Windows Update.
**Pasos legítimos:**
1. Comprueba: `Win+R` → `tpm.msc` → debe aparecer **Versión de especificación 2.0**. Y en BIOS/UEFI activa **Secure Boot** + **TPM** (a veces está en "Intel PTT" o "AMD fTPM").
2. Si el hardware es antiguo, mantén Windows 10 (EOL de soporte ya superado para consumidores: octubre 2025; para empresas hay ESU) o compra hardware nuevo.

---

## A5. Archivos, carpetas y explorador de archivos

### A5.1 — He borrado un archivo por error, ¿lo recupero?

**P:** He borrado un archivo por error, ¿lo recupero?

**Pasos (en orden de mayor a menor probabilidad):**
1. **Papelera de reciclaje**: ábrela en el escritorio → clic derecho → **Restaurar elemento**. Si está vacío, sigue.
2. **Historial de archivos**: **Panel de control → Historial de archivos de archivos** (si estaba activado) → clic derecho en la carpeta → **Restaurar versiones anteriores**.
3. **Copias de seguridad de Windows**: clic derecho en la carpeta → **Propiedades → Versiones anteriores**.
4. **OneDrive/Google Drive**: ve a la papelera web de tu servicio de nube (OneDrive conserva 93 días).
5. **Recuperación con PowerShell (solo si el archivo estaba bajo control de versiones o copia)**: sin esto no hay magia.
6. Si nada funciona y el archivo es crítico: **no grabes nada más en esa unidad** (sobrescribes los datos) y usa una herramienta de recuperación de disco desde un USB booteable, o lleva a un servicio especializado.

**Prevención:** activa **Historial de archivos** o **OneDrive con protección de eliminación**.

### A5.2 — El Explorador de archivos se congela o no responde

**P:** El Explorador de archivos se congela o no responde

**Pasos:**
1. `Ctrl+Mayús+Esc` → busca **Explorador de Windows** → **Reiniciar**.
2. Reinicia el proceso desde PowerShell si no aparece:
```powershell
Stop-Process -Name explorer -Force
Start-Process explorer
```
3. Reinicia los componentes: desactiva las vistas previas y miniaturas: **Panel de control → Opciones del explorador de archivos → Ver** → desmarca **Mostrar siempre las miniaturas** y **Mostrar archivos compactos**; en **General**, elige **Abrir los exploradores de archivos en: Esta PC**.
4. Restablece el caché de iconos y vistas: cierra el explorador y ejecuta:
```powershell
ie4uinit.exe -show
```
5. Si falla con carpetas concretas (Videos, Descargas): la ruta está rota. Renombra la carpeta de perfil o restaura la ubicación: clic derecho en la carpeta del perfil → **Propiedades → Ubicación → Restaurar valores predeterminados**.
6. Escanea en busca de malware (A12.1).

### A5.3 — No puedo crear, renombrar o mover archivos (acceso denegado)

**P:** No puedo crear, renombrar o mover archivos (acceso denegado)

**Pasos:**
1. Clic derecho en la carpeta → **Propiedades → Seguridad → Editar → Agregar** → escribe tu usuario → **Verificar nombres → Aceptar** → marca **Control total** → Aceptar. **(Cuidado en C:\Windows y carpetas del sistema: no concedas control total allí.)**
2. Si el mensaje es "necesitas permiso de TrustedInstaller" o "de SYSTEM": es una carpeta del sistema. No la modifiques salvo que sepas exactamente qué haces (nivel experto **C2**).
3. Desactiva **Solo lectura**: Propiedades → pestaña General → desmarca Solo lectura → Aceptar → **Aplicar a todos los subelementos**.
4. El archivo está **abierto en otro programa**: ciérralo. Si es un `.pst`/`.xlsx` bloqueado, cierra Office por completo (revisa el Administrador de tareas por procesos WINWORD/EXCEL).
5. El archivo viene de **otro equipo con permisos NTFS distintos**: Propiedades → Seguridad → **Avanzadas → Cambiar propietario** → tu usuario → aplicar.
6. Ruta demasiado larga: activa la longitud larga en `Win+R` → `regedit` → `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem` → `LongPathsEnabled` = `1` (requiere reinicio) o acorta la ruta.

### A5.4 — Los archivos se abren con el programa equivocado

**P:** Los archivos se abren con el programa equivocado

**Pasos:**
1. Clic derecho en el archivo → **Abrir con → Elegir otra aplicación** → elige el programa → marca **Siempre usar esta aplicación**.
2. **Configuración → Aplicaciones → Aplicaciones predeterminadas** (Windows 11): busca la extensión o el programa y cámbialo.
3. Windows 10: **Panel de control → Programas → Programas predeterminados → Asociar un tipo de archivo o protocolo con un programa**.
4. Si la asociación vuelve a fallar tras cada reinicio, hay un programa que secuestra la extensión → desinstálalo (A8.3).

### A5.5 — No veo las extensiones de archivo ni archivos ocultos

**P:** No veo las extensiones de archivo ni archivos ocultos

**Pasos:**
1. En el Explorador: pestaña **Ver → Mostrar → Marcas de verificación de elementos** (extensiones de archivo) y **Elementos ocultos**.
2. Windows 10: pestaña **Ver → Opciones de carpeta → Cambiar opciones de búsqueda → Ver** → desmarca **Ocultar extensiones para los tipos de archivo conocidos**.
3. **Importante:** activar extensiones ayuda a detectar malware (ej. `factura.pdf.exe`).

### A5.6 — Un archivo ocupa mucho espacio o "no cabe en el destino"

**P:** Error "La carpeta de destino es demasiado grande" al copiar a un USB.

**R:** Casi siempre es que el destino usa **FAT32** (límite de 4 GB por archivo) o el disco está lleno.
**Pasos:**
1. Comprueba el tamaño del archivo: clic derecho → **Propiedades**. Si supera 4 GB → el USB es FAT32.
2. Formatea el USB a **NTFS** o **exFAT**: clic derecho en la unidad → **Formatear → Sistema de archivos → exFAT** (compatible con Windows y Mac) o **NTFS**.
3. Si necesitas guardar el archivo **dentro de Windows** y supera 4 GB, comprímelo en `.zip` o `.7z` (clic derecho → **Comprimir en archivo ZIP**) — aunque si ya es vídeo comprimido, no servirá.
4. Si el disco está lleno, ve a **A12.1**.

**Advertencia:** formatear borra **todo** el contenido de la unidad. Copia antes lo que necesites.

---

## A6. Impresoras y escáneres

### A6.1 — La impresora no imprime

**P:** La impresora no imprime

**Pasos:**
1. Comprueba pantalla de la impresora: ¿tinta/toner?, ¿papeles atascados?, ¿error?, ¿está en modo offline?
2. **Panel de control → Dispositivos e impresoras** (o **Configuración → Bluetooth y dispositivos → Impresoras y escáneres**): comprueba que aparezca **En línea**.
3. Si dice **Sin conexión / pendiente**: clic derecho → **Ver qué se está imprimiendo** → menú **Impresora** → desmarca **Usar impresora sin conexión** (*Use Printer Offline*). A veces está activado por accidente.
4. Vacía la cola: **Impresora → Ver cola de impresión → Impresora → Cancelar todos los documentos**.
5. Reinicia el **Spooler de impresión** (PowerShell como admin):
```powershell
net stop spooler
Remove-Item "$env:SystemRoot\System32\spool\PRINTERS\*" -Force
net start spooler
```
6. Si es impresora de red: comprueba que el equipo tenga IP y que la impresora responda (`ping IP-de-la-impresora`).
7. Elimina y vuelve a añadir: **Agregar dispositivo → La impresora que quiero no está en la lista → Agregar impresora con nombre o dirección TCP/IP**.
8. Instala el controlador correcto desde el fabricante (evita Windows Update genérico si la impresora tiene funciones especiales).

### A6.2 — Aparece "Spooler de impresión ha dejado de funcionar"

**P:** Aparece "Spooler de impresión ha dejado de funcionar"

**Pasos:**
1. Repite el paso 5 de **A6.1** (vaciar cola).
2. Ejecuta el solucionador de impresión: **Panel de control → Solucionadores de problemas → Hardware y sonido → Impresora**.
3. Desinstala todos los drivers: `printmanagement.msc` → **Controladores** → elimina los que no uses.
4. Repara archivos del sistema: `sfc /scannow` (A1.3).
5. Si persiste, reinstala los drivers desde el sitio del fabricante.

### A6.3 — El escáner no encuentra el equipo o "Comprobando si está conectado"

**P:** El escáner no encuentra el equipo o "Comprobando si está conectado"

**Pasos:**
1. Comprueba la conexión: USB directo al PC (no a un hub) o la impresora en la misma red.
2. **Configuración → Bluetooth y dispositivos → Escáneres y cámaras** → **Agregar dispositivo**.
3. Instala la suite del fabricante (HP Smart, Epson Connect, Canon IJ) en vez de usar el escáner genérico de Windows.
4. Activa **WIA** (Windows Image Acquisition): `services.msc` → **WIA-Service** → **Automático**.
5. En redes, desactiva el aislamiento de cliente/AP del router (Wi-Fi) para que los dispositivos se vean entre sí.

### A6.4 — Los colores de impresión salen mal o en blanco y negro

**P:** Los colores de impresión salen mal o en blanco y negro

**Pasos:**
1. Comprueba niveles de tinta y que no esté activado "Imprimir en blanco y negro".
2. Clic derecho en impresora → **Preferencias de impresión** → pestaña **Color**: activa color y desactiva "Escala de grises".
3. Haz una **página de prueba de cabezales**: en las preferencias del fabricante suele haber **Mantenimiento → Limpiar cabezales / Alineación**.
4. Si sigue tras 2-3 limpiezas, los cabezales pueden estar secos → si la impresora lleva mucho sin usar, es probablemente daño físico.

---

## A7. Pantalla, audio y notificaciones

### A7.1 — No hay sonido

**P:** No hay sonido

**Pasos:**
1. Comprueba volumen: icono de altavoz en la bandeja → sube el volumen; no esté en silencio (`Win+A` para Centro de acciones).
2. Comprueba que el dispositivo de salida correcto esté seleccionado: **Configuración → Sistema → Sonido → Salida** (Win11) o doble clic en el icono de altavoz → flecha de la lista de dispositivos. Con HDMI suele salir por el monitor: elige los altavoces.
3. Ejecuta el solucionador: **Configuración → Sistema → Sonido → Diagnóstico y reparación** (Win11) o **Panel de control → Solucionadores → Hardware y sonido → Reproducción de audio**.
4. **Administrador de dispositivos → Procesamiento de sonido, vídeo y controladores**: busca iconos de advertencia. Si el dispositivo aparece deshabilitado → **Activar**.
5. Servicio de audio: `services.msc` → **Windows Audio** → Tipo **Automático**, estado **En ejecución**. También **RPC Endpoint Mapper** debe estar activo.
6. Si usas Bluetooth: verifica el emparejamiento (A7.4).

### A7.2 — Microfono no funciona en videollamadas

**P:** Microfono no funciona en videollamadas

**Pasos:**
1. **Configuración → Privacidad y seguridad → Microfono** (Win11) o **Configuración → Privacidad → Microfono** (Win10): activa **Acceso al microfono** y permite a las aplicaciones.
2. **Configuración → Sistema → Sonido → Entrada**: elige el micro correcto y desliza el volumen; pulsa **Probar el micrófono**.
3. En la app (Teams/Zoom/Meet): revisa la **configuración de audio dentro de la aplicación** (suele elegir dispositivo distinto al sistema).
4. Administrador de dispositivos → deshabilita/habilita el dispositivo de audio.
5. Si es auriculares con cable: comprueba que estén en la entrada correcta (micrófono vs auriculares) y que el jack esté bien encajado.

### A7.3 — La resolución de pantalla es incorrecta o borrosa

**P:** La resolución de pantalla es incorrecta o borrosa

**Pasos:**
1. Clic derecho en el escritorio → **Configuración de pantalla** → **Resolución de pantalla**: elige la **recomendada**.
2. Si no aparece la resolución nativa: actualiza el controlador de gráficos (NVIDIA/AMD/Intel) desde su web, o **Administrador de dispositivos → Adaptadores de pantalla → Actualizar controlador** (B10).
3. Pantalla borrosa en monitores HiDPI: **Panel de control → Pantalla → Ajustar texto en tamaño de todos los elementos** o en la app: clic derecho en su `.exe` → Propiedades → Compatibilidad → **Cambiar ajustes de alta puntuación DPI → Sobrescribir el comportamiento**.
4. Conecta el monitor al puerto correcto (si hay DisplayPort y HDMI, prueba el otro) y prueba otro cable.

### A7.4 — El Bluetooth no conecta o desapareció

**P:** El Bluetooth no conecta o desapareció

**Pasos:**
1. **Configuración → Bluetooth y dispositivos**: activa Bluetooth. Si no hay interruptor, el adaptador está deshabilitado o ausente.
2. **Administrador de dispositivos → Adaptadores de red** y **Otros dispositivos**: busca el adaptador Bluetooth. Si tiene icono de advertencia o está deshabilitado → **Activar** / **Actualizar controlador**.
3. Servicio: `services.msc` → **Soporte de servicio Bluetooth** → **Automático**; y **Servicio de soporte de Bluetooth** (Bluetooth Support Service) activo.
4. Para reconectar: **Configuración → Bluetooth y dispositivos → Dispositivos** → clic derecho en el dispositivo → **Eliminar dispositivo** → emparejar de nuevo (modo de emparejamiento del periférico).
5. Interferencia: los dongles USB 3.0 cercanos al receptor Bluetooth interfieren; aleja o usa un cable extensor USB.

### A7.5 — Las notificaciones no aparecen o molestan

**P:** Las notificaciones no aparecen o molestan

**Pasos:**
1. **Configuración → Sistema → Notificaciones** (Win11) o **Configuración → Sistema → Notificaciones y acciones** (Win10): activa el interruptor general y por aplicación.
2. **No molestar**: **Configuración → Sistema → Notificaciones → No molestar**. Desactívalo o programa horario.
3. Iconos de bandeja ocultos: **Configuración → Personalización → Barra de tareas → Otras iconos de la bandeja**.
4. Si faltan notificaciones de apps de Microsoft Store, reinstala la app (A8.4).
5. Comprueba que la fecha/hora sean correctas: las notificaciones programadas dependen del reloj.

---

## A8. Programas y aplicaciones

### A8.1 — Un programa no responde

**P:** Un programa no responde

**Pasos:**
1. Espera 30–60 s: puede estar procesando.
2. `Ctrl+Mayús+Esc` → selecciona el programa → **Finalizar tarea**. Windows suele ofrecer **Esperar**.
3. Si no aparece en el Administrador, fuerza desde PowerShell: `Get-Process | Sort-Object CPU -Descending | Select-Object -First 10` para ver cuál consume recursos, luego `Stop-Process -Name "nombre" -Force`.
4. Reinicia el **Explorador** si el cierre afecta al escritorio (A5.2).
5. Si se repite siempre con el mismo programa: reinstálalo (A8.3), ejecútalo como administrador (clic derecho → **Ejecutar como administrador**) o en modo compatibilidad (clic derecho → Propiedades → Compatibilidad → **Ejecutar el asistente para solucionar problemas de compatibilidad**).
6. Revisa si hay actualización del programa o si necesita una versión más reciente de Windows.

### A8.2 — Un programa no instala o da error

**P:** Un programa no instala o da error

**Errores frecuentes y solución:**
- **"Falta de .NET Framework"**: **Panel de control → Programas → Activar o desactivar características de Windows** → marca las versiones de **.NET Framework 3.5** y **4.x** → Aceptar (Windows descarga los archivos).
- **"Falta de Visual C++ Redistributable"**: instala los paquetes desde microsoft.com (2013/2015-2022, x86 y x64).
- **"Acceso denegado"**: clic derecho → **Ejecutar como administrador**.
- **"El programa no es compatible"** → modo compatibilidad (paso 5 de A8.1).
- **Bloqueado por SmartScreen**: en la ventana azul de "Windows protegió tu equipo" → **Más información → Ejecutar de todos modos** (solo si confías en el origen).
- **Bloqueado por antivirus/Defender**: revisa **Seguridad de Windows → Protección antivirus → Historial de protección** → restaure el archivo si es legítimo y añade una **exclusión** temporal.
- **Instalador dañado** (`0x80070643`, `1603`): descarga de nuevo; instala en una ruta sin espacios ni caracteres especiales; cierra todos los programas.
- **Wise / instaladores MSI**: habilita el **Instalador de Windows**: `services.msc` → **Windows Installer** → **Automático**.

### A8.3 — Cómo desinstalar un programa que no aparece en "Agregar o quitar"

**P:** Cómo desinstalar un programa que no aparece en "Agregar o quitar"

**Pasos:**
1. **Configuración → Aplicaciones → Aplicaciones instaladas** (Win11) / **Configuración → Aplicaciones → Aplicaciones y características** (Win10) → busca el programa → **Desinstalar**.
2. Si no aparece: **Panel de control → Programas y características**.
3. Usa el desinstalador propio del programa: busca en **Inicio** "desinstalar" + nombre.
4. Ejecuta el desinstalador como administrador (muchos fallan sin permisos).
5. Programas portátiles "instalados" solo con copia: elimina la carpeta manualmente y borra los accesos directos.
6. **Nivel intermedio:** limpia restos con el **Registro** (`regedit`) solo si sabes lo que haces: busca en `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall` y `HKCU\...` el DisplayName del programa. Ver **B14**.
7. Herramientas de terceros (Revo Uninstaller, Geek Uninstaller) eliminan restos: úsalas si el programa está dañado, pero descárgalas de sus sitios oficiales.

### A8.4 — "Esta aplicación no se instaló" o errores de Microsoft Store

**P:** "Esta aplicación no se instaló" o errores de Microsoft Store

**Pasos:**
1. Comprueba la conexión y el espacio en disco.
2. Ejecuta el solucionador: **Configuración → Sistema → Solucionar problemas → Otros solucionadores → Aplicaciones de Microsoft Store → Ejecutar**.
3. Restablece la aplicación de Microsoft Store: **Configuración → Aplicaciones → Aplicaciones instaladas → Microsoft Store → Opciones avanzadas → Restablecer** (borra caché, no tus datos).
4. PowerShell como administrador para volver a registrar la Store:
```powershell
Get-AppxPackage Microsoft.WindowsStore | Reset-AppxPackage
```
5. Si sigue fallando, usa los **paquetes .appx/.msix** descargados directamente: `Add-AppxPackage -Path "C:\ruta\archivo.appx"`.
6. Errores `0x80073D02`/`0x80073CF3`: faltan dependencias o hay espacio insuficiente → libera espacio (A12.1) y reintenta.

### A8.5 — Las aplicaciones de Windows (Menú Inicio, Configuración, Calculadora) no abren

**P:** Las aplicaciones de Windows (Menú Inicio, Configuración, Calculadora) no abren

**Pasos:**
1. Reinicia el equipo.
2. Restablece la app concreta: **Configuración → Aplicaciones → Aplicaciones instaladas** → app → **Opciones avanzadas → Restablecer**. Si no hay botón, ejecuta en PowerShell como admin:
```powershell
Get-AppxPackage "Microsoft.WindowsCalculator" | Reset-AppxPackage
```
3. Si falla el Menú Inicio o la Configuración, re-registra **todos** los apps de la tienda:
```powershell
Get-AppxPackage -AllUsers | Foreach {Add-AppxPackage -DisableDevelopmentMode -Register "$($_.InstallLocation)\AppXManifest.xml"}
```
4. Crea un usuario nuevo de prueba (**Configuración → Cuentas → Otros usuarios → Agregar cuenta**) e inicia sesión: si allí funciona, el perfil de tu usuario está dañado → copia tus archivos al nuevo perfil (A9.6).
5. `sfc /scannow` + `DISM /Online /Cleanup-Image /RestoreHealth` (A1.3).

### A8.6 — Un programa consume mucha CPU o RAM sin motivo

**P:** Un programa consume mucha CPU o RAM sin motivo

**Pasos:**
1. `Ctrl+Mayús+Esc` → ordena por CPU/Memoria/Disco.
2. **Chrome/Edge**: pestañas activas, extensiones y reproducción de vídeo. Cierra pestañas; prueba en modo incógnito para descartar extensiones.
3. **Antimalware Service Executable**: programa el escaneo de Defender en horario libre (A2.1).
4. **SearchIndexer**: ver A2.1.
5. **CompatTelRunner / Microsoft Compatibility Telemetry**: **Panel de control → Programas y características** no lo lista; se desactiva por grupo de trabajo o registro (nivel intermedio **B14**) — en equipos corporativos, pregunta al admin.
6. Actualiza el programa: un bug de versión suele ser la causa.
7. Si es un proceso desconocido: busca el nombre y la ruta (`Clic derecho → Abrir ubicación del archivo`). Si está en `AppData` o `Temp` y no lo reconoces, escanea con Defender (A12.1).

---

## A9. Cuentas de usuario

### A9.1 — Cómo crear una cuenta de usuario nueva

**P:** Cómo crear una cuenta de usuario nueva

**Pasos:**
1. **Configuración → Cuentas → Familia y otros usuarios → Agregar alguien más a este equipo** (Win10) / **Otros usuarios → Agregar cuenta** (Win11).
2. Para **cuenta local sin Microsoft**: "No tengo los datos de inicio de sesión de esta persona → Agregar un usuario sin cuenta Microsoft".
3. Para convertirla en **administrador**: tras crearla, en la lista → **Cambiar tipo de acceso → Administrador**.
4. PowerShell alternativo (como admin):
```powershell
New-LocalUser -Name "invitado1" -Password (ConvertTo-SecureString "Passw0rd!" -AsPlainText -Force)
Add-LocalGroupMember -Group "Administrators" -Member "invitado1"
```
**Advertencia:** dar cuenta de administrador a usuarios finales aumenta el riesgo de malware. Prefiere cuentas **Estándar** + elevation puntual.

### A9.2 — Cómo cambiar el nombre de usuario visible o el nombre de la cuenta

**P:** Cómo cambiar el nombre de usuario visible o el nombre de la cuenta

**Pasos:**
1. **Configuración → Cuentas → Tu información** → **Administrar mi cuenta Microsoft** (si es cuenta Microsoft) o cambia el **nombre para mostrar**.
2. Nombre del equipo (no confundir): **Configuración → Sistema → Acerca de → Cambiar nombre de este equipo**.
3. Nombre de usuario local visible en pantalla de inicio: se cambia desde el Panel de control antiguo (`control userpasswords2`) solo para cuentas Microsoft mediante el portal web.
4. Nombre de la carpeta de perfil **no se cambia renombrando**: es el nombre del dominio/usuario al crearse. Cambiarlo manualmente rompe perfiles → nivel experto **C15**.

### A9.3 — Cómo activar la cuenta de administrador oculta de Windows

**P:** Cómo activar la cuenta de administrador oculta de Windows

**R:** Windows crea una cuenta `Administrator` deshabilitada. Actívala **solo temporalmente** para tareas de recuperación.
**Pasos (como administrador):**
```text
net user Administrator /active:yes
```
Al terminar:
```text
net user Administrator /active:no
```
O gráficamente: `lusrmgr.msc` → **Usuarios → Administrator → Propiedades** → desmarca **La cuenta está deshabilitada**.
**Advertencia:** una cuenta `Administrator` activa sin contraseña segura es un agujero de seguridad. Siempre desactívala después y ponle contraseña fuerte (`net user Administrator *`).

### A9.4 — Cómo quitar la contraseña de Windows (iniciar sesión sin contraseña)

**P:** Cómo quitar la contraseña de Windows (iniciar sesión sin contraseña)

**Pasos:**
1. `Win+R` → `netplwiz` → selecciona tu cuenta → desmarca **Los usuarios deben usar un nombre de usuario y contraseña para usar este equipo** → Aceptar → introduce tu contraseña actual dos veces.
2. Si no aparece la casilla: `Win+R` → `control userpasswords2` y revisa de nuevo; o configura **Inicio automático**: **Win+R** → `netplwiz` → pestaña **Avanzadas**.
3. En Windows 11 con PIN de Windows Hello puede no desactivarse → elimina el PIN en **Configuración → Cuentas → Opciones de inicio de sesión**.
**Advertencia:** dejar el equipo sin contraseña solo es aceptable en equipos personales en entorno físico seguro y con BitLocker activado. En portátiles y redes corporativas es un riesgo directo de acceso no autorizado.

### A9.5 — Se cambió mi fondo de escritorio, aparecen programas extra o veo publicidad

**P:** Se cambió mi fondo de escritorio, aparecen programas extra o veo publicidad

**R:** Síntomas típicos de **adware o malware**.
**Pasos:**
1. **Seguridad de Windows → Protección antivirus y contra amenazas → Opciones de protección → Protección en tiempo real** (activa) → **Escaneo completo**.
2. Ejecuta también **Seguridad de Windows → Protección contra virus y amenazas → Escaneo de amenazas → Opciones de escaneo → Escaneo de Microsoft Defender sin conexión** (requiere reinicio).
3. Revisa **Configuración → Aplicaciones → Aplicaciones instaladas** y desinstala todo lo que no reconozcas (A8.3).
4. Revisa el inicio: `Ctrl+Mayús+Esc` → **Inicio** → desactiva lo desconocido.
5. Revisa extensiones del navegador: elimina todas las que no instales conscientemente.
6. Restablece el navegador (Configuración → Restablecer configuración).
7. Si persiste: copia de seguridad de datos importantes + formateo limpio (nivel experto **C8**).

### A9.6 — El perfil de usuario está dañado

**P:** Errores "No se pudo cargar la carpeta de perfil de usuario" o "Se ha creado un perfil temporal".

**Pasos:**
1. Crea un usuario nuevo de administrador (A9.1).
2. Inicia sesión con él y comprueba si el problema desaparece (sí → perfil dañado).
3. Copia los datos del perfil antiguo: `C:\Users\NOMBRE` → **Escritorio, Documentos, Descargas, Imágenes, Favoritos, Contactos**. **No copies** `AppData\Local\Microsoft` completo sin cuidado (puede propagar el daño); copia solo lo necesario (Firmas de Outlook en `AppData\Local\Microsoft\Outlook\Signatures`).
4. Entra con la cuenta antigua (si existe) o reconecta la cuenta Microsoft/dominio y deja que cree perfil nuevo; pega los datos.
5. **Nivel intermedio:** borra la clave dañada del perfil en `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList` (clave que termina en `.bak`) solo si sabes identificar la correcta → ver **B14**. **Hacer copia del registro antes.**

---

## A10. Almacenamiento y espacio en disco

### A10.1 — El disco C: está lleno

**P:** El disco C: está lleno

**Pasos:**
1. **Configuración → Sistema → Almacenamiento** (Win11) o **Configuración → Sistema → Almacenamiento** (Win10): muestra qué consume espacio. Abre **Archivos temporales**.
2. Ejecuta `cleanmgr` → selecciona C: → **Limpiar archivos del sistema** → marca todo lo que aplique (Actualizaciones anteriores de Windows, Archivos temporales, Papelera, Miniaturas). "Actualizaciones anteriores de Windows" puede liberar 10–30 GB.
3. Vacía la Papelera de reciclaje.
4. Desinstala programas: **Configuración → Aplicaciones** (A8.3).
5. Mueve datos pesados a otra unidad: cambia las ubicaciones de **Documentos/Descargas/Vídeos** (clic derecho en la carpeta → Propiedades → Ubicación → Mover).
6. Comprime: selecciona carpeta → clic derecho → **Avanzado → Comprimir contenido para ahorrar espacio**.
7. Activa **Liberación de espacio**: **Configuración → Sistema → Almacenamiento → Almacenamiento en uso → Archivos temporales**.
8. Usa **Storage Sense** para limpieza automática: mismo menú → **Almacenamiento en uso** → activar **Liberación de espacio automática**.
9. En portátiles con dos discos, mueve juegos/apps al segundo disco (**Configuración → Aplicaciones → Instalar en**).

### A10.2 — Windows me dice "Disco casi lleno" sin motivo

**P:** Windows me dice "Disco casi lleno" sin motivo

**Pasos:**
1. Ejecuta `cleanmgr` y revisa **Archivos del sistema → Informes de errores de Windows / Miniaturas / Archivos de usuario temporales**.
2. Busca archivos grandes: **Configuración → Sistema → Almacenamiento → Otros usos del espacio → Carpetas provisionadas** o usa la pestaña **Vista** del explorador para ordenar por tamaño.
3. Archivos de **pagefile.sys** y **hiberfil.sys** ocupan espacio (A2.2 y A11.3).
4. Copias de puntos de restauración: `sysdm.cpl` → **Protección del sistema → Configurar** → limita el uso máximo de espacio (ej. 3–5 % del disco).
5. Logs de Windows Update: `C:\Windows\SoftwareDistribution\Download` (puedes vaciarlo tras detener el servicio, ver A4.1).
6. Si un archivo ocupa espacio pero no puedes verlo (archivo abierto por otro proceso): usa **Sysinternals Handle** o reinicia y vuelve a comprobar.

### A10.3 — Cómo comprobar la salud del disco

**P:** Cómo comprobar la salud del disco

**Pasos:**
1. Estado SMART: PowerShell como admin:
```powershell
Get-PhysicalDisk | Select FriendlyName, MediaType, HealthStatus, Size
wmic diskdrive get status
```
Si dice `Pred Fail` o `Unhealthy` → **haz copia de seguridad inmediatamente** y planifica reemplazo.
2. Escaneo de errores: `Win+R` → `chkdsk` no es interactivo por sí solo; usa `fsutil dirty query C:` o desde explorador: clic derecho en C: → **Propiedades → Herramientas → Comprobar**.
3. `sfc /scannow` repara archivos del sistema (no del disco).
4. Comprueba la interfaz: **Administrador de dispositivos → Unidades de disco** → no debe haber iconos de advertencia.
5. En SSD, comprueba las escrituras totales con **CrystalDiskInfo** (herramienta de terceros) si sospechas desgaste.

### A10.4 — Cómo liberar espacio sin borrar mis archivos

**P:** Cómo liberar espacio sin borrar mis archivos

**Pasos:**
1. `cleanmgr` → **Limpiar archivos del sistema**.
2. Desactiva y borra puntos de restauración antiguos: `sysdm.cpl` → Protección del sistema → Configurar → **Eliminar** (deja al menos 1 activo).
3. Vacía `C:\Windows\Temp` y `%TEMP%` (`Win+R` → `%TEMP%` → seleccionar todo → Eliminar; omite los archivos en uso).
4. Desactiva la hibernación si no la usas (ahorra ~ RAM en GB): `powercfg /h off` (como admin). **Nota:** desactiva también el "arranque rápido".
5. Reduce el pagefile: solo si sabes lo que haces (A2.2).
6. Desinstala apps y juegos grandes (A8.3).

---

## A11. Copias de seguridad y recuperación

### A11.1 — ¿Cómo hago una copia de seguridad de mis archivos?

**P:** Quiero respaldar Documentos, Escritorio, Imágenes y configuración para no perderlos.

**R:** Estrategia recomendada **3-2-1**: 3 copias, en 2 medios distintos, 1 fuera del equipo (nube o disco externo). Windows incluye dos herramientas nativas.
**Opción 1 — Historial de archivos (ideal para archivos personales):**
1. Conecta un disco externo.
2. **Panel de control → Historial de archivos** (o **Configuración → Windows Update → Copias de seguridad → Agregar una carpeta** en Windows 10).
3. Actívalo y elige el disco. Conserva versiones automáticas de Escritorio, Documentos, Imágenes, Vídeos, Música y Favoritos.
**Opción 2 — Copia de seguridad y restauración (imagen completa):**
1. **Panel de control → Copia de seguridad y restauración (Windows 7)** → **Crear una imagen del sistema**.
2. Guarda en disco externo o en una carpeta de red.
3. Opcionalmente **Crear un disco de reparación del sistema** (necesario para restaurar si Windows no arranca).
**Opción 3 — Nube:** activa **OneDrive** y sincroniza Escritorio/Documentos/Imágenes (también protege si el disco se rompe).
**Verificación:** abre el disco externo o el historial y confirma que los archivos existen y se pueden abrir. **Una copia no verificada no es una copia.**

### A11.2 — Cómo restauro mi equipo desde una copia de seguridad

**P:** Cómo restauro mi equipo desde una copia de seguridad

**Pasos:**
1. Si Windows arranca: **Panel de control → Copia de seguridad y restauración (Windows 7) → Restaurar archivos** o **Restaurar la imagen del sistema**.
2. Si Windows **no** arranca: conecta el disco de imagen + el **disco de reparación** (o un USB booteable de instalación de Windows), arranca desde él (cambiando el orden de arranque en BIOS/UEFI) y elige **Reparar el equipo → Solucionar problemas → Opciones avanzadas → Restaurar la imagen del sistema**.
3. Selecciona la copia más reciente y espera (puede tardar varias horas).
4. Tras restaurar, actualiza Windows y todos los programas y comprueba tus archivos.

**Advertencia:** restaurar una imagen **sobrescribe todo el disco C:** en el estado de la copia. Todo lo creado después se pierde.

### A11.3 — Cómo protejo mis archivos si pierdo el equipo (nube)

**P:** Cómo protejo mis archivos si pierdo el equipo (nube)

**Pasos:**
1. **OneDrive**: `Configuración → Cuentas → OneDrive → Sincronizar tus archivos` → activa la protección de Escritorio y Documentos. Ventaja: si pierdes el equipo, todo está en `onedrive.com`.
2. Activa el **acceso desde cualquier dispositivo** y la **verificación en dos pasos** de la cuenta Microsoft.
3. Alternativas: Google Drive, Dropbox, o un NAS/backup en red.
4. Comprueba periódicamente desde otro dispositivo que los archivos están allí.

### A11.4 — ¿Cómo recupero un equipo que no arranca con mis datos?

**P:** ¿Cómo recupero un equipo que no arranca con mis datos?

**Pasos:**
1. Introduce un **USB booteable de Windows** o el disco de reparación → arranca desde él (Ver **A15.2**).
2. En **Solucionar problemas → Opciones avanzadas → Símbolo del sistema** puedes copiar datos a un disco externo:
```text
notepad
```
   En el cuadro de diálogo de Notepad, **Archivo → Abrir**, cambia "Tipo de archivo" a **Todos los archivos** y navega: puedes ver y copiar (`Ctrl+C` / `Ctrl+V`) archivos al disco USB.
3. O usa una distribución Linux en vivo desde USB (Knoppix/Live) para montar la partición NTFS y copiar.
4. Si el disco está dañado (A10.3), no intentes repararlo: lleva a un servicio de recuperación.

---

## A12. Seguridad básica y antivirus

### A12.1 — Creo que tengo virus o malware

**P:** Creo que tengo virus o malware

**Síntomas típicos:** ventanas emergentes, programas desconocidos, lentitud, cambio de navegador/página de inicio, publicidad, procesos desconocidos, antivirus desactivado.
**Pasos:**
1. **No introduzcas contraseñas ni datos bancarios** mientras esté infectado.
2. Desconecta de la red (Wi-Fi/apaga el router) para evitar que propague o envíe datos.
3. Abre **Seguridad de Windows** (`Win+R` → `windowsdefender:`):
   - **Protección antivirus y contra amenazas → Opciones de protección → Protección en tiempo real** (activa).
   - **Escaneo de amenazas → Opciones de escaneo → Escaneo de Microsoft Defender sin conexión** → **Ejecutar escaneo** → reinicia (Windows arranca en un entorno aislado y limpia mejor).
   - Si no puedes abrirlo (señal típica de malware), arranca en **modo seguro con red** (A1.4) y ejecuta el escaneo.
4. Activa **Control de aplicaciones y navegador** y **Seguridad de la cuenta** en Seguridad de Windows.
5. Desinstala programas desconocidos y extensiones de navegador (A8.3 / A9.5).
6. Cambia todas las contraseñas desde **otro equipo limpio** (especialmente correo y banca).
7. Si se trata de un equipo corporativo, avisa a soporte **inmediatamente**: puede ser ransomware y hay que aislarlo.

**Advertencia:** no descargues "limpiadores" de sitios desconocidos: suelen ser más malware.

### A12.2 — Cómo elegir y mantener una contraseña segura

**P:** Cómo elegir y mantener una contraseña segura

**Reglas:**
1. Mínimo **12 caracteres**, mezcla de mayúsculas, minúsculas, números y símbolos.
2. **No reutilices** la misma contraseña en varios sitios. Usa un **gestor de contraseñas** (Microsoft Authenticator, Bitwarden, KeePass).
3. Activa **verificación en dos pasos (2FA)** en todas las cuentas importantes, preferiblenente con app autenticadora o llave física (FIDO2), no solo SMS.
4. Cambia la contraseña si has dicho tu equipo a alguien o si ha habido una filtración (`haveibeenpwned.com`).
5. Windows Hello (PIN/biometría) es más seguro que una contraseña local: el PIN solo vale para ese dispositivo.
6. Evita datos personales en la contraseña (cumpleaños, mascota).

### A12.3 — ¿Qué es el Control de Cuentas de Usuario (UAC) y cómo funciona?

**P:** ¿Qué es el Control de Cuentas de Usuario (UAC) y cómo funciona?

**R:** UAC es la ventana que pregunta "¿Quieres permitir que esta aplicación haga cambios en el equipo?". Evita que los programas hagan cambios sin tu permiso.
**Pasos:**
1. Para abrir una app **como administrador**: clic derecho → **Ejecutar como administrador**.
2. Para ajustar el nivel: `Win+R` → `UserAccountControlSettings` → niveles:
   - **Notificar siempre** (recomendado).
   - **Notificar solo cuando las aplicaciones intenten hacer cambios** (predeterminado).
   - **No notificar nunca** → **no lo actives**: desactiva la protección.
3. Si UAC no aparece nunca y los programas "no funcionan" al instalar: revisa si lo desactivaste o si el administrador desactivó la política (`gpedit.msc` → Configuración del equipo → Plantillas administrativas → Componentes de Windows → Control de cuentas de usuario).
**Advertencia:** desactivar UAC obliga a que casi todo corra con privilegios de administrador → cualquier malware tendría control total.

### A12.4 — El firewall de Windows bloquea un programa

**P:** El firewall de Windows bloquea un programa

**Pasos:**
1. **Seguridad de Windows → Firewall y protección de red → Permitir una aplicación a través del firewall → Cambiar configuración** → marca el programa en **Red privada** (y solo si es necesario en pública) → Aceptar.
2. Si el programa no está en la lista: **Permitir otra aplicación → Examinar** → selecciona el `.exe`.
3. Si el programa falla solo con un puerto concreto: nivel intermedio → **B1** (reglas de firewall avanzadas con `wf.msc`).

### A12.5 — ¿Qué hago si me suplantan o recibo phishing?

**P:** ¿Qué hago si me suplantan o recibo phishing?

**Pasos:**
1. **No hagas clic** en enlaces ni descargues adjuntos. Verifica remitente real (pasa el ratón por encima del enlace).
2. Reporta el correo en Outlook: **Inicio → Reportar → Reportar phishing**.
3. Si hiciste clic o introdujiste datos: cambia la contraseña desde otro equipo, activa 2FA, revisa reglas de reenvío del correo (**Configuración de Outlook → Correo → Reglas**) y contacta a soporte.
4. Verifica el dominio: un correo del "banco" desde `@banco-oficial.com` no es del banco.
5. En duda, entra al sitio escribiendo la dirección manualmente en el navegador, no desde el enlace.

### A12.6 — Mi equipo es corporativo: qué restricciones son normales

**P:** Mi equipo es corporativo: qué restricciones son normales

**Comportamientos normales en un equipo de empresa (no son fallos):**
- No puedes instalar programas (UAC/política bloquea).
- No puedes cambiar la hora o el fondo de pantalla de ciertas formas.
- Algunas webs o apps están bloqueadas por el firewall corporativo.
- USB bloqueados o de solo lectura (política de dispositivos).
- Windows Update viene de un servidor interno (WSUS) y muestra actualizaciones retrasadas.
- El antivirus es corporativo y no puedes desactivarlo.
**Qué hacer:** no intentes "eludir" estas restricciones (modificar registro, usar herramientas de bypass): viola la política de la empresa y puede generar un incidente de seguridad. Contacta a soporte con la captura del error.

---

## A13. Navegador de Internet y correo

### A13.1 — El navegador va lento o se abre solo pestañas

**P:** El navegador va lento o se abre solo pestañas

**Pasos:**
1. Cierra pestañas y extensiones que no uses (`edge://extensions` o `chrome://extensions`).
2. **Restablece el navegador**: Edge → **Configuración → Restablecer configuración → Restablecer la configuración a sus valores predeterminados**; Chrome → **Configuración → Restablecer configuración → Restaurar la configuración a sus valores predeterminados originales**.
3. Borra caché y cookies: `Ctrl+Mayús+Supr` → **Imágenes y archivos en caché**, **Cookies** (cerrar sesión en webs).
4. Comprueba extensiones: solo deja las imprescindibles. Las extensiones de "ofertas/cupones" suelen ser adware.
5. Desactiva la aceleración por hardware: **Configuración → Sistema → Rendimiento** (Edge) o **Configuración → Sistema** (Chrome) → reiniciar.
6. Escanea malware (A12.1).

### A13.2 — No puedo descargar archivos o se bloquean

**P:** No puedo descargar archivos o se bloquean

**Pasos:**
1. Comprueba la carpeta **Descargas** y el espacio libre.
2. En el navegador, revisa la **lista de descargas** y permite la descarga si SmartScreen la bloqueó ("Descargar archivo no seguro" solo si confías en el origen).
3. Desactiva temporalmente el antivirus/firewall de terceros para probar.
4. Comprueba permisos de la carpeta destino (A5.3).
5. Si es un `.exe` bloqueado: clic derecho → Propiedades → **Desbloquear** (al final de la pestaña General hay una casilla "Desbloquear" para archivos descargados de Internet).
6. Si el navegador dice "no tienes permisos": prueba con otro navegador.

### A13.3 — Outlook no recibe correo o "no responde"

**P:** Outlook no recibe correo o "no responde"

**Pasos:**
1. Comprueba la conexión a Internet y que puedas entrar al correo web (outlook.com / Gmail).
2. Outlook → **Archivo → Comprobar trabajo sin conexión**: debe estar desmarcado.
3. **Archivo → Cuenta de correo → Test Email Account Configuration** (Testear la configuración de la cuenta de correo).
4. Reinicia Outlook y `Ctrl+Mayús+Esc` → finaliza todos los procesos WINWORD/OUTLOOK antes de reabrir.
5. Compresión del archivo `.pst`/`.ost`: **Archivo → Información → Configuración de la cuenta → Archivo de datos → Configurar** → **Compactar ahora**.
6. Cuenta de Microsoft 365/Exchange con error `0x8004010F` o `0x80040115`: restablece las credenciales en **Panel de control → Credenciales de Windows → Gestor de credenciales → Credenciales de Windows** → elimina las de Microsoft Outlook y reinicia.
7. Si el archivo `.pst` da error de integridad: `scanpst.exe` (está en `C:\Program Files\Microsoft Office\root\Office16\`).

### A13.4 — Un sitio web no se ve bien o no funciona

**P:** Un sitio web no se ve bien o no funciona

**Pasos:**
1. Prueba con otro navegador (Edge/Chrome/Firefox) para aislar.
2. Borra caché/cookies de ese sitio (A13.1).
3. Desactiva extensiones (bloqueadores de anuncios rompen muchas webs).
4. Comprueba fecha y hora del equipo (A3.7).
5. Prueba en modo incógnito (`Ctrl+Mayús+N`).
6. Si es una web corporativa, puede requerir VPN (A3.6) o certificado.

---

## A14. Periféricos y hardware externo

### A14.1 — El teclado o el ratón no responden

**P:** El teclado o el ratón no responden

**Pasos:**
1. Cambia de puerto USB. Evita hubs: conéctalos directamente.
2. Prueba otro teclado/ratón para descartar avería.
3. **Administrador de dispositivos → Teclados / Mouse y otros dispositivos puntero** → clic derecho → **Desinstalar dispositivo** → reinicia (Windows los reinstala).
4. **Controladores de bus serie universal → Controlador host USB** → desactivar/activar (A3.8).
5. Pilas/batería del periférico inalámbrico; reconecta el receptor USB.
6. Si todo el sistema se congela al usarlo: posible problema de controlador o energía → en modo seguro (A1.4) prueba; si en modo seguro funciona, es un programa/controlador externo.

### A14.2 — El segundo monitor no se detecta o se apaga

**P:** El segundo monitor no se detecta o se apaga

**Pasos:**
1. `Win+P` → elige **Extender** o **Duplicar**.
2. **Configuración → Sistema → Pantalla → Detectar**.
3. Comprueba el cable y la fuente del monitor; prueba otro puerto/cable.
4. Actualiza el controlador de gráficos (NVIDIA/AMD/Intel) — muchos problemas multi-monitor se arreglan ahí.
5. **Configuración → Sistema → Pantalla → Escalado múltiple de pantallas**: prueba con **Multiples displays → Detectar** y la resolución recomendada.
6. En portátiles, algunos puertos HDMI/DP desactivados en BIOS.

### A14.3 — Los auriculares/altavoces USB o jack no funcionan

**P:** Los auriculares/altavoces USB o jack no funcionan

**Pasos:**
1. Prueba otro puerto y otra entrada (auriculares vs micrófono).
2. **Configuración → Sistema → Sonido → Salida**: elige el dispositivo correcto.
3. **Administrador de dispositivos → Procesamiento de sonido** → desactivar/activar.
4. Si es Bluetooth: A7.4.
5. Si es jack de 3,5 mm en portátiles con un solo conector: usa un divisor (splitter) o configura el equipo para micrófono/auricular por separado.

### A14.4 — El equipo reconecta o desconecta USB constantemente

**P:** El equipo reconecta o desconecta USB constantemente

**Pasos:**
1. Desactiva el ahorro de energía del hub raíz (A3.8 paso 3).
2. Desactiva/habilita los **Controladores de bus serie universal**.
3. Prueba con otro cable: los cables de carga de bajo costo no dan corriente/estabilidad suficiente.
4. Actualiza el chipset: **Administrador de dispositivos → Sistema → Actualizar controlador** o desde el fabricante del equipo.
5. Si desconecta discos externos: usa el cable y adaptador incluidos; evita hubs sin fuente propia.

---

## A15. Información del equipo y cómo pedir ayuda

### A15.1 — ¿Cómo obtengo la información de mi equipo para soporte?

**P:** ¿Cómo obtengo la información de mi equipo para soporte?

**Recopila esto antes de contactar a soporte (tarda 2 minutos):**
1. Versión de Windows: `Win+R` → `winver` → captura.
2. Información completa: `Win+R` → `msinfo32` → **Archivo → Exportar** (guarda un `.txt`).
3. Modelo del equipo: **Configuración → Sistema → Acerca de** (o `Win+R` → `msinfo32` → **Resumen de equipo**).
4. IP y red: `ipconfig /all`.
5. Mensaje de error **exacto** con captura (`Win+Mayús+S` para captura de pantalla) y la **hora exacta** en que ocurrió.
6. Qué cambiaste antes del fallo (actualización, programa, hardware).
7. Número de error/KB/código hexadecimal.

### A15.2 — ¿Cómo creo un USB de instalación/reparación de Windows?

**P:** ¿Cómo creo un USB de instalación/reparación de Windows?

**Pasos:**
1. Descarga la **Herramienta de creación de medios** de Microsoft (`microsoft.com/software-download`) en un PC con Internet.
2. Ejecútala → **Crear medios de instalación para otro equipo** → versión y arquitectura (64 bits) → **Unidad flash USB** (8 GB+).
3. Para arrancar desde él: reinicia y entra al **BIOS/UEFI** (Supr, F2, F10, Esc — según fabricante) → **Boot/Arranque** → pon el USB primero. Guarda y sal.
4. Desde el USB elige: **Instalar ahora** (instalación limpia) o **Reparar el equipo** (opciones avanzadas: restaurar, símbolo del sistema, desinstalar actualizaciones).

### A15.3 — ¿Qué es y cómo hago una captura de pantalla?

**P:** ¿Qué es y cómo hago una captura de pantalla?

**Pasos:**
1. `Win+Mayús+S` → selecciona área → la captura va al **Portapapeles** y a **Capturas** (`Win+V` para ver el historial de portapapeles si está activado).
2. Pantalla completa: `ImpPnt` (o `Fn+ImpPnt`) → se guarda en `Imágenes\Capturas de pantalla`.
3. Guardar: pega en Paint/Word → **Guardar como**.
**Para soporte, adjunta siempre:** la captura + `winver` + hora exacta.

### A15.4 — ¿Cómo sé qué cambió recientemente en mi equipo?

**P:** ¿Cómo sé qué cambió recientemente en mi equipo?

**Pasos:**
1. Programas instalados: **Configuración → Aplicaciones** → ordena por **Fecha de instalación**.
2. Actualizaciones: **Configuración → Windows Update → Historial de actualizaciones**.
3. Controladores recientes: **Administrador de dispositivos → Ver → Mostrar dispositivos ocultos**, luego ordena... o PowerShell:
```powershell
Get-WinEvent -LogName System -MaxEvents 50 | Where-Object {$_.ProviderName -like "*driver*"} | Format-Table TimeCreated, Message -AutoSize
```
4. Inicio: `Ctrl+Mayús+Esc` → **Inicio**.
5. Puntos de restauración: `sysdm.cpl` → **Protección del sistema → Crear**.

---

## A16. Mantenimiento preventivo y buenas prácticas

### A16.1 — Rutina mensual de mantenimiento (checklist)

**P:** Rutina mensual de mantenimiento (checklist)

**R:**

1. **Windows Update** al día (A4).
2. **Escaneo de Defender** rápido semanal + completo mensual (A12.1).
3. **Limpieza de disco** `cleanmgr` (A10.1).
4. **Comprobación de espacio** en C: (mínimo 15–20 % libre).
5. **Copias de seguridad** verificadas (A11.1).
6. **Reinicio real** una vez por semana (no apagado/hibernación).
7. **Contraseñas y 2FA** revisadas (A12.2).
8. **Temperatura/polvo**: si el equipo hace ruido o se calienta, limpiar con aire comprimido.
9. **Actualización de navegadores y Office**.
10. **Revisión de programas de inicio** (A1.2).

### A16.2 — Cómo evito que Windows se llene de basura

**P:** Cómo evito que Windows se llene de basura

**R:**

1. Activa **Storage Sense**: **Configuración → Sistema → Almacenamiento → Almacenamiento en uso → Liberación de espacio automática**.
2. Evita instalar programas "limpiadores milagro" (suelen ser adware).
3. No guardes descargas sueltas en el Escritorio: usa **Descargas** y archiva.
4. Vacía la Papelera periódicamente (o activa su vaciado automático).
5. Desinstala lo que no uses (A8.3).
6. Cambia la ubicación de las carpetas pesadas (Vídeos) a otra unidad (A10.1 paso 5).
7. No instales varias suites antivirus a la vez: solo Defender +, si acaso, una capa corporativa.

### A16.3 — Buenas prácticas de seguridad para usuarios básicos

**P:** Buenas prácticas de seguridad para usuarios básicos

**R:**

1. **Mantén Windows y navegador actualizados.**
2. **No instales software de fuentes desconocidas** ni "activadores"/cracks: son la vía #1 de malware.
3. **Verifica remitentes y enlaces** antes de hacer clic (A12.5).
4. **No conectes USB encontrados** en la calle.
5. **Bloquea el equipo** al levantarte: `Win+L`.
6. **Activa el cifrado BitLocker** si tu edición lo permite (Windows Pro) — ver **B8**.
7. **Haz copias de seguridad** y pruébalas (A11).
8. **No compartas tu contraseña**, ni con soporte: nadie legítimo te la pide por teléfono/chat.
9. Usa **cuentas estándar** para el día a día y eleva solo cuando sea necesario (A12.3).
10. En portátiles, **no lo dejes con pantalla abierta y desbloqueada** en público.

---

# PARTE B — NIVEL INTERMEDIO

**Perfil:** técnico de soporte nivel 1/2 con acceso administrativo. Se usan `services.msc`, `devmgmt.msc`, `gpedit.msc`, `regedit`, PowerShell y el símbolo del sistema con asumen conocimiento previo. Se marcan los pasos con riesgo.

---

## B1. Diagnóstico de red avanzado

### B1.1 — Cómo diagnostico problemas de red de forma sistemática

**P:** Cómo diagnostico problemas de red de forma sistemática

**Metodología por capas (modelo simplificado de 5 capas):**
| # | Capas | Qué comprobar | Herramienta |
|---|-------|---------------|-------------|
| 1 | Física/enlace | cable, LEDs, adaptador activo | `ncpa.cpl`, luces |
| 2 | IP | IP válida, máscara, puerta de enlace | `ipconfig /all` |
| 3 | Conectividad | llegar a la puerta de enlace y a Internet | `ping`, `tracert` |
| 4 | DNS | resolver nombres | `nslookup`, `Resolve-DnsName` |
| 5 | Aplicación/puerto | puerto específico abierto | `Test-NetConnection`, `telnet` |

**Comandos base (PowerShell o CMD como admin):**
```powershell
ipconfig /all
ping 127.0.0.1            # loopback: TCP/IP instalado
ping <IP-puerta-enlace>    # capa 2/3 local
ping 1.1.1.1              # salida a Internet sin DNS
Resolve-DnsName example.com
Test-NetConnection example.com -Port 443
tracert example.com
pathping example.com
netsh wlan show interfaces
```
**Regla de interpretación:**
- Falla `ping 127.0.0.1` → TCP/IP corrupto → reinstalar adaptador o `netsh int ip reset`.
- Falla el gateway → problema local (Wi-Fi/cable/router).
- Falla `1.1.1.1` pero no el gateway → ISP o firewall saliente.
- Falla DNS pero no IP → servidor DNS (cambiar DNS, ver A3.3).

### B1.2 — Reinicio completo de la pila de red de Windows

**P:** Reinicio completo de la pila de red de Windows

**R:**
```powershell
ipconfig /flushdns
ipconfig /release
ipconfig /renew
netsh winsock reset
netsh int ip reset
netsh interface ip set dnsservers name="Wi-Fi" dhcp
netsh interface ipv6 reset
Restart-Computer
```
**Efectos y precauciones:**
- `winsock reset` borra las entradas de **Winsock**: apps con LSP propio (VPN antiguas, antivirus con inspección) pueden dejar de funcionar hasta reinstalarse.
- `int ip reset` escribe el log en `%SystemRoot%\reset.log`.
- Si la IP está **estática**, vuelve a configurarla después (`ncpa.cpl` → IPv4 → Propiedades).
- En equipos corporativos con políticas de red, verifica que no rompas la configuración gestionada por GPO.

### B1.3 — El adaptador de red aparece con icono de advertencia o desaparece

**P:** El adaptador de red aparece con icono de advertencia o desaparece

**Causas y solución:**
1. **Código 28 / controlador ausente**: descarga el controlador del fabricante del equipo o del chip de red (Realtek, Intel, Qualcomm).
2. **Código 10 ("no puede iniciar")**: pruebas:
```powershell
Get-PnpDevice -Class Net | Where-Object Status -ne OK
Disable-PnpDevice -InstanceId "<id>" -Confirm:$false
Enable-PnpDevice  -InstanceId "<id>" -Confirm:$false
```
3. **El adaptador desaparece al suspend/reboot**: desactiva ahorro de energía: `ncpa.cpl` → adaptador → Propiedades → **Configurar → Administración de energía** → desmarcar "Permitir que el equipo apague este dispositivo".
4. **Código 56**: error del instalador de la interfaz → desinstala el adaptador (con "eliminar el controlador de este equipo") y reinicia para que Windows lo reinstale.
5. Si es **Wi-Fi que desaparece tras dormir**: Administrador de dispositivos → adaptador → Propiedades → **Administración de energía** → desactivar ahorro; y **Propiedades avanzadas** → **Modo de ahorro de energía inalámbrico = Desactivado**.

### B1.4 — Configurar IP estática, DNS y sufijo de dominio

**P:** Configurar IP estática, DNS y sufijo de dominio

**Gráfico:** `ncpa.cpl` → adaptador → Propiedades → **Protocolo de Internet versión 4** → Propiedades → **Usar la siguiente dirección IP**.
**PowerShell (adaptador "Ethernet"):**
```powershell
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.1.50 -PrefixLength 24 -DefaultGateway 192.168.1.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 192.168.1.1,1.1.1.1
Set-DnsClientGlobalSetting -SuffixSearchList @("empresa.local")
```
**Regresión a DHCP:**
```powershell
Set-NetIPInterface -InterfaceAlias "Ethernet" -Dhcp Enabled
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ResetServerAddresses
ipconfig /renew
```
**Errores comunes:** IP duplicada (`ping` responde desde otra IP local) → cambia la IP; máscara incorrecta (la puerta de enlace debe estar en la misma red); DNS no resuelve nombres internos sin el sufijo.

### B1.5 — Firewall de Windows avanzado: crear una regla

**P:** Firewall de Windows avanzado: crear una regla

**Cuándo:** un servicio o aplicación necesita un puerto y no aparece en la lista simple.
**Pasos:**
1. `wf.msc` → **Reglas de entrada → Nueva regla…**
2. **Puerto → TCP/UDP → Puerto específico** (ej. `8080`).
3. **Permitir la conexión**.
4. Marca perfiles: **Dominio, Privado, Público** (solo los necesarios).
5. Nombre descriptivo: `APP - TCP 8080 entrada`.
6. Para restringir a una IP de origen: regla → Propiedades → **Alcance** → IP local/remota.
**PowerShell equivalente:**
```powershell
New-NetFirewallRule -DisplayName "APP TCP 8080" -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow -Profile Private
```
**Verificar:** `Get-NetFirewallRule -DisplayName "APP TCP 8080" | Get-NetFirewallPortFilter`
**Advertencia:** abrir puertos en el Perfil **Público** es de alto riesgo. Preferible siempre restringir a red privada.

### B1.6 — La Wi-Fi se desconecta o tiene mala señal

**P:** La Wi-Fi se desconecta o tiene mala señal

**Pasos:**
1. `netsh wlan show interfaces` → revisa **Señal** (dBm): por encima de −65 dBm es bueno; por debajo de −75 dBm es débil.
2. Desactiva el ahorro de energía: adaptador → Propiedades avanzadas → **Modo de ahorro de energía inalámbrico = Desactivado**; y Administración de energía → desmarcar apagado.
3. Controlador: prueba versión del fabricante en vez de la de Windows Update.
4. Cambia el canal/banda del router (A3.2). En 2.4 GHz usa 1/6/11; en 5 GHz los canales bajos.
5. Cambia la **banda preferida** del adaptador: Propiedades avanzadas → **Banda preferida = Preferir 5 GHz**.
6. Si es **802.11ac/ax** y baja a 802.11n: revisa incompatibilidad de seguridad (WPA3/WPA2 mixto) → prueba WPA2-Personal AES.
7. Mide con `netsh wlan show wlanreport` → genera un informe en `%ProgramData%\Microsoft\Windows\WLANReport\wlan-report-latest.html` con el histórico de desconexiones y su causa.

### B1.7 — Compartir Internet desde Windows (conexión compartida)

**P:** Compartir Internet desde Windows (conexión compartida)

**R:** Convertir el equipo en punto de acceso para otros dispositivos.
**Pasos:**
1. `ncpa.cpl` → adaptador con Internet → Propiedades → pestaña **Compartición** → permitir "Permitir que otros usuarios de red se conecten a través de la conexión de Internet de este equipo" → elegir el adaptador de destino.
2. Verificar que **Internet Connection Sharing (ICS)** esté activo: `services.msc` → **Compartición de conexión a Internet (ICS)** → Automático.
3. Ver la IP asignada al adaptador interno (normalmente `192.168.137.1`).
4. Si necesitas un punto de acceso Wi-Fi real: `netsh wlan set hostednetwork mode=allow ssid=MiRed clave=Clave1234` + `netsh wlan start hostednetwork` (Windows 10; en Windows 11 el hostednetwork está obsoleto → usa **Configuración → Red e Internet → Móvil hotspot** o **Wi-Fi Direct**).

### B1.8 — Pruebas de diagnóstico con `Test-NetConnection` y `netsh`

**P:** Pruebas de diagnóstico con `Test-NetConnection` y `netsh`

**R:**
```powershell
Test-NetConnection 192.168.1.1 -Port 443        # TCP handshake
Test-NetConnection example.com -TraceRoute
netsh interface ipv4 show ipstats               # estadísticas
netsh interface tcp show global                 # estado de TCP (RSC, chimney, RSS)
netsh wlan show drivers                         # capacidades Wi-Fi
netsh advfirewall show allprofiles               # perfil del firewall
netsh trace start capture=yes tracefile=C:\net.etl   # captura ETW de red (nivel experto)
```
Para leer la captura: `netsh trace convert C:\net.etl` o abrir el `.etl` en **Mensaje de red** / Wireshark tras convertir a `.pcapng` con `netsh trace` + `pktmon`.

---

## B2. Servicios de Windows

### B2.1 — Cómo funciona el SCM y cómo diagnosticar un servicio que no arranca

**P:** Cómo funciona el SCM y cómo diagnosticar un servicio que no arranca

**Conceptos:** cada servicio tiene un **tipo de inicio** (Automático, Automático (retrasado), Manual, Deshabilitado), un **cuenta de contexto** (LocalSystem, NetworkService, una cuenta de dominio) y **dependencias** (otros servicios que debe iniciar antes).
**Diagnóstico de "Error 1068: El servicio o el grupo de dependencias no se pudo iniciar":**
1. Abre el servicio → pestaña **Dependencias** → anota qué servicios depende.
2. Arranca cada dependencia en orden manualmente (`net start <nombre>`).
3. Comprueba el **Registro de eventos → Registro de Windows → Aplicación y Servicios → Microsoft → Windows → Servicio de control de servicios** (log `Service Control Manager`).
4. Causas frecuentes: cuenta de servicio sin permisos, DLL faltante, servicio dependiente deshabilitado, antivirus que bloquea.
**Diagnóstico con PowerShell:**
```powershell
Get-Service | Where-Object StartType -eq Disabled
Get-WinEvent -LogName System -FilterXPath "*[System[ProviderName='Service Control Manager']]" -MaxEvents 30 |
  Format-Table TimeCreated, Id, Message -AutoSize
sc qc "NombreServicio"
```

### B2.2 — Servicios que debes saber gestionar

**P:** Servicios que debes saber gestionar

**R:**

| Servicio (nombre corto) | Nombre en GUI | Función | Recomendación |
|---|---|---|---|
| `wuauserv` | Windows Update | descarga de actualizaciones | reiniciar para desbloquear updates |
| `BITS` | Transferencia inteligente en segundo plano | descargas en background | reiniciar con wuauserv |
| `Spooler` | Spooler de impresión | cola de impresión | reiniciar ante errores de impresión |
| `wlan svc` | Configuración de autoconfiguración inalámbrica | Wi-Fi | Automático |
| `Dnscache` | Cliente DNS | caché DNS | Automático |
| `MpsSvc` | Firewall de Windows | seguridad | no deshabilitar |
| `WinDefend` | Antivirus de Microsoft Defender | seguridad | no deshabilitar |
| `TrustedInstaller` | Windows Modules Installer | actualizaciones/DISM | Manual |
| `RemoteRegistry` | Registro remoto | acceso remoto al reg | **Deshabilitado** por seguridad |
| `LanmanServer` | Servidor | compartir archivos | Automático si compartes |
| `LanmanWorkstation` | Estación de trabajo | acceder a recursos | Automático |
| `wsearch` | Windows Search | índice | Manual si el disco va al 100 % |
| `SysMain` | Superfetch/Preload | precarga de apps | deshabilitar solo para probar en SSD con cuello |
| `WerSvc` | Reporte de errores de Windows | envío de minidumps | Manual |

### B2.3 — Un servicio se reinicia solo o entra en bucle de fallo

**P:** Un servicio se reinicia solo o entra en bucle de fallo

**Causas típicas:**
- Dependencia inestable (otro servicio que muere).
- Cuenta de servicio sin permisos sobre una ruta.
- El servicio cae por timeout de inicio (> 30 s).
**Diagnóstico:**
1. `sc qfailure "NombreServicio"` → muestra la política de reinicio (primera, segunda vez y reiniciar después de).
2. Ajusta la recuperación: `services.msc` → servicio → pestaña **Recuperación**: por ejemplo "Reiniciar el servicio" tras 1er y 2 fallo.
3. Busca el evento en **Registro de eventos → Sistema** con ID `7034`, `7031`, `7000`.
4. Comprueba el archivo de log propio del servicio.
**Comando para ajustar la recuperación:**
```text
sc failure "Spooler" reset= 86400 actions= restart/5000/restart/10000/restart/30000
```

### B2.4 — Cómo deshabilitar servicios con seguridad (qué no tocar)

**P:** Cómo deshabilitar servicios con seguridad (qué no tocar)

**NO deshabilitar nunca (rompe Windows o la seguridad):**
`RpcSs`, `DcomLaunch`, `LSM`, `PlugPlay`, `Power`, `EventLog`, `SamSs`, `WinDefend`, `MpsSvc`, `Dhcp`, `Dnscache`, `LanmanWorkstation`, `CryptSvc`, `TrustedInstaller`, `RpcEptMapper`, `Schedule`, `profsvc`.
**Seguros de deshabilitar si no los usas (con impacto indicado):**
- `RemoteRegistry` → siempre deshabilitado por defecto, buena práctica.
- `Fax` → si no usas fax.
- `MapsBroker` → mapas offline.
- `WSearch` → si el disco va al 100 % y usas SSD (búsqueda sin índice).
- `XblAuthManager` / `XblGameSave` → servicios Xbox si no juegas (no están en Windows 11 recientes).
- `wisvc` (Servicio de Windows Insider) → solo si no eres Insider.
- `DiagTrack` → telemetría; deshabilitarla puede romper parte de diagnósticos y no siempre se recomienda en empresas.
**Advertencia:** siempre crear un punto de restauración antes de tocar servicios (B16) y anotar el estado original.

---

## B3. Rendimiento y procesos

### B3.1 — Cómo identificar el cuello de botella real

**P:** Cómo identificar el cuello de botella real

**Pasos:**
1. Administrador de tareas → pestañas **Procesos**, **Rendimiento** y **Inicio**.
2. En **Rendimiento**, mira la gráfica de 60 s de CPU, Memoria, Disco, Red, GPU.
3. Abre **Monitor de recursos** (`resmon`) → pestañas **CPU, Memoria, Disco, Red** con barras por proceso.
4. Abre **Monitor de rendimiento** (`perfmon`) → contadores clave:
   - `% Processor Time` (CPU) — sostenido > 85 % es saturación.
   - `Available MBytes` (memoria) — < 500 MB es crítico.
   - `% Disk Time` y `Avg. Disk Queue Length` — cola > 2 s indica disco saturado.
   - `Pages/sec` — alto = falta de memoria.
   - `Private Bytes` por proceso — crecimiento continuo = fuga de memoria.
5. **Regla:** el recurso con uso sostenido alto y con cola es el cuello de botella.

### B3.2 — Programa con fuga de memoria (crece sin parar)

**P:** Programa con fuga de memoria (crece sin parar)

**Pasos:**
1. Confirma: `Ctrl+Mayús+Esc` → columna **Memoria** → el proceso crece constantemente.
2. Reinicia el proceso.
3. Comprueba si hay actualización del programa.
4. Si es un servicio/producción, captura un **volcado de memoria** para análisis (nivel experto **C13**):
```powershell
Get-Process -Name "proceso" | Select-Object Id, @{n='MB';e={[int]($_.WS/1MB)}}
```
5. Para matarlo de forma controlada: `Stop-Process -Id <pid> -Force`.
6. Si ocurre tras actualizar un driver o app, deshaz la actualización.

### B3.3 — Administrador de tareas no responde o no muestra procesos

**P:** Administrador de tareas no responde o no muestra procesos

**Pasos:**
1. `Ctrl+Alt+Supr` → **Administrador de tareas** (abre en modo seguro si el escritorio está colgado).
2. Si no abre: `Win+R` → `taskmgr`.
3. Desde PowerShell: `Start-Process taskmgr`.
4. Si Windows está muy colgado: `Ctrl+Mayús+Esc` falla → reinicia la máquina; si es frecuente → `resmon` y `eventvwr` para ver si hay errores de recursos (Event ID 2004 de Resource-Exhaustion-Detector: "Windows detectó una falta de memoria virtual").
5. Aumenta el pagefile si recibes ese evento (A2.2).

### B3.4 — Optimización de rendimiento en SSD (ajustes recomendados)

**P:** Optimización de rendimiento en SSD (ajustes recomendados)

**R:**

1. **No desfragmentar el SSD**: usa `Optimizar unidades` → Windows aplica **TRIM** automáticamente.
2. Verifica TRIM:
```powershell
fsutil behavior query DisableDeleteNotify
```
Debe devolver `0` (TRIM habilitado).
3. Desactiva la búsqueda indexada pesada si no la usas: `services.msc` → `WSearch` → Manual.
4. Verifica que esté en modo AHCI (BIOS); sin AHCI el SSD va más lento.
5. Deja **15–20 % de espacio libre** en C:.
6. Activa el **modo ráfaga** y desactiva la compresión de página si el SSD es pequeño:
```powershell
fsutil behavior set DisableCompression 1
```
(Úsalo solo si lo necesitas; por defecto déjalo.)

### B3.5 — Configurar y monitorear el pagefile

**P:** Configurar y monitorear el pagefile

**R:**
```powershell
# Consultar
Get-CimInstance Win32_PageFileUsage | Select Name, AllocatedBaseSize, CurrentUsage
# Tamaño fijo (8 GB) — requiere reinicio
$cs = Get-CimInstance Win32_ComputerSystem
if ($cs.AutomaticManagedPagefile) {
  Set-CimInstance -InputObject $cs -Property @{AutomaticManagedPagefile=$false}
}
Get-CimInstance Win32_PageFileSetting | Set-CimInstance -Property @{InitialSize=8192; MaximumSize=8192}
```
**Regla:** tamaño inicial = 1,5 × RAM; máximo = 3 × RAM (o el doble si hay RAM justa). En SSD moderno, la gestión automática de Windows es aceptable; fija tamaño solo si ves errores 2004 del Detector de agotamiento de recursos o si quieres evitar el crecimiento.

---

## B4. Actualizaciones y mantenimiento de parches

### B4.1 — Diagnóstico avanzado de Windows Update

**P:** Diagnóstico avanzado de Windows Update

**Orden recomendado:**
1. Espacio en disco y hora correcta.
2. Reinicio de componentes (A4.1 paso 4).
3. `DISM /Online /Cleanup-Image /RestoreHealth` + `sfc /scannow`.
4. Comprueba la **salud del almacén de componentes**:
```powershell
DISM /Online /Cleanup-Image /CheckHealth
DISM /Online /Cleanup-Image /ScanHealth
```
5. Revisa logs:
   - `%SystemRoot%\WindowsUpdate.log` (texto plano desde Windows 10).
   - **Registro de eventos → Aplicaciones y Servicios → Microsoft → Windows → WindowsUpdateClient**.
6. Ejecuta el solucionador **Windows Update** desde `control.exe /name Microsoft.Troubleshooting` o **msdt.exe /id WindowsUpdateDiagnostic**.
7. Comprueba si hay política que lo bloquea: `gpresult /h C:\gp.html` → revisa "Configuración del equipo → Componentes de Windows → Windows Update".

### B4.2 — Cómo aplicar un paquete KB manualmente

**P:** Cómo aplicar un paquete KB manualmente

**R:**

1. Identifica la arquitectura (x64/x86) y versión de Windows (`winver`).
2. Busca el KB en **Catálogo de Microsoft Update** → descarga el `.msu` adecuado.
3. Instala:
```text
wusa.exe C:\Ruta\KB1234567.msu /quiet /norestart
```
   o doble clic en el `.msu`.
4. Verifica:
```powershell
Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 10
```
5. Si da `0x800f081f` (faltan archivos fuente): habilita "Editar recursos de características" o proporciona un `install.wim` con:
```text
DISM /Online /Add-Package /PackagePath:C:\Ruta\cab /LimitAccess /Source:X:\sources\sxs
```

### B4.3 — Pausar, aplazar y aprobar actualizaciones en un equipo

**P:** Pausar, aplazar y aprobar actualizaciones en un equipo

**Vía GPO local (Pro/Enterprise):** `gpedit.msc` →
- **Configuración del equipo → Plantillas administrativas → Componentes de Windows → Windows Update → Administrar la experiencia de usuario con las actualizaciones → Seleccionar cuándo recibir actualizaciones de calidad** → Activado + **Aplazar las actualizaciones de calidad** días = 15.
- **Configurar actualizaciones automáticas** → Activado → **4 – Programar un día y una hora**.
**Vía registro** (`regedit`): `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU`
- `NoAutoUpdate` = `1` (desactivar automático)
- `AUOptions` = `2/3/4/5`
- `ScheduledInstallDay` / `ScheduledInstallTime`
**Confirmar aplicación:** `gpupdate /force` y `gpresult /r`.

### B4.4 — Windows Update muestra errores de "requisitos de actualización"

**P:** Windows Update muestra errores de "requisitos de actualización"

**Errores comunes:**
- `0x80070002` / `0x80070003`: faltan archivos o C: sin espacio.
- `0x80073712`: manifiesto de componente corrupto → `DISM /RestoreHealth`.
- `0x800f0988`: purgar caché del componente → ver B4.5.
- `0x8024200D`: paquete descargado corrupto → borrar `C:\Windows\SoftwareDistribution\Download` (tras `net stop wuauserv`).
- `0x80070422`: servicio Windows Update deshabilitado → Automático.
- `0x8007000D`: XML/Actualizador corrupto → `sfc /scannow`.

### B4.5 — Purgar el almacén de componentes de forma segura

**P:** Purgar el almacén de componentes de forma segura

**R:**
```powershell
Stop-Service wuauserv, bits -Force
Remove-Item "$env:SystemRoot\SoftwareDistribution\Download\*" -Recurse -Force
Start-Service bits, wuauserv
DISM /Online /Cleanup-Image /StartComponentCleanup
DISM /Online /Cleanup-Image /AnalyzeComponentStore
DISM /Online /Cleanup-Image /RestoreHealth
sfc /scannow
```
**Nota:** `StartComponentCleanup` limpia versiones anteriores de componentes; es seguro, pero ya no podrás desinstalar ese acumulativo tras ejecutarlo. `ResetBase` (`/StartComponentCleanup /ResetBase`) elimina **todas** las versiones anteriores: **no podrás desinstalar ninguna actualización ya instalada**. Úsalo solo para liberar espacio en imágenes limpias.

---

## B5. Cuentas, UAC y permisos de archivo

### B5.1 — Diagnosticar "Acceso denegado" en archivos y carpetas

**P:** Diagnosticar "Acceso denegado" en archivos y carpetas

**Metodología:**
1. **Propiedades → Seguridad → Avanzadas → Verificar efectivos** (Effective Access) → selecciona usuario → comprueba qué permiso falta.
2. Si falta: **Editar → Agregar → usuario → Verificar nombres → Aceptar** → marcar permiso faltante.
3. Si el dueño es `TrustedInstaller` o `SYSTEM` y no puedes editar: **Avanzadas → Propietario → Cambiar** → tu usuario → marcar "Reemplazar propietario de subcontenedores y objetos" → aplicar.
4. **Problema de herencia:** si la carpeta hereda permisos incorrectos, en Avanzadas → **Cambiar configuración** → activar **"Esta entrada, sus hijos y/o nietos reemplazarán las entradas de permisos heredados"**.
5. Permisos denegados explícitos tienen **prioridad** sobre los concedidos → elimina las entradas **Denegar**.
6. Verifica con:
```powershell
Get-Acl "C:\Ruta" | Format-List
icacls "C:\Ruta" /grant usuario:(OI)(CI)F
```
`(OI)` = heredar a objetos, `(CI)` = heredar a contenedores, `F` = control total, `M` = modificar, `RX` = leer y ejecutar.

### B5.2 — Cómo funciona UAC y las cuentas de administrador (nivel técnico)

**P:** Cómo funciona UAC y las cuentas de administrador (nivel técnico)

**Modelo:** los administradores inician sesión con un **token de filtrado** (sin privilegios de administrador). La elevación crea un **token completo** mediante consentimiento (UAC) o credenciales.
**Ajustes de UAC (registro):** `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System`
- `EnableLUA` = `1` (activado; **nunca 0 en producción**)
- `ConsentPromptBehaviorAdmin` = 5 (preguntar en la consola), 2 (credenciales)
- `PromptOnSecureDesktop` = `1` (desktop seguro recomendado)
**Errores típicos:**
- "La aplicación no puede iniciarse porque falta el control de cuenta de usuario" → el app pide elevación sobre un manifiesto `requireAdministrator`; ejecuta como admin.
- Instaladores MSI no elevan → ejecuta `msiexec /i paquete.msi` desde consola elevada.
- "Control de cuentas de usuario ha desactivado esta aplicación" → el instalador no eleva correctamente → usa consola elevada.

### B5.3 — Cambiar el dueño (propietario) de archivos masivamente

**P:** Cambiar el dueño (propietario) de archivos masivamente

**R:**
```powershell
# Tomar propiedad de un árbol y dar control total a un usuario
$path = "D:\Datos\UsuarioAntiguo"
takeown /f "$path" /r /d y
icacls "$path" /grant "%USERNAME%":"(OI)(CI)F" /t /c
```
**Advertencia:** `takeown` y `icacls /t` modifican miles de entradas; hazlo solo tras confirmar que es la ruta correcta y teniendo respaldo. En rutas del sistema no hace falta: Windows las gestiona.

### B5.4 — Cuentas Microsoft vs locales vs de dominio

**P:** Cuentas Microsoft vs locales vs de dominio

**R:**

| Tipo | Perfil | Contraseña | Uso |
|---|---|---|---|
| **Microsoft** | sincroniza tema, Edge, OneDrive | en la nube | personal |
| **Local** | solo este equipo | en el equipo | equipos sin cuenta, equipos aislados |
| **Dominio (Azure AD / Entra ID o AD DS)** | política corporativa, GPO | gestionada por IT | empresas |
**Diagnóstico:** `whoami /user` (SID), `whoami /groups` (grupos y nivel de elevación `S-1-16-12288` = admin elevado, `S-1-16-8192` = medio/básico).
**Errores:** "Windows no puede conectarte a tu cuenta" → contraseña Microsoft cambiada, problema de red o de token → `dsregcmd /status` en equipos unidos a Entra ID.

---

## B6. Aplicaciones, compatibilidad y arranque

### B6.1 — Programa que falla solo al iniciar Windows (crash en autostart)

**P:** Programa que falla solo al iniciar Windows (crash en autostart)

**Pasos:**
1. Identifica el lanzador: `Ctrl+Mayús+Esc` → **Inicio** → desactiva el elemento sospechoso.
2. **Arranque limpio** para aislar:
   - `msconfig` → **Servicios** → marcar **Ocultar todos los servicios de Microsoft** → **Deshabilitar todos**.
   - `msconfig` → **Inicio** → **Abrir Administrador de tareas** → desactivar todo.
   - Reiniciar. Si el problema desaparece, habilita servicios/elementos **de uno en uno** hasta reproducir.
3. Reinstala el programa si vuelve a fallar al habilitarlo.
4. Comprueba el **Registro de eventos → Aplicaciones** → errores de aplicación con ID `1000`/`1001` → el nombre del módulo caído (`faulting module`) te dice qué `.dll` falla (búscala en el directorio del programa).

### B6.2 — Aplicaciones UWP/Store que no se inician (error 0x80070005, 0x8007007E, 0x803F7000)

**P:** Aplicaciones UWP/Store que no se inician (error 0x80070005, 0x8007007E, 0x803F7000)

**Pasos:**
1. Comprueba hora y zona horaria correctas.
2. Restablece la app: **Configuración → Aplicaciones → [app] → Opciones avanzadas → Restablecer**.
3. Re-registra:
```powershell
Get-AppxPackage -AllUsers | Foreach {Add-AppxPackage -DisableDevelopmentMode -Register "$($_.InstallLocation)\AppXManifest.xml"}
```
4. Error `0x803F7000` → la app no está disponible para tu región o cuenta → revisa región en **Configuración → Tiempo e idioma → País o región**.
5. Error `0x80073CF3` → faltan dependencias o hay espacio → libera espacio e instala dependencias desde el Catálogo.
6. Si el problema es de **todos** los UWP y afecta al Menú Inicio: crea un usuario nuevo de prueba (A9.1) → si allí funciona, perfil dañado → **C15**.

### B6.3 — Ejecutar un programa en modo de compatibilidad

**P:** Ejecutar un programa en modo de compatibilidad

**Pasos:**
1. Clic derecho en el `.exe` → **Propiedades → Compatibilidad**:
   - **Ejecutar el asistente para solucionar problemas de compatibilidad** (recomendado).
   - **Ejecutar este programa en modo de compatibilidad de:** Windows 8 / Windows 7 / Windows Vista.
   - **Ejecutar como administrador** (siempre, si el programa lo requiere).
2. En Windows 11 también: **Propiedades → Compatibilidad → Modo de compatibilidad**.
3. Si el programa falla por falta de DirectX/Visual C++/DirectPlay:
```powershell
# DirectPlay (juegos antiguos)
Enable-WindowsOptionalFeature -Online -FeatureName "DirectPlay" -All
```
4. Si el programa necesita ruta sin espacios y no la soporta: instálalo en `C:\Apps\...`.
5. Ejecuta el **Asistente de compatibilidad de programas** desde Inicio si el menú contextual no funciona.

### B6.4 — Cómo aislar un problema de aplicación (método)

**P:** Cómo aislar un problema de aplicación (método)

**R:**

1. ¿Falla en **otra cuenta** de usuario? → problema de perfil.
2. ¿Falla en **otro equipo**? → problema de la app/licencia/datos.
3. ¿Falla en **modo seguro**? → no, es programa externo.
4. ¿Falla con **Internet**? → red/firewall/proxy.
5. ¿Falla con **datos nuevos** (archivo de prueba)? → archivo corrupto.
6. ¿Falla **después de una actualización**? → regresión → desinstala el update/app.
7. Habilita **logs** del programa y **Registro de eventos → Aplicaciones**.

---

## B7. Discos y particiones

### B7.1 — Administración de discos: crear, extender, reducir particiones

**P:** Administración de discos: crear, extender, reducir particiones

**Herramienta:** `diskmgmt.msc` o PowerShell:
```powershell
Get-Disk | Format-Table Number, FriendlyName, Size, PartitionStyle
Get-Partition -DiskNumber 0
Get-Volume
```
**Operaciones comunes:**
- **Reducir** un volumen: `diskmgmt.msc` → clic derecho → **Reducir volumen** (Windows no puede reducir detrás de archivos inmovibles; prueba con `RESIZE-PARTITION -DriveLetter C -Size 100GB` y si falla, desactiva pagefile/hibernación y desfragmenta).
- **Extender** un volumen: solo se puede si hay espacio **No asignado contiguo y a la derecha**.
- **Crear partición:** espacio no asignado → clic derecho → **Nuevo volumen simple** → NTFS, asignar letra.
- **Cambiar letra:** clic derecho → **Cambiar letra y rutas de unidades**.
**Reglas importantes:**
- **No se puede** extender una partición desde otro disco (sin discos dinámicos/RAID).
- Particiones MBR admiten máximo 4 primarias o 3 primarias + 1 extendida.
- **GPT** es obligatorio para UEFI/Win11.

### B7.2 — Disco aparece como "Sin inicializar" o "Desconocido/no inicializado"

**P:** Disco aparece como "Sin inicializar" o "Desconocido/no inicializado"

**R:** Windows no reconoce la tabla de particiones. Puede ser un disco nuevo, un disco usado en Linux/Mac, o un disco dañado.
**Pasos:**
1. **Comprueba si contiene datos importantes**: si los tiene, **no inicialices** (inicializar borra/reescribe la tabla). Usa software de recuperación desde otro equipo.
2. Si es disco nuevo: `diskmgmt.msc` → clic derecho en **Sin inicializar** → **Inicializar disco** → **GPT** (recomendado).
3. Luego crea un volumen nuevo (B7.1).
4. Si el disco aparece con **tamaño 0** o no aparece: prueba otro cable/puerto; en `diskpart → list disk`; si tampoco, es fallo físico.
5. PowerShell para inicializar (borra datos):
```powershell
Initialize-Disk -Number 1 -PartitionStyle GPT
New-Partition -DiskNumber 1 -UseMaximumSize -DriveLetter D | Format-Volume -FileSystem NTFS -NewLabel "Datos"
```
**Advertencia:** `Initialize-Disk` y `Format-Volume` destruyen datos.

### B7.3 — CHKDSK: cuándo sí y cuándo no

**P:** CHKDSK: cuándo sí y cuándo no

**R:**
```text
chkdsk C:                 # solo lectura, informa
chkdsk C: /f              # corrige errores lógicos
chkdsk C: /r              # localiza sectores malos y recupera lectura (incluye /f)
chkdsk C: /f /x            # fuerza desmontaje del volumen
```
**Cuándo ejecutarlo:**
- Tras un apagado brusco, errores "El índice $Mft contiene una entrada incorrecta", discos "Sucio" (`fsutil dirty query C:`).
- Como parte de diagnóstico de corrupción de archivos.
**Cuándo NO hacerlo sin respaldo:**
- Si SMART está en `Pred Fail` o el disco hace ruidos: `chkdsk /r` puede **acelerar** la destrucción. En ese caso, **copia los datos primero** y reemplaza el disco.
- En discos de red/NAS o RAID con problemas, sigue el procedimiento del fabricante.
**Verificar que quedó limpio:** `fsutil dirty query C:` → "Está limpio" / no sucio.

---

## B8. Copias de seguridad, cifrado y BitLocker

### B8.1 — Cómo crear y restaurar una copia con WBAdmin (imagen completa)

**P:** Cómo crear y restaurar una copia con WBAdmin (imagen completa)

**R:**
```powershell
# Requiere unidad externa NTFS con suficiente espacio
wbadmin start backup -backupTarget:E: -include:C: -allCritical -quiet
# Listar copias
wbadmin get versions
# Restaurar (Windows Server o WinRE)
wbadmin start systemstaterecovery -version:10/02/2026-02:00 -quiet
```
**Notas:**
- `-allCritical` incluye las particiones necesarias para arrancar (EFI, MSR, recuperación).
- La restauración de estado del sistema se hace desde **WinRE → Restaurar la imagen del sistema**.
- Alternativa gráfica: **Panel de control → Copia de seguridad y restauración (Windows 7)** (A11.1).

### B8.2 — BitLocker: activar, desactivar y recuperar

**P:** BitLocker: activar, desactivar y recuperar

**Requisitos:** edición Pro/Enterprise/Education, TPM 2.0 (o USB para arranque), Secure Boot recomendado.
**Activar:**
```powershell
Enable-BitLocker -MountPoint "C:" -EncryptionMethod XtsAes256 -UsedSpaceOnly -RecoveryKeyPath "E:\Claves"
manage-bde -status C:
```
   Alternativa gráfica: `control.exe /name Microsoft.BitLockerDriveEncryption`.
**Importante:** guarda la **clave de recuperación** en tu cuenta Microsoft o en AD/Entra ID **antes** de cualquier problema. Sin ella, si el TPM se "enreda" (cambio de hardware/BIOS), el disco es **irrecuperable**.
**Recuperar:** al aparecer "Introduce la clave de recuperación", ve a `aka.ms/myrecoverykey` (cuenta Microsoft) o al portal corporativo. Clave de 48 dígitos.
**Pausar/desactivar:**
```powershell
Suspend-BitLocker -MountPoint "C:"     # temporal (actualizaciones de firmware)
Disable-BitLocker -MountPoint "C:"      # desencripta (tarda; no apagues)
manage-bde -protectors -disable C: -RebootCount 1
```
**Diagnóstico:**
```powershell
manage-bde -status
manage-bde -protectors -get C:
Get-BitLockerVolume | Select MountPoint, VolumeStatus, EncryptionPercentage, KeyProtector
```
**Errores comunes:** "El TPM no está listo" → reinicia, limpia el TPM (`tpm.msc` → **Borrar TPM** solo si tienes la clave de recuperación); "Grupo de protección no disponible" → clave no presente.

### B8.3 — BitLocker y suspender antes de actualizar firmware

**P:** BitLocker y suspender antes de actualizar firmware

**Regla:** antes de actualizar BIOS/UEFI o controladores de chipset, **suspende BitLocker**:
```powershell
Suspend-BitLocker -MountPoint "C:" -RebootCount 1
```
Tras el reinicio y actualización, comprueba con `manage-bde -status C:` que volvió a **Protegido**. Si no se reactiva: `Resume-BitLocker -MountPoint "C:"`.
**Si se bloquea** tras actualizar BIOS sin suspender: introduce la clave de recuperación (B8.2).

### B8.4 — Copia de seguridad de certificados, llaves y datos importantes

**P:** Copia de seguridad de certificados, llaves y datos importantes

**R:**
```powershell
# Exportar certificados del usuario
certmgr.msc    # Consola de certificados → Personal → Certificados → Todas las tareas → Exportar
# Exportar llaves SSH
Copy-Item "$env:USERPROFILE\.ssh\*" "E:\Backup\.ssh\" -Recurse
# Exportar claves de registro del software con licencia
reg export "HKLM\SOFTWARE\TuAplicacion" E:\Backup\tuapp.reg
```
**Lista de qué respaldar:** Documentos/Descargas/Escritorio, claves de cifrado (BitLocker, .ssh), credenciales exportadas, archivos de perfil de Office (`.pst`, firmas), datos de programas con licencia, y el `recovery key` de las cuentas.

---

## B9. Reparación de Windows (SFC, DISM y componentes)

### B9.1 — Flujo completo de reparación de archivos del sistema

**P:** Flujo completo de reparación de archivos del sistema

**Ejecutar siempre en este orden (PowerShell/CMD como administrador):**
```powershell
DISM /Online /Cleanup-Image /CheckHealth
DISM /Online /Cleanup-Image /ScanHealth
DISM /Online /Cleanup-Image /RestoreHealth
sfc /scannow
```
**Interpretación de resultados:**
- `sfc`: **"No encontró infracciones de integridad"** → archivos del sistema OK → el problema es otro (driver, app, registro).
- `sfc`: **"Reparó los archivos con éxito"** → reinicia y verifica.
- `sfc`: **"No pudo reparar algunos archivos"** → obtén el detalle de los archivos dañados:
```text
findstr /c:"[SR]" %windir%\Logs\CBS\CBS.log > c:\sfcdetails.txt
notepad c:\sfcdetails.txt
```
  Reinstala esos archivos desde un `install.wim` de la misma versión (paso siguiente) o desde el USB de instalación (`boot.wim`) copiando el archivo original con `copy` desde la unidad de origen.
- `DISM` error `0x800f081f` → no hay origen de archivos fuente → proporciona `install.wim`/`install.esd` de la misma versión:
```text
DISM /Online /Cleanup-Image /RestoreHealth /Source:WIM:X:\sources\install.wim:1 /LimitAccess
```
**Nota:** DISM necesita el componente **TrustedInstaller** funcionando y espacio libre. En equipos corporativos con WSUS, puede requerir `/LimitAccess` + fuente local.

### B9.2 — Reparación de la pila de Winsock y de componentes de red

**P:** Reparación de la pila de Winsock y de componentes de red

**R:**
```powershell
netsh winsock reset catalog
netsh int ipv4 reset
netsh int ipv6 reset
netsh int tcp reset
ipconfig /flushdns
Restart-Computer
```
**Cuándo:** tras desinstalar VPN/antivirus con LSP, errores `10106`, `10013` al crear sockets, o apps de red que fallan en todas.
**Efecto secundario:** las VPN y las aplicaciones con drivers de filtro (LSP/WFP) deben reinstalarse o reconfigurarse.

### B9.3 — Restauración del sistema falla o no hay puntos

**P:** Restauración del sistema falla o no hay puntos

**Pasos:**
1. Comprueba que la **protección del sistema** esté activa: `sysdm.cpl` → **Protección del sistema** → en C: debe decir **Activada** → **Configurar** → activar "Protección del sistema".
2. Espacio dedicado: al menos 3–5 % del disco (configurable en el mismo diálogo).
3. Habilitar por PowerShell:
```powershell
Enable-ComputerRestore -Drive "C:\"
Checkpoint-Computer -Description "Antes de cambiar drivers" -RestorePointType MODIFY_SETTINGS
```
4. **Error 0x80070091 / 0x80040154** al restaurar → el almacén de restauración está dañado:
```powershell
Disable-ComputerRestore -Drive "C:\"
vssadmin delete shadows /for=C: /all      # ADVERTENCIA: borra todas las instantáneas
Enable-ComputerRestore -Drive "C:\"
Checkpoint-Computer -Description "Nuevo punto" -RestorePointType MODIFY_SETTINGS
```
5. **Restauración fallida con 0x80070005** → desactiva temporalmente antivirus de terceros y ejecuta en modo seguro.
6. Nota: la restauración **no** deshace archivos personales; solo sistema, registro, controladores y programas.

### B9.4 — Restablecer Windows manteniendo datos vs instalación limpia

**P:** Restablecer Windows manteniendo datos vs instalación limpia

**R:**

| Opción | Qué hace | Cuándo usarla |
|---|---|---|
| **Restablecer → Conservar mis archivos** | reinstala Windows y borra apps de terceros (muchas veces), conserva perfiles | corrupción persistente |
| **Restablecer → Quitar todo** | formatea y reinstala | malware grave, venta del equipo, problemas muy profundos |
| **Instalación limpia desde USB** | formateo total + Windows nuevo | máxima limpieza (B8/C8) |
**Ruta:** **Configuración → Sistema → Recuperación → Restablecer este PC** o WinRE → **Solucionar problemas**.
**Preparación:** respalda datos, anota licencias/clave de producto (`wmic path SoftwareLicensingService get OA3xOriginalProductKey`), descarga controladores y apps, y ten el **usuario de cuenta Microsoft** a mano (para volver a unirte).
**Advertencia:** "Quitar todo" borra **todo** el disco. Verifica que la copia existe.

---

## B10. Controladores y administrador de dispositivos

### B10.1 — Diagnóstico de códigos de error del Administrador de dispositivos

**P:** Diagnóstico de códigos de error del Administrador de dispositivos

**R:**

| Código | Significado | Solución típica |
|---|---|---|
| 0 / 1 | dispositivo no configurado / no puede iniciar | reinstalar controlador |
| 10 | no puede iniciar | driver incompatible o conflicto de recursos |
| 12 | no hay suficientes recursos libres | cambiar IRQ/ruta en BIOS, desactivar dispositivos |
| 14 | hay que asignar recursos manualmente | asignar en Propiedades → Recursos |
| 16 | Windows no puede verificar las asignaciones | dispositivo dañado o IRQ conflictiva |
| 19 | registro dañado al iniciar | `Delete upper/lower filters` |
| 22 | dispositivo deshabilitado | **Activar dispositivo** |
| 28 | controlador no instalado | instalar driver del fabricante |
| 31/32/37/38/39 | fallo al cargar el controlador | driver corrupto/incompatible |
| 39 | registro corrupto / bloqueado por Windows | filtrar `UpperFilters`/`LowerFilters` |
| 43 | el dispositivo reportó un error | driver/firmware o hardware dañado |
| 52 | firma digital no válida | test signing / driver no firmado |
| 56 | error del instalador de la interfaz | desinstalar + reiniciar |

### B10.2 — Cómo instalar un controlador correcto

**P:** Cómo instalar un controlador correcto

**Orden recomendado:**
1. **Windows Update → Actualizaciones opcionales → Actualizaciones de controlador** (Windows suele tener versiones WHQL validadas).
2. Sitio del **fabricante del equipo** (Dell/HP/Lenovo → número de serie) → controladores de chipset primero, luego los demás.
3. Sitio del **fabricante del componente** (NVIDIA/AMD/Intel/Realtek).
4. **No** uses "gestores de controladores" de terceros (Driver Booster, Snappy Driver): suelen instalar versiones incorrectas.

**Instalación limpia de un controlador:**
```powershell
# Localizar el dispositivo
Get-PnpDevice | Where-Object Class -eq "Display"
# Desinstalar QUITANDO el driver
pnputil /enum-drivers
pnputil /delete-driver oem42.inf /uninstall /force
```
Luego reinicia y deja que Windows lo reinstale, o instala el paquete `.inf` del fabricante:
```text
pnputil /add-driver C:\Drivers\GPU\*.inf /install
```

### B10.3 — Filtrar `UpperFilters`/`LowerFilters` rotos (códigos 19/31/39)

**P:** Filtrar `UpperFilters`/`LowerFilters` rotos (códigos 19/31/39)

**Síntoma:** CD/DVD, lector o dispositivo desaparece con error 19/31/39.
**Pasos:**
1. `regedit` → `HKLM\SYSTEM\CurrentControlSet\Control\Class\{GUID-de-la-clase}` (por ejemplo `{4d36e965-e325-11ce-bfc1-08002be10318}` = CD/DVD).
2. Elimina los valores **`UpperFilters`** y **`LowerFilters`** (NO borres `Class` ni otros).
3. Reinicia y reinstala el controlador.
**Advertencia:** borra exactamente esos valores en esa clave de clase. Copia la clave antes (`Archivo → Exportar`).

### B10.4 — Cómo hacer rollback de un controlador

**P:** Cómo hacer rollback de un controlador

**R:**

1. **Administrador de dispositivos** → dispositivo → clic derecho → **Propiedades → Controlador → Restaurar controlador** → "¿Desea restaurar el controlador de la versión anterior?".
2. Si no está disponible:
```powershell
pnputil /enum-drivers      # identifica el paquete oemXX.inf
pnputil /delete-driver oemXX.inf /uninstall /force
```
   y reinstala la versión anterior descargada.
3. O desinstala el dispositivo con **"Eliminar el controlador de este equipo"** y deja que Windows use el driver genérico.
4. Tras rollback, evita que Windows Update lo vuelva a instalar: **Configuración → Windows Update → Opciones avanzadas → Actualizaciones opcionales** (o pausa actualizaciones temporalmente).

### B10.5 — Controladores firmados y Modo de prueba (Test Signing)

**P:** Controladores firmados y Modo de prueba (Test Signing)

**R:** Windows exige firmas de Microsoft (WHQL) o de un CA confiable. Los controladores sin firma producen **código 52**.
**Opciones:**
1. Usa un driver firmado oficial (siempre preferible).
2. Firma con un certificado de prueba solo para desarrollo:
```text
bcdedit /set testsigning on
bcdedit /set nointegritychecks on        # NO recomendado en producción
```
   Reinicia. Aparecerá "Modo de prueba" en la esquina inferior derecha.
3. En equipos con **Secure Boot** activo no funcionará el modo de prueba → desactivar Secure Boot solo en laboratorio.
**Advertencia:** desactivar la comprobación de firmas reduce la protección contra rootkits. Nunca en equipos productivos.

---

## B11. Audio, vídeo y monitores (nivel técnico)

### B11.1 — El sonido se corta o tiene chasquidos (DPC latency / drivers)

**P:** El sonido se corta o tiene chasquidos (DPC latency / drivers)

**Pasos:**
1. Cambia la **tasa de muestreo**: **Configuración → Sistema → Sonido → Más opciones de sonido → Reproducción → dispositivo → Propiedades → Avanzadas** → prueba **24 bits, 44100 Hz** (o 48000).
2. Desactiva **Exclusivo**: misma ventana → pestaña **Avanzadas** → desmarcar "Permitir que las aplicaciones tomen el control".
3. Actualiza el driver de audio del fabricante (Realtek/Conexant) — el de Windows genérico suele dar problemas.
4. Desactiva efectos: pestaña **Mejoras** → desactivar todo.
5. Desactiva el ahorro de energía del adaptador: Propiedades → **Administración de energía** → desmarcar apagado.
6. Si es USB: prueba otro puerto (evitar USB 3.0 contiguo a 2.0) y desactiva el ahorro de energía de ese puerto.
7. Diagnóstico de latencia (nivel experto): `latencymon` (herramienta de terceros) para identificar el driver/DPC que causa cortes.

### B11.2 — Reproducción de vídeo congelada o artefactos (GPU)

**P:** Reproducción de vídeo congelada o artefactos (GPU)

**Pasos:**
1. Actualiza el controlador de gráficos: NVIDIA GeForce Experience / AMD Software / Intel Driver & Support Assistant.
2. Desactiva la aceleración por hardware en el navegador/app (A13.1 paso 5).
3. Reinicia el controlador: `Win+Ctrl+Mayús+B` (parpadea la pantalla y recarga el driver de vídeo sin reiniciar Windows).
4. Comprueba temperatura: si > 90 °C, limpieza de disipador y pasta térmica.
5. Prueba con el driver genérico (desinstalar con `pnputil` y reiniciar) para descartar.
6. Activa/Desactiva **GPU planificada** en equipos híbridos: **Configuración → Pantalla → Gráficos → Preferencias de gráficos** → elige "Alto rendimiento" para la app concreta.

### B11.3 — Multimonitor con escalado diferente (texto borroso en un monitor)

**P:** Multimonitor con escalado diferente (texto borroso en un monitor)

**Pasos:**
1. **Configuración → Sistema → Pantalla → Escala** → configura por monitor (Windows 10/11 permite escala independiente por pantalla).
2. Aplicaciones viejas con DPI bajo: Propiedades del `.exe` → Compatibilidad → **Cambiar ajustes de alta puntuación DPI → Administrar la alta puntuación DPI → Sobrescribir el comportamiento de alta puntuación DPI → Aplicación (Sistema) (Avanzado)**.
3. Si el texto queda gigante/minúsculo tras cambiar monitor: **Configuración → Sistema → Pantalla → Volver a la escala recomendada** y cierra/reabre las apps (el DPI solo se aplica al iniciar la app).

---

## B12. Impresión y spooler (nivel técnico)

### B12.1 — Diagnóstico del spooler de impresión

**P:** Diagnóstico del spooler de impresión

**R:**
```powershell
# Estado y reinicio limpio
Get-Service Spooler | Select Status, StartType
Stop-Service Spooler -Force
Remove-Item "$env:SystemRoot\System32\spool\PRINTERS\*" -Recurse -Force
Remove-Item "$env:SystemRoot\System32\spool\SERVERS\*" -Recurse -Force -ErrorAction SilentlyContinue
Start-Service Spooler
```
**Si se detiene constantemente:**
1. **Registro de eventos → Sistema** → origen **PrintService** → IDs `13`, `16`, `80` (errores de controlador).
2. Si el log **Microsoft-Windows-PrintService/Admin** tiene ID `80`: falta el controlador para la arquitectura de clientes (driver x86 en servidor x64): agrega en **Servidores de impresión → Propiedades → Controladores → Agregar → x86**.
3. Desinstala drivers huérfanos: `printmanagement.msc` → **Servidores → Controladores** → elimina los que no tengan impresora asociada.
4. Verifica cuentas de servicio y permisos en `%SystemRoot%\System32\spool\PRINTERS` (SYSTEM + Spooler con control total).

### B12.2 — Impresión de red con IP compartida o impresora TCP/IP

**P:** Impresión de red con IP compartida o impresora TCP/IP

**Agregar impresora manualmente:**
1. **Configuración → Bluetooth y dispositivos → Impresoras y escáneres → Agregar dispositivo → La impresora que quiero no está en la lista → Agregar una impresora con dirección TCP/IP o nombre de host**.
2. Dirección IP + puerto **Standard TCP/IP**. Si Windows detecta el puerto, elige "Generic Network Printer" o instala el `.inf` del fabricante.
3. Para impresoras compartidas de servidor: `\\servidor\impresora`.
4. Puertos: LPR/LPD (`515`), Raw/`9100`, IPP/HTTPS (`631`/`443`). Prueba:
```powershell
Test-NetConnection 192.168.1.100 -Port 9100
```
5. Verifica el estado del puerto: `printui` → `C:\Windows\System32\printui.exe /s /t2` (lista de puertos TCP/IP).

---

## B13. VPN, dominio y red corporativa

### B13.1 — Conexión a dominio: "No se puede unir al dominio" o error de credenciales

**P:** Conexión a dominio: "No se puede unir al dominio" o error de credenciales

**Causas y solución:**
1. **DNS incorrecto**: la máquina debe usar el DNS del dominio (`ipconfig /all` → DNS server). Si usa un DNS público, no resuelve `_ldap._tcp.dc._msdcs.empresa.local`.
2. **Reloj desviado** > 5 min → falla Kerberos → sincroniza (`w32tm /resync /force`).
3. **Nombre de equipo duplicado** → renombra.
4. **Usuario sin cuota/permiso** en AD para crear objetos de equipo → pide al admin que lo haga o que asigne el privilegio.
5. **Dominio en modo mixto/funcionalidad** → revisa con `netdom query fsmo`.
**Comandos útiles:**
```powershell
Test-ComputerSecureChannel -Verbose                 # verifica canal seguro con el dominio
Test-ComputerSecureChannel -Repair -Credential (Get-Credential)
w32tm /query /status
Test-NetConnection dc01.empresa.local -Port 389
Test-NetConnection dc01.empresa.local -Port 88     # Kerberos
```
**Error "El dispositivo no es compatible con este servicio de Active Directory"** → Windows Home no se puede unir a dominio (solo a Entra ID con licencia).

### B13.2 — "El recurso de red no está disponible" / error de autenticación a recursos de dominio

**P:** "El recurso de red no está disponible" / error de autenticación a recursos de dominio

**Pasos:**
1. Comprueba canal seguro: `Test-ComputerSecureChannel`.
2. Borra credenciales guardadas: `control /name Microsoft.CredentialManager` → **Credenciales de Windows** → elimina las del recurso.
3. Renueva Kerberos: `klist purge` (borra tickets) y vuelve a acceder.
4. Comprueba hora, DNS y que el **FQDN** sea correcto (`\\servidor.empresa.local\share`, no solo `\\servidor`).
5. Verifica políticas: `gpresult /h C:\gp.html` → revisa "Configuración de usuario → Carpetas redirigidas / Plantillas de inicio".
6. Si da `NT_STATUS_ACCESS_DENIED` o `0x80070035`: revisa permisos NTFS + compartir en el servidor (B5.1) y que el firewall permita SMB (445).

### B13.3 — Unirse a Azure AD / Entra ID (cuenta de trabajo o escuela)

**P:** Unirse a Azure AD / Entra ID (cuenta de trabajo o escuela)

**Pasos:**
1. **Configuración → Cuentas → Acceder a un trabajo o escuela → Conectar** → introduce la cuenta corporativa → sigue el proceso (MDM enrollment si aplica).
2. Verificar:
```powershell
dsregcmd /status
```
   Busca `AzureAdJoined : YES`, `DomainJoined : NO`, y el estado de `AzureAdPrt` (Primary Refresh Token).
3. **Errores:**
   - `0x8007007e`, `0x8007232b` → DNS/URLs de Microsoft bloqueadas por el proxy → requiere acceso a `login.microsoftonline.com`, `device.login.microsoftonline.com`, `enterpriseregistration.windows.net`.
   - "Tu organización no permite el inicio de sesión desde este dispositivo" → política condicional → revisa con IT.
4. Si el dispositivo quedó en estado mixto/rechazado: `dsregcmd /leave` + `dsregcmd /join`.

### B13.4 — VPN corporativa con errores específicos

**P:** VPN corporativa con errores específicos

**R:**

| Error | Causa probable | Solución |
|---|---|---|
| 789 / 809 | IKE falla, puerto 500/4500 bloqueados o L2TP sin clave | abrir UDP 500/4500/4500 y 1701/1723; verificar PSK |
| 792 / 793 | autenticación fallida | credenciales, certificado de cliente |
| 806 | el equipo no llega al servidor | red/firewall/NAT-T |
| 619 | el servidor no responde | estado del servidor VPN |
| 628/631 | no hay conexión | ISP bloquea PPTP (PPTP está obsoleto; usar IKEv2/SSTP) |
| 691 | credenciales incorrectas | usuario/dominio/OTP |
**Recomendación de protocolo:** **IKEv2** (rápido, reconexión móvil) > **SSTP** (puerto 443, atraviesa firewalls) > **L2TP/IPsec** (requiere PSK) > **PPTP** (obsoleto, inseguro, evitar).

### B13.5 — Proxy corporativo y PAC

**P:** Proxy corporativo y PAC

**Comprobar:**
```powershell
netsh winhttp show proxy
Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings" |
  Select ProxyEnable, ProxyServer, AutoConfigURL
```
**Restablecer:**
```powershell
netsh winhttp reset proxy
# y en Internet Options → Conexiones → Configuración de red → Desactivar proxy automático / configuración manual
```
**Scripts PAC:** si `AutoConfigURL` apunta a un `.pac` que no carga → el navegador usa directo y falla en intranet → prueba con `Test-NetConnection proxy.empresa.local -Port 8080`.

---

## B14. Registro de Windows

### B14.1 — Cómo trabajar con el registro de forma segura

**P:** Cómo trabajar con el registro de forma segura

**Estructura:**
| Cola | Contenido | Usuario |
|---|---|---|
| `HKEY_LOCAL_MACHINE (HKLM)` | equipo, software, controladores | global, requiere admin |
| `HKEY_CURRENT_USER (HKCU)` | configuración del usuario actual | solo ese usuario |
| `HKEY_CLASSES_ROOT` | asociaciones de archivo, COM | combinación HKLM/HKCU |
| `HKEY_USERS` | todos los perfiles | admin |
| `HKEY_CURRENT_CONFIG` | hardware en uso | derivada |
**Reglas de oro:**
1. **Siempre exportar antes**: clic derecho en la clave → **Exportar** (guarda `.reg`).
2. **Nunca editar** un valor sin saber exactamente qué hace: un error en `Run`, `Shell`, `Winlogon` o `Services` puede impedir el arranque.
3. Preferir siempre la interfaz gráfica o PowerShell equivalente.
4. Editar solo **valores** (DWORD, REG_SZ, REG_EXPAND_SZ), no borrar claves completas sin verificar.
5. Para revertir: doble clic en el `.reg` exportado o `reg import archivo.reg`.

**Copiar/eliminar masivamente (cuidado):**
```powershell
reg export "HKLM\SOFTWARE\TuClave" C:\backup\tuclave.reg
reg import C:\backup\tuclave.reg
```

### B14.2 — Claves y valores útiles para soporte

**P:** Claves y valores útiles para soporte

**R:**

| Ruta | Valor | Uso |
|---|---|---|
| `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run` | (cadena) | programas que arrancan con Windows (HKCU = solo usuario) |
| `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU` | `AUOptions` | forzar configuración de actualizaciones (B4.3) |
| `HKLM\SYSTEM\CurrentControlSet\Control\FileSystem` | `LongPathsEnabled` = 1 | rutas largas > 260 |
| `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System` | `EnableLUA` | UAC |
| `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer` | `Max Cached Icons` = `8192` | caché de iconos |
| `HKCU\Control Panel\Desktop` | `WallpaperStyle` | ajuste del fondo |
| `HKLM\SYSTEM\CurrentControlSet\Control\TimeZoneInformation` | `TimeZoneInformation` | zona horaria |
| `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList` | `S-1-5-...` | perfiles de usuario (C15) |
| `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion` | `CurrentBuild` | número de compilación |
| `HKLM\SYSTEM\CurrentControlSet\Control\Class\{4d36e965-...}` | `UpperFilters` | filtros de CD/DVD (B10.3) |

### B14.3 — Limpiar entradas de registro huérfanas (programas desinstalados)

**P:** Limpiar entradas de registro huérfanas (programas desinstalados)

**R:**

1. **No borres claves al azar.** Usa una herramienta de limpieza de confianza (CCleaner solo con la opción de registro y creando copia) o hazlo manualmente con criterio.
2. Ubicaciones de desinstalación:
   - `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall`
   - `HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall`
   - `HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall`
3. Busca por `DisplayName` → exporta y borra **solo** esa subclave si el programa ya no existe.
4. Entradas de inicio huérfanas en `...\Run` que apunten a `.exe` inexistentes → puedes eliminar el valor.
**Advertencia:** un registro "sucio" casi nunca causa lentitud real; el problema suele ser disco/autostart. No pierdas tiempo limpiando registro por rendimiento.

---

## B15. PowerShell y automatización para soporte

### B15.1 — Comandos de soporte esenciales

**P:** Comandos de soporte esenciales

**R:**
```powershell
# Información del equipo
Get-ComputerInfo | Select-Object OsName, OsVersion, CsManufacturer, CsModel, CsTotalPhysicalMemory
Get-CimInstance Win32_OperatingSystem | Select LastBootUpTime
Get-CimInstance Win32_Processor | Select Name, LoadPercentage

# Eventos recientes de error
Get-WinEvent -LogName System -MaxEvents 50 | Where-Object LevelDisplayName -eq 'Error' |
  Format-Table TimeCreated, Id, ProviderName, Message -AutoSize

# Red
Get-NetIPConfiguration
Get-NetAdapter | Select Name, Status, LinkSpeed
Get-NetFirewallProfile | Select Name, Enabled

# Procesos y servicios
Get-Process | Sort-Object WS -Descending | Select-Object -First 15 Name, @{n='MB';e={[int]($_.WS/1MB)}}
Get-Service | Where-Object Status -eq 'Stopped' | Where-Object StartType -eq 'Automatic'

# Controladores problemáticos
Get-PnpDevice | Where-Object Status -ne OK | Select Class, FriendlyName, Status, InstanceId

# Espacio
Get-PSDrive -PSProvider FileSystem | Select Name, @{n='UsadoGB';e={[math]::Round($_.Used/1GB,1)}}, @{n='LibreGB';e={[math]::Round($_.Free/1GB,1)}}
```

### B15.2 — Ejecución remota y ejecución elevada

**P:** Ejecución remota y ejecución elevada

**Elevación automática desde un script:**
```powershell
if (-not ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()
    ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
  Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
  exit
}
```
**Ejecución en otro equipo (requiere WinRM activo y permisos):**
```powershell
Enable-PSRemoting -Force
Set-Item WSMan:\localhost\Client\TrustedHosts -Value "servidor01" -Force
Invoke-Command -ComputerName servidor01 -ScriptBlock { Get-Service | Where-Object Status -eq Stopped }
```
**Política de ejecución:** `Get-ExecutionPolicy -List`; para un script puntual: `powershell -ExecutionPolicy Bypass -File .\script.ps1` (no cambies la política global a `Unrestricted` en producción).

### B15.3 — Reportes automatizados para soporte

**P:** Reportes automatizados para soporte

**R:**
```powershell
# Informe HTML de salud del equipo
$info = Get-ComputerInfo
$disks = Get-CimInstance Win32_LogicalDisk -Filter "DriveType=3" |
  Select DeviceID, @{n='LibreGB';e={[math]::Round($_.FreeSpace/1GB,1)}}, @{n='TamGB';e={[math]::Round($_.Size/1GB,1)}}
$errs = Get-WinEvent -LogName System -MaxEvents 30 | Where-Object LevelDisplayName -in 'Error','Critical'
$report = @"
<h1>Informe de salud - $env:COMPUTERNAME</h1>
<p>Fecha: $(Get-Date)</p>
<h2>Discos</h2>$($disks | ConvertTo-Html -Fragment)
<h2>Ultimos errores</h2>$($errs | Select TimeCreated, Id, Message | ConvertTo-Html -Fragment)
"@
$report | Out-File "C:\Informes\salud-$env:COMPUTERNAME-$(Get-Date -f yyyyMMdd).html"
```

### B15.4 — Script de diagnóstico rápido "soporte_base.ps1"

**P:** Script de diagnóstico rápido "soporte_base.ps1"

**R:**
```powershell
Write-Host "=== $env:COMPUTERNAME | $(Get-Date) ===" -ForegroundColor Cyan
Write-Host "[SO]     " (Get-CimInstance Win32_OperatingSystem).Caption (Get-CimInstance Win32_OperatingSystem).Version
Write-Host "[Uptime] " ((Get-Date) - (Get-CimInstance Win32_OperatingSystem).LastBootUpTime)
Write-Host "[CPU]    " (Get-CimInstance Win32_Processor).LoadPercentage "%"
Write-Host "[RAM]    " [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,2) "GB libres"
Get-PSDrive -PSProvider FileSystem | Where Free -gt 0 |
  ForEach-Object { Write-Host "[Disco]   $($_.Name): libre $([math]::Round($_.Free/1GB,1)) GB" }
Write-Host "[Red]    " ((Get-NetIPConfiguration | Where NetProfile.Name).NetProfile.Name) -ForegroundColor Yellow
Get-NetAdapter | Where Status -eq Up | Format-Table Name, LinkSpeed
Write-Host "[Errores System ultimos 10]" -ForegroundColor Red
Get-WinEvent -LogName System -MaxEvents 50 | Where-Object LevelDisplayName -eq 'Error' |
  Select-Object -First 10 TimeCreated, Id, Message | Format-Table -AutoSize
```

---

## B16. Restauración del sistema y recuperación

### B16.1 — Crear y usar puntos de restauración

**P:** Crear y usar puntos de restauración

**Crear:**
```powershell
Checkpoint-Computer -Description "Antes de instalar AppX" -RestorePointType MODIFY_SETTINGS
```
   Máximo 1 punto cada 24 h por predeterminado.
**Ver la lista:**
```powershell
Get-ComputerRestorePoint | Format-Table CreationTime, Description, SequenceNumber
```
**Restaurar:**
1. Gráfico: `sysdm.cpl` → **Protección del sistema → Restaurar sistema** → elegir punto → seguir asistente → la restauración hace **automáticamente un deshacer**.
2. PowerShell (versión del módulo):
```powershell
Restore-Computer -RestorePoint <SequenceNumber>
```
3. Desde WinRE si Windows no arranca: **Solucionar problemas → Opciones avanzadas → Restaurar sistema**.

### B16.2 — Errores frecuentes de restauración y solución

**P:** Errores frecuentes de restauración y solución

**R:**

| Error | Causa | Solución |
|---|---|---|
| `0x80070091` | directorio `System Volume Information` con problemas | desactivar restauración, borrar sombras, reactivar (B9.3) |
| `0x80040154` | componente no registrado | `regsvr32` del módulo o `sfc /scannow` |
| `0x80070005` | permisos/antivirus | modo seguro, desactivar AV temporal |
| `0x8007001c` | espacio insuficiente | ampliar espacio del almacén de sombras |
| `0x8007025d` | archivo de instantánea corrupto | `vssadmin list shadows`, eliminar sombras |
| "No hay puntos" | protección desactivada | `Enable-ComputerRestore` (B9.3) |
**Comandos de sombras (VSS):**
```powershell
vssadmin list shadows /for=C:
vssadmin list shadowstorage
vssadmin resize shadowstorage /for=C: /on=C: /maxsize=10%
```
**Advertencia:** `vssadmin delete shadows` borra instantáneas y con ellas puntos de restauración y versiones anteriores del Historial de archivos.

### B16.3 — Recuperación de archivos borrados definitivamente

**P:** Recuperación de archivos borrados definitivamente

**Jerarquía de recuperación:**
1. Papelera → Historial de archivos → Versiones anteriores → OneDrive.
2. **Puntos de restauración** no recuperan archivos borrados (solo sistema/registro).
3. Software de recuperación de terceros (Recuva, DiskGenius) sobre el disco: **deja de escribir en esa unidad inmediatamente**; si puedes, desconecta el disco y trabaja desde otro equipo.
4. Si el archivo estaba en un equipo con **VSS activa**, puedes montar una instantánea:
```powershell
mklink /d C:\Temp\Snapshot \\?\Volume{GUID}\    # o usa ShadowExplorer
```
5. Discos SSD con TRIM: la recuperación **casi nunca funciona** porque el SSD ya eliminó los bloques. Actuar rápido es crucial.
6. Si el disco hace ruidos o tiene SMART en fallo: **no intentes más**; acude a un laboratorio de recuperación (apagar puede ser lo mejor).

### B16.4 — Plan de recuperación ante desastres (checklist)

**P:** Plan de recuperación ante desastres (checklist)

**R:**

1. **Identificar** qué es irrecuperable (documentos, licencias, fotos, claves).
2. **Copias 3-2-1** verificadas y probadas al menos una vez al año.
3. **Claves de recuperación** de BitLocker y 2FA guardadas fuera del equipo.
4. **USB de instalación** de Windows siempre actualizado (A15.2).
5. **Inventario**: modelo, número de serie, licencias, versión de Windows, software crítico.
6. **Procedimiento escrito**: quién hace qué, en qué orden, con qué tiempos objetivo (RTO/RPO).
7. **Prueba de restauración real** trimestral.

---

# PARTE C — NIVEL EXPERTO

**Perfil:** administrador de sistemas, ingeniero de soporte nivel 3 o especialista. Se asume manejo de consola, registro, eventos, scripting, despliegue y herramientas de Microsoft (DISM, WinDbg, PerfMon, ETW, GPO, WSUS). Se marcan con **⚠ RIESGO** las acciones destructivas o de alto impacto.

---

## C1. Análisis de pantallazos azules y volcados (BSOD / minidump)

### C1.1 — Configurar el volcado de memoria y localizar los dumps

**P:** Configurar el volcado de memoria y localizar los dumps

**Configuración:** `sysdm.cpl` → **Opciones avanzadas → Configuración (Rendimiento) → Opciones avanzadas → Volcado de memoria** → **Volcado de memoria pequeño (256 KB)** (predeterminado) o **Volcado de memoria completo** (si necesitas datos de memoria completa; requiere pagefile >= RAM+1 MB en C:).
**Registro equivalente:** `HKLM\SYSTEM\CurrentControlSet\Control\CrashControl`
- `CrashDumpEnabled` = `1` (completo), `2` (kernel), `3` (mini), `7` (autodump)
- `DedicatedDumpFile` = ruta si C: no tiene espacio
- `AutoReboot` = `0` para que el equipo **no** se reinicie y puedas ver la pantalla azul
**Ubicación de los dumps:**
- `C:\Windows\MEMORY.DMP` (volcado grande)
- `C:\Windows\Minidump\*.dmp` (mini volcados, 256 KB)
- `C:\Windows\LiveKernelReports\` (informes de fallo en caliente)
**Si Minidump está vacío:** comprueba permisos (SYSTEM + Administradores con control total), que `CrashDumpEnabled` no sea `0`, y que C: tenga espacio.

### C1.2 — Análisis con WinDbg (símbolos)

**P:** Análisis con WinDbg (símbolos)

**Instalación:** Microsoft WinDbg (desde Microsoft Store o Windows SDK) → símbolos configurados a `srv*C:\Symbols*https://msdl.microsoft.com/download/symbols`.
**Proceso:**
1. Abre el `.dmp` con WinDbg (`File → Open → Crash dump`).
2. Ejecuta:
```text
.symfix C:\Symbols
.reload
!analyze -v
```
3. Interpreta:
   - **BUCKET_ID / PROCESS_NAME** → proceso o driver responsable.
   - **MODULE_NAME** / **IMAGE_NAME** → nombre del `.sys` caído (ej. `nvlddmkm.sys` → NVIDIA).
   - **FAILURE_BUCKET_ID** → tipo de fallo.
   - `!irql`, `!locks`, `!thread`, `!process 0 0` → contexto.
4. Si es **WHEA** (hardware): `!whea` o revisa el evento `Microsoft-Windows-WHEA-Logger` ID 17/18/19.
5. Para depurar memoria/kernel completo (análisis de PAGE fault): dumps **kernel/full** con `!analyze -v` + `!verifier`.

### C1.3 — Códigos de detención más comunes y su causa raíz

**P:** Códigos de detención más comunes y su causa raíz

**R:**

| Código | Significado | Causa típica | Acción |
|---|---|---|---|
| `CRITICAL_PROCESS_DIED` | proceso crítico murió | `csrss.exe`/`wininit` terminado, corrupción | `sfc`/`DISM`, desinstalar controladores recientes |
| `KERNEL_SECURITY_CHECK_FAILURE` | corrupción de kernel/pila | driver malo, memoria defectuosa | MemTest, driver audit |
| `IRQL_NOT_LESS_OR_EQUAL` | acceso a memoria inválido a IRQL alto | driver escribiendo memoria equivocada | `!analyze` → driver culpable |
| `PAGE_FAULT_IN_NONPAGED_AREA` | página requerida no está en memoria | RAM defectuosa o driver | MemTest86 + driver |
| `SYSTEM_SERVICE_EXCEPTION` | excepción en servicio/kernel | driver, `.sys` corrupto | identificar `.sys` |
| `WHEA_UNCORRECTABLE_ERROR` | error de hardware no corregible | CPU/RAM/PCIe/temperatura | hardware diagnostics |
| `DPC_WATCHDOG_VIOLATION` | DPC excedió el tiempo | driver, SSD firmware, `storahci` | actualizar firmware/controlador |
| `VIDEO_TDR_TIMEOUT` | GPU no respondió (timeout de recuperación) | GPU, overclock, calor | GPU driver, quitar OC |
| `MEMORY_MANAGEMENT` | error de gestión de memoria | RAM, `.sys`, NTFS | MemTest + `chkdsk` |
| `UNEXPECTED_STORE_EXCEPTION` | fallo interno del cache | SSD/firmware, `.sys` | firmware, driver de almacenamiento |
| `INACCESSIBLE_BOOT_DEVICE` | no puede leer el volumen de arranque | controlador de almacenamiento tras update (AHCI/RAID/VMD) | modo seguro, revertir update, inyectar controlador |
| `KMODE_EXCEPTION_NOT_HANDLED` | excepción en modo kernel | driver no maneja excepción | `!analyze` → módulo |

### C1.4 — Detener el reinicio automático para capturar la pantalla

**P:** Detener el reinicio automático para capturar la pantalla

**R:**
```text
bcdedit /set {current} bootstatuspolicy ignoreallfailures   # no reiniciar ni mostrar error (solo diagnóstico)
bcdedit /set {current} autoboot 0                          # no reiniciar tras BSOD (bcdedit /set {current} autoboot 1 para volver)
```
   O gráficamente: `sysdm.cpl` → Avanzado → Configuración de inicio y recuperación → desmarcar **Reiniciar automáticamente**.
**Siempre revertir** a la configuración normal después del diagnóstico.

### C1.5 — Verifier (Control de firmas de controladores) para cazar drivers culpables

**P:** Verifier (Control de firmas de controladores) para cazar drivers culpables

**R:**
```text
verifier /standard /all
```
   Reinicia → Windows acelerará la detección de un driver que viola reglas y generará BSOD apuntando al culpable.
**Para desactivar (IMPORTANTE, si no puedes arrancar):**
- WinRE → Símbolo del sistema → `verifier /reset` → reiniciar.
- O `verifier /querysettings` para ver la configuración.
**⚠ RIESGO:** el equipo puede volverse inestable o no arrancar. Úsalo solo en equipos de diagnóstico, nunca en producción sin tener WinRE funcional.

### C1.6 — Flujo de triage de BSOD en producción

**P:** Flujo de triage de BSOD en producción

**R:**

1. Recoger: dumps, `msinfo32`, `Get-WinEvent -LogName System -MaxEvents 200`, lista de cambios (actualizaciones/hardware 72 h antes).
2. Anotar la fecha/hora del BSOD y correlacionar con eventos `Event ID 41 (Kernel-Power)`, `1001 (BugCheck)`, `6008`.
3. `!analyze -v` → determinar si es **software (driver/app)** o **hardware (WHEA/Memory)`**.
4. Software → rollback del componente culpable; verificar con `verifier` y pruebas de estrés.
5. Hardware → pruebas de memoria/temperatura/disco; si es servidor, revisar logs de IPMI/iDRAC/iLO.
6. Documentar: código, bucket, módulo culpable, cambio asociado, solución aplicada, verificación.
7. Si el BSOD se repite > 2 veces al día en la misma máquina → tratar como incidente prioritario.

---

## C2. Permisos NTFS, herencia y TrustedInstaller

### C2.1 — Modelo de permisos NTFS y orden de evaluación

**P:** Modelo de permisos NTFS y orden de evaluación

**Orden de evaluación de un acceso (deny gana siempre):**
1. **Permisos Compartidos (SMB)** → si falla, se corta ahí.
2. **Permisos NTFS efectivos**: se evalúan en orden → **Denegar** explícito > **Permitir** explícito > heredado > sin permiso.
3. El **dueño** (owner) siempre puede modificar la DACL (y por tanto añadirse permisos).
**Permisos básicos:** Leer (R), Escribir (W), Ejecutar (X), Leer y ejecutar (RX), Modificar (M), Control total (F).
**Flags de herencia:** `(OI)` Object Inherit, `(CI)` Container Inherit, `(IO)` Inherit Only, `(NP)` No Propagate, `(F)` Full, `(M)` Modify, `(RX)`.
```text
icacls "C:\Datos" /grant "Empresa\GrupoDatos:(OI)(CI)M" /T
icacls "C:\Datos" /inheritance:r                       # quitar herencia
icacls "C:\Datos" /remove "UsuariosAutenticados"       # quitar una ACE
icacls "C:\Datos" /save acl.txt /T                     # respaldo de ACL
icacls "C:\Datos" /restore acl.txt                     # restaurar ACL
```
**⚠ RIESGO:** `/inheritance:r` + `/remove` pueden dejar una carpeta inaccesible. **Guarda siempre `acl.txt`** antes.

### C2.2 — Tomar propiedad de carpetas de sistema / TrustedInstaller

**P:** Tomar propiedad de carpetas de sistema / TrustedInstaller

**Cuándo:** modificar un archivo protegido de Windows (`.sys`, `.exe` de sistema, DLL).
**⚠ RIESGO:** corrompe Windows si alteras archivos del sistema.
```text
takeown /f C:\Windows\SomeFile.exe /a
icacls C:\Windows\SomeFile.exe /grant Administradores:F
```
**Revertir el propietario a TrustedInstaller:**
```text
icacls C:\Windows\SomeFile.exe /setowner "NT SERVICE\TrustedInstaller"
```
**Regla:** salvo para análisis forense o parcheo de emergencia documentado, **no modifiques archivos de Windows**. Prefiere `DISM`, `sfc` o la aplicación del parche oficial.

### C2.3 — Permisos efectivos y diagnóstico de "trabajó ayer"

**P:** Permisos efectivos y diagnóstico de "trabajó ayer"

**Metodología:**
1. `icacls "Ruta" /findsid "DOMINIO\usuario"` → busca ACEs del usuario.
2. `icacls "Ruta"` → exporta y revisa herencia y ACEs Denegar.
3. Verifica con la herramienta gráfica: **Avanzadas → Verificar efectivos** → selecciona usuario → evalúa (Windows simula el acceso).
4. Comprueba si el problema es de **SMB compartido** vs NTFS: `net share`, `Get-SmbShare`, `Get-SmbShareAccess`.
5. Comprueba el **perfil de seguridad efectivo** tras `gpupdate /force`: `whoami /groups` (debe contener el grupo nuevo tras re-login o `klist purge` / reboot).
6. Si el usuario es de dominio y usa **token de admin (UAC filtering)**, los grupos de administrador aparecen con **deny-only** → `whoami /groups | findstr /i "Deny"`.

### C2.4 — Auditoría de quién borró/modificó un archivo

**P:** Auditoría de quién borró/modificó un archivo

**R:**

1. Habilitar auditoría (GPO): **Configuración del equipo → Plantillas administrativas → Sistema → Sistema de auditoría de Windows → Configurar auditoría de acceso a objetos de archivos** → Habilitado + éxitos/fallos.
2. O con `auditpol`:
```text
auditpol /set /subcategory:"File System" /success:enable /failure:enable
```
3. Consultar: `eventvwr.msc` → **Registro de Windows → Seguridad** → IDs:
   - `4663` acceso a objeto (quién, qué acceso, qué archivo)
   - `4660` objeto eliminado
   - `4656` solicitud de manejo
   - `4670` permisos cambiados
   - `4657` valor de registro modificado
4. Filtro rápido: `Get-WinEvent -LogName Security -FilterXPath "*[System[EventID=4663]]" -MaxEvents 100`.
**⚠ RIESGO:** el log de seguridad crece rápido; ajusta el tamaño (`wevtutil sl Security /ms:104857600`) y envía a colector si lo necesitas.

---

## C3. Registro y políticas avanzadas

### C3.1 — Políticas de grupo: aplicar, forzar y depurar

**P:** Políticas de grupo: aplicar, forzar y depurar

**R:**
```text
gpupdate /force                  # aplica inmediatamente
gpresult /r                      # resumen efectivo (usuario + equipo)
gpresult /h C:\gpreport.html     # informe completo HTML
rsop.msc                         # Resultant Set of Policy (GUI)
```
**Diagnóstico de "la política no se aplica":**
1. ¿La GPO está en la **OU correcta** y vinculada con prioridad correcta? (`gpmc.msc`)
2. ¿Está **bloqueada** la herencia o hay **enforced**?
3. ¿El **filtro de seguridad/aplicación** la excluye?
4. ¿El equipo es **802.1x/Offline** y usa caché GPO? `gpresult` dice "no se aplicó".
5. ¿`SYSVOL` y replicación de AD (DFSR) funcionan? → `repadmin /replsummary`, `dcdiag /test:sysvolcheck`.
6. Tiempo desincronizado > 5 min → falla Kerberos → GPO no aplica.
7. Forzar desde consola de administrador: `gpupdate /force /boot /logoff` para políticas que requieren reinicio/re-login.

### C3.2 — Registro de políticas administrativas comunes (páginas de ADMX)

**P:** Registro de políticas administrativas comunes (páginas de ADMX)

**R:**

| Configuración | Ruta | Valor esperado |
|---|---|---|
| Desactivar Windows Update | `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU` | `NoAutoUpdate=1` |
| Bloquear ejecución de USB (autorun) | `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer` | `NoDriveTypeAutoRun=255` |
| Desactivar telemetría | `HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection` | `AllowTelemetry=0/1/2/3` |
| Uso de Office/Teams | `HKLM\SOFTWARE\Policies\...` | según plantilla ADMX |
| Deshabilitar cambio de proxy | `HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings` | bloqueada por GPO |
| Wallpapers bloqueados | `HKCU\Software\Microsoft\Windows\CurrentVersion\Policies\System` | `Wallpaper` |
| Bloquear CMD/PowerShell | `HKCU\Software\Policies\Microsoft\Windows\System` | `DisableCMD=1`, `DisablePS=1` |
**Regla:** si existe GPO/ADMX, **usa GPO**; el registro directo solo cuando no hay plantilla o para scripting masivo.

### C3.3 — Auditoría y edición segura del registro a escala

**P:** Auditoría y edición segura del registro a escala

**R:**
```powershell
# Exportar masivamente una rama antes de tocar nada
reg export HKLM\SOFTWARE\Policies C:\Backup\policies_$(Get-Date -f yyyyMMdd).reg /y
# Leer valores con PowerShell
Get-ItemProperty "HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU"
# Escribir con verificación
New-Item -Path "HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU" -Force
Set-ItemProperty -Path "HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU" -Name "NoAutoUpdate" -Value 1 -Type DWord
```
**Deploy con SCCM/Intune/GPO:** prefiere **`.reg` + `reg import`** en startup script o plantilla ADMX propia para políticas no cubiertas.
**⚠ RIESGO:** exporta siempre; evita editar `HKLM\SYSTEM\CurrentControlSet\Control\Class` y `Services` salvo conocimiento profundo.

---

## C4. DISM, imágenes y despliegue

### C4.1 — DISM: operaciones clave del almacén de componentes

**P:** DISM: operaciones clave del almacén de componentes

**R:**
```text
DISM /Online /Cleanup-Image /CheckHealth          # comprobación rápida (flag de corrupción)
DISM /Online /Cleanup-Image /ScanHealth           # escaneo profundo (10-15 min)
DISM /Online /Cleanup-Image /RestoreHealth        # repara usando Windows Update o fuente
DISM /Online /Cleanup-Image /StartComponentCleanup /ResetBase   # limpia versiones anteriores
DISM /Online /Cleanup-Image /AnalyzeComponentStore  # informe de espacio recuperable
DISM /Online /Get-Features /Format:Table          # características instaladas
DISM /Online /Enable-Feature /FeatureName:Microsoft-Windows-Subsystem-Linux /All
DISM /Online /Disable-Feature /FeatureName:WindowsMediaPlayer /Remove
DISM /Online /Get-Drivers /Format:Table           # controladores (exporta fichas)
DISM /Online /Export-Driver /Destination:C:\DriversBackup
DISM /Online /Cleanup-Image /RestoreHealth /Source:WIM:X:\sources\install.wim:1 /LimitAccess
```
**⚠ RIESGO:** `/ResetBase` impide desinstalar parches ya instalados. Ejecuta en imágenes limpias, no en equipos productivos con rollback pendiente.

### C4.2 — Montar y editar una imagen WIM/ESD

**P:** Montar y editar una imagen WIM/ESD

**R:**
```powershell
# Montar imagen
dism /Mount-Image /ImageFile:C:\Images\install.wim /Index:1 /MountDir:C:\Mount
# Editar (copiar drivers, hotfixes, archivos)
dism /Image:C:\Mount /Add-Driver /Driver:C:\Drivers /Recurse
dism /Image:C:\Mount /Add-Package /PackagePath:C:\Updates
dism /Image:C:\Mount /Set-String /Index:1 /Value:"Nombre Personalizado"
# Desmontar y guardar cambios
dism /Unmount-Image /MountDir:C:\Mount /Commit
dism /Get-ImageInfo /ImageFile:C:\Images\install.wim
dism /Export-Image /SourceImageFile:C:\Images\install.wim /SourceIndex:1 /DestinationImageFile:C:\Images\install_lite.wim /Compress:maximum
```
**ESD → WIM:**
```text
dism /Export-Image /SourceImageFile:install.esd /SourceIndex:1 /DestinationImageFile:install.wim /Compress:none
```
**Nota:** `MountDir` debe estar en una partición NTFS vacía y con espacio suficiente (varios GB).

### C4.3 — Aplicar una imagen con DISM (deploy manual)

**P:** Aplicar una imagen con DISM (deploy manual)

**R:**
```text
diskpart
list disk
select disk 0
clean
convert gpt
create partition efi size=100      (o 260 en Win11)
format quick fs=fat32 label=System
assign letter=S
create partition msr size=16
create partition primary
format quick fs=ntfs label=Windows
assign letter=W
exit
dism /Apply-Image /ImageFile:D:\sources\install.wim /Index:1 /ApplyDir:W:\
bcdboot W:\Windows /s S: /f UEFI
```
**Verificar:** reinicia con la BIOS en UEFI + Secure Boot y sin el USB.

### C4.4 — Servicing stack y actualizaciones acumulativas encadenadas

**P:** Servicing stack y actualizaciones acumulativas encadenadas

**R:**

- **SSU (Servicing Stack Update)**: debe instalarse **antes** del LCU (cumulative). Si el LCU falla, aplica primero el SSU correspondiente.
- **LCU**: acumulativo mensual.
- **.NET CU**, **Adobe Flash** (obsoleto y retirado), **SHA-2 updates**.
**Diagnóstico:**
```powershell
Get-HotFix | Sort-Object InstalledOn -Descending | Select -First 15
Get-WindowsPackage -Online | Where PackageName -match "Package_for_KB" | Select PackageName, State
```
**Si el LCU falla con `0x800f081f`:** falta SSU o fuente → instala SSU + `/Source`.
**Si falla con `0x80070002`:** purga caché + reinstala SSU.

### C4.5 — Servicio de preparación de Windows (Sysprep)

**P:** Servicio de preparación de Windows (Sysprep)

**R:**
```text
sysprep /oobe /generalize /reboot
sysprep /oobe /generalize /shutdown /unattend:C:\unattend.xml
```
**Errores:**
- `Sysprep no puede continuar: error 0x000f080d` (appx no se puede re-registrar) → re-registra apps o elimina paquetes problemáticos.
- `0x00070002` / `0x0007000d` → perfil o `unattend` con error.
- `0x000f081f` → falta `cleanup.xml`/paquete.
**⚠ RIESGO:** `generalize` elimina identificadores únicos (SID, claves de activación rearmable, GUID de equipo) y desinstala el equipo del dominio. Usa en imágenes de despliegue, nunca en un equipo productivo.

### C4.6 — Administración de características de Windows (Features on Demand)

**P:** Administración de características de Windows (Features on Demand)

**R:**
```powershell
Get-WindowsOptionalFeature -Online | Where State -eq Disabled |
  Select FeatureName, @{n='Payload';e={$_.Properties.Payload}}
Enable-WindowsOptionalFeature -Online -FeatureName "Microsoft-Hyper-V" -All -NoRestart
Disable-WindowsOptionalFeature -Online -FeatureName "WindowsMediaPlayer" -Remove
```
**Error `0x800f0954` / `0x8024402c`:** el equipo busca en WSUS y no encuentra la característica → registra para usar Windows Update:
```text
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate" /v "UseWUServer" /t REG_DWORD /d 0 /f
net stop wuauserv && net start wuauserv
```
**Advertencia:** reactiva `UseWUServer=1` después en entornos WSUS.

---

## C5. Rendimiento y diagnóstico avanzado (ETW, PerfMon, WPR)

### C5.1 — Contadores de rendimiento críticos

**P:** Contadores de rendimiento críticos

**R:**

| Contador | Sano | Alerta | Acción |
|---|---|---|---|
| `\Processor(_Total)\% Processor Time` | < 75 % | > 90 % sostenido | identificar proceso, escalar CPU |
| `\Memory\Available MBytes` | > 10 % RAM | < 500 MB | pagefile, RAM, fuga |
| `\Memory\Pages/sec` | < 100 | > 500 sostenido | falta memoria |
| `\PhysicalDisk(_Total)\% Disk Time` | < 80 % | 100 % constante | SSD, mover carga |
| `\PhysicalDisk(_Total)\Avg. Disk Queue Length` | < 2 | > 2 | disco saturado |
| `\PhysicalDisk(_Total)\Avg. Disk sec/Transfer` | < 0.02 | > 0.05 (50 ms) | disco lento/fallo |
| `\Network Interface(*)\Bytes Total/sec` | < capacidad | saturación | red |
| `\Process(*)\% Processor Time` | — | > 85 % en un PID | proceso culpable |
| `\Web Service(*)\Current Connections` | — | crecimiento | app web |
**Uso:**
```text
perfmon → Monitor de rendimiento → Ctrl+N → añadir contadores
typeperf "\Processor(_Total)\% Processor Time" -si 5 -sc 12    # consola
```

### C5.2 — Captura con Windows Performance Recorder (WPR) y análisis con WPA

**P:** Captura con Windows Performance Recorder (WPR) y análisis con WPA

**Escenarios predeterminados:** CPU, Memoria, Disco, Escritorio (interfaz), Energía, I/O de red.
```powershell
# Capturar (requiere Windows Performance Toolkit / ADK)
wpr -start CPU -start Disk -start FileIO    # o usar -profile generalprofile
wpr -stop C:\Traces\mi-traza.etl
```
**Análisis con Windows Performance Analyzer (WPA):**
1. Abrir el `.etl`.
2. Paneles clave: **Generic Events**, `CPU → CPU Usage (Sampled)` (muestra de 1 ms, `Stack Walk`), `Disk I/O → Disk Usage`, `Memory → Virtual Allocations`.
3. Buscar **stacks** con símbolos → identificar función del driver/app que causa picos.
4. Configurar símbolos: `File → Symbols` → `srv*C:\Symbols*https://msdl.microsoft.com/download/symbols`.
**Útil para:** arranques lentos (`boot` profile), apps que traban la interfaz (UI responsiveness), fugas de memoria.

### C5.3 — Diagnóstico de arranque lento con `bootvis`/WPR Boot

**P:** Diagnóstico de arranque lento con `bootvis`/WPR Boot

**R:**
```powershell
wpr -start Boot -start CPU -start Disk
Restart-Computer     # captura el arranque completo
# Tras arrancar, el archivo queda en C:\Windows\System32\Logs\WPR\ o elijo -stop
wpr -stop C:\Traces\boot.etl
```
**Analizar en WPA:** panel **Boot Phases** → `PreSMSS`, `SMSSInit`, `WinlogonInit`, `PostBoot` → identificar qué servicio/driver toma más tiempo (Generalá grafica de `Service Init` y `Driver Init`).
**Ajustes:** desactivar servicios innecesarios, desactivar arranque rápido (`powercfg /h off`) si impide diagnóstico, mover a SSD, reducir elementos de inicio.

### C5.4 — Detección de fugas de memoria y handle leaks

**P:** Detección de fugas de memoria y handle leaks

**R:**
```powershell
# Seguir el crecimiento de un proceso
1..10 | ForEach-Object {
  Get-Process -Name "proceso" | Select Name,
    @{n='WS_MB';e={[int]($_.WS/1MB)}},
    @{n='Handles';e={$_.HandleCount}},
    @{n='Threads';e={$_.Threads.Count}}
  Start-Sleep 60
}
```
**Criterio:** si `WS_MB` y `Handles` crecen linealmente sin estabilizarse → fuga.
**Herramientas:** `ProcDump -s 60 -n 3 -ma <pid>` para capturar dumps; analizar con WinDbg (`!heap -s`, `!address -summary`, `!handle`).
**Handle leak en Explorer/uwplauncher:** reinicio del proceso; identificar con `handle.exe` (Sysinternals) y el `.dll` dueño.

### C5.5 — Diagnóstico de latencia y priorización de procesos

**P:** Diagnóstico de latencia y priorización de procesos

**R:**
```powershell
# Ver prioridad y CPU time
Get-Process | Sort CPU -Descending | Select -First 20 Name, Id,
  @{n='CPU_s';e={[math]::Round($_.CPU,1)}}, PriorityClass, StartTime
# Cambiar prioridad (temporal)
(Get-Process -Name "miapp").PriorityClass = 'High'
```
**⚠ RIESGO:** prioridad `Realtime` puede colgar el sistema. Usar solo `High` en pruebas.
**DPC latency:** `latencymon` → identificar `dxgkrnl`, `nvlddmkm`, `tcpip.sys`, etc.

### C5.6 — Energía y throttling térmico

**P:** Energía y throttling térmico

**R:**
```powershell
powercfg /schemescheme_active          # esquema activo
powercfg /a                            # estados de sueño disponibles
powercfg /energy /duration 60          # informe de energía (HTML)
powercfg /batteryreport /output C:\batt.html
powercfg -attributes SUB_PROCESSOR 5d76a2ca-e8c0-402f-a133-2158492d58ad -ATTRIB_HIDE  # expone opciones
```
**Detección de throttling:** `Get-CimInstance -Namespace root\wmi -Class MSAcpi_ThermalZoneTemperature` (si el fabricante lo expone), HWInfo, o revisar `Event ID 37/41/125` de Kernel-Power.
**Acción:** limpieza térmica, pastas, sustituir ventilador, actualizar BIOS con curvas de ventilador mejoradas, evitar carga sostenida en portátiles con refrigeración pasiva.

---

## C6. Red avanzado

### C6.1 — Diagnóstico DNS avanzado y limpieza de caché

**P:** Diagnóstico DNS avanzado y limpieza de caché

**R:**
```powershell
Clear-DnsClientCache
Resolve-DnsName example.com -Type A -Server 1.1.1.1 -DnsOnly
Resolve-DnsName _ldap._tcp.dc._msdcs.empresa.local -Type SRV -Server 10.0.0.10
nslookup -type=any example.com 8.8.8.8
Get-DnsClientServerAddress
Get-DnsClientNrptPolicy    # políticas NRPT (DNS sobre HTTPS/split DNS)
```
**Split-brain DNS corporativo:** los nombres internos (`intranet.local`) solo resuelven con el DNS de AD; comprueba sufijo (`Get-DnsClientGlobalSetting`), NRPT y que el adaptador use el DNS correcto.
**DNS over HTTPS/TLS:** `Set-DnsClientDohServerAddress -ServerAddress 1.1.1.1 -AllowFallbackToUdp $true -AutoUpgrade $true`.

### C6.2 — Reset de la pila TCP/IP avanzado y registro

**P:** Reset de la pila TCP/IP avanzado y registro

**R:**
```text
netsh int ip reset reset.log
netsh int tcp reset
netsh int ipv4 set global tcpinitwnd=10
netsh int tcp set global autotuninglevel=normal
netsh int tcp set global rss=enabled
netsh int tcp set global chimney=disabled       (en versiones que lo soporten)
netsh winsock reset catalog
netsh int ip set dynamicport tcp start=1024 num=65535
```
**Diagnóstico de agotamiento de puertos:**
```powershell
netstat -ano | Group-Object -Property State | Sort Count -Descending
Get-NetTCPConnection | Group-Object State | Sort Count -Descending
netstat -ano | findstr TIME_WAIT
```
`TIME_WAIT` masivo → aumentar `tcp_timed_wait_delay` o revisar la app que abre conexiones sin reutilizar.

### C6.3 — Captura de tráfico con pktmon y netsh trace

**P:** Captura de tráfico con pktmon y netsh trace

**R:**
```text
# pktmon (nativo, sin Wireshark)
pktmon filter add HTTP -p 80,443
pktmon start --etw -m real-time
pktmon start -c mi.etl
pktmon stop
pktmon etl2txt mi.etl
pktmon etl2pcap mi.etl        # genera .pcapng para Wireshark

# netsh trace (ETW de red)
netsh trace start capture=yes report=yes tracefile=C:\net.etl
netsh trace stop
```
**Uso:** correlacionar con el momento exacto del fallo (`Get-WinEvent` + hora). Filtros: `pktmon filter add DNS -p 53`.

### C6.4 — TCP/IP y adaptadores avanzados (offload, RSS, jumbo)

**P:** TCP/IP y adaptadores avanzados (offload, RSS, jumbo)

**R:**
```powershell
Get-NetAdapterAdvancedProperty -Name "Ethernet*" |
  Select DisplayName, DisplayValue, RegistryKeyword
Set-NetAdapterAdvancedProperty -Name "Ethernet" -DisplayName "TCP/IPv4 Checksum Offload" -DisplayValue "Disabled"
Get-NetAdapterLso -Name "Ethernet"         # Large Send Offload
Get-NetAdapterRss -Name "Ethernet"
Set-NetAdapterAdvancedProperty -Name "Ethernet" -DisplayName "Jumbo Packet" -DisplayValue "1514 Bytes"
```
**Cuándo desactivar offloads:** si hay corrupción de checksum, errores `TCP checksum failed`, o problemas con VPN/IPS/antivirus que inspeccionan tráfico.

### C6.5 — Failover de red, SMB multichannel y diagnóstico de shares

**P:** Failover de red, SMB multichannel y diagnóstico de shares

**R:**
```powershell
Get-SmbClientConfiguration
Get-SmbConnection
Get-SmbShare | Select Name, Path, ScopeName
Get-SmbShareAccess -Name "Datos"
Test-NetConnection servidor -Port 445
Get-SmbMultichannelConnection -ServerName servidor
Set-SmbClientConfiguration -EnableMultiChannel $true -Force
```
**Errores SMB:** `NT_STATUS_SESSION_CREDENTIAL_CONFLICT`, `NT_STATUS_ACCESS_DENIED` (credenciales guardadas), `NT_STATUS_UNEXPECTED_IO_ERROR` (firmware/disco), `STATUS_OBJECT_NAME_NOT_FOUND` (ruta), `STATUS_HOST_UNREACHABLE` (firewall 445 bloqueado por ISP).
**SMB1:** **nunca habilitarlo** (vulnerable a EternalBlue/WannaCy):
```powershell
Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -NoRestart
```

### C6.6 — Wi-Fi corporativo: 802.1X, EAP y autenticación

**P:** Wi-Fi corporativo: 802.1X, EAP y autenticación

**Diagnóstico de fallo de EAP/802.1X:**
1. `netsh wlan show interfaces` → estado, razón de desautenticación.
2. Log: **Registro de Windows → Servicios → Microsoft → Windows → WLAN-AutoConfig → Operacional** → IDs `8001` (asociado), `8002`, `8003` (autenticación fallida), `8004`.
3. Comprueba: hora correcta, certificado de cliente en `certlm.msc` / `certmgr.msc` vigente, que el servidor RADIUS responde (`Test-NetConnection radius.empresa.local -Port 1812`).
4. EAP-TLS vs PEAP: si usa certificados, comprueba la cadena de confianza y CRL/OCSP accesibles.
5. Windows: **Panel de control → Centro de redes → adaptador Wi-Fi → Propiedades → Seguridad** → tipo EAP, y en **Configuración** → certificado.

---

## C7. Servicios, SCM y dependencias

### C7.1 — Análisis de dependencias y orden de arranque

**P:** Análisis de dependencias y orden de arranque

**R:**
```text
sc qc Spooler                    # tipo de inicio, cuenta, dependencias
sc qfailure Spooler              # política de recuperación
sc queryex Spooler               # PID y estado
sc enumdepend Spooler 0          # servicios que dependen de Spooler
sc queryesspool
```
**PowerShell:**
```powershell
Get-Service -Name "Spooler" | Select -ExpandProperty DependentServices
Get-CimInstance Win32_Service -Filter "Name='Spooler'" |
  Select Name, StartName, StartMode, State, PathName
```
**Orden de arranque:** `Boot` (kernel/controladores) → `System` (drivers en modo sistema) → `Auto (Delayed)` → `Auto` → `Manual` (al demanda) → `Disabled`.
**Retraso de inicio (`DelayedAutoStart`):** útil para servicios de terceros que dependen de red (SQL, agentes) → evita el clásico "Error 1067 al iniciar".

### C7.2 — Servicio que falla por cuenta de servicio

**P:** Servicio que falla por cuenta de servicio

**Errores típicos:** `1069` (no pudo iniciar), `1053` (timeout), `1068`.
**Causas:** cuenta sin "Iniciar sesión como servicio", contraseña caducada, cuenta deshabilitada, ruta del binario sin permisos.
```text
secpol.msc → Configuración local → Asignación de derechos → Iniciar sesión como servicio → agregar la cuenta
```
o GPO equivalente. Comprueba:
```powershell
Get-CimInstance Win32_Service -Filter "StartName like '%empresa%'" |
  Select Name, StartName, PathName
```
**⚠ RIESGO:** usar `LocalSystem` en servicios expuestos a red es de alto riesgo (SYSTEM = privilegio total). Usa cuentas dedicadas con privilegio mínimo (`gMSA` en entornos AD: `Get-ADServiceAccount`).

### C7.3 — Construir y depurar un servicio propio o un wrapper

**P:** Construir y depurar un servicio propio o un wrapper

**R:**

- Servicios Windows nativos se instalan con `sc create` o instaladores propios:
```text
sc create "MiServicio" binPath= "C:\app\miapp.exe" start= auto obj= "NT AUTHORITY\NetworkService"
sc description "MiServicio" "Descripción"
sc failure "MiServicio" reset= 86400 actions= restart/5000/restart/10000
```
- **Timeout de SCM:** si el servicio no responde `SERVICE_CONTROL_START` en 30 s → error `1053`. Solución: que el servicio devuelva `SERVICE_START_PENDING` durante la inicialización larga.
- Logs propios: escribe a `Event Log` con `EventLog.WriteEntry` o usa `EventSource`.
- Verifica dependencias con `sc enumdepend`.

### C7.4 — Servicios de diagnóstico y telemetría (qué desactivar con criterio)

**P:** Servicios de diagnóstico y telemetría (qué desactivar con criterio)

**R:**

| Servicio | Función | Recomendación |
|---|---|---|
| `DiagTrack` | telemetría usuario | dejar activo en empresas (requisito de cumplimiento) o desactivar en entornos aislados |
| `dmwappushservice` | MDM/WAP push | necesario si usas Intune/MDM |
| `WdiServiceHost` | diagnóstico de rendimiento | Manual |
| `WerSvc` / `wcrashreporter` | reporte de errores | Manual (activar si quieres enviar dumps) |
| `PcaSvc` | Program Compatibility Assistant | Manual |
| `RetailDemo` | modo tienda | Deshabilitado |
| `MapsBroker` | mapas offline | Deshabilitado si no se usa |
| `RemoteRegistry` | registro remoto | **Deshabilitado** siempre |
| `XblAuthManager` / `XblGameSave` | Xbox | Deshabilitado en servidores |
**⚠ RIESGO:** desactivar `DiagTrack` no siempre reduce el uso de CPU y puede romper funcionalidades de diagnóstico de Microsoft. Documenta el cambio.

---

## C8. Instalación limpia, formateo y despliegue

### C8.1 — Flujo de instalación limpia profesional

**P:** Flujo de instalación limpia profesional

**R:**

1. **Preparación:**
   - Copia verificada de datos (A11).
   - Claves de productos: `wmic path SoftwareLicensingService get OA3xOriginalProductKey` o del proveedor.
   - Inventario de software crítico + versiones.
   - `Get-AppxPackage > C:\backup\appx.txt` (lista de apps UWP).
   - Controladores del fabricante (chipset, storage, network, GPU) en USB.
   - USB de instalación con la versión correcta (A15.2).
   - BitLocker: `manage-bde -protectors -get C:` → **exporta la clave de recuperación** antes.
   - Salir del dominio: `Test-ComputerSecureChannel` → `Remove-Computer -UnjoinDomainCredential (Get-Credential)`.
2. **Instalación:**
   - BIOS: UEFI + Secure Boot; modo AHCI; desactivar Legacy/CSM si todo es UEFI.
   - Arrancar desde USB → **Instalar ahora** → Personalizada → **eliminar todas las particiones** (⚠ RIESGO: borra todo) → seleccionar espacio no asignado → Siguiente.
   - Configurar OOBE con cuenta local si aplica (`Shift+F10` en OOBE → `OOBE\bypassnro` para omitir red en Win11 y crear cuenta local).
3. **Post-instalación:**
   - Windows Update completo + actualizaciones opcionales de controladores.
   - Chipset → Storage → Network → GPU → resto.
   - Antivirus corporativo/Defender + políticas.
   - Unión a dominio/Entra ID.
   - Restauración de datos y aplicaciones.

### C8.2 — Configuración de BIOS/UEFI relevante para soporte

**P:** Configuración de BIOS/UEFI relevante para soporte

**R:**

| Ajuste | Valor recomendado | Notas |
|---|---|---|
| Boot mode | **UEEFI** | obligatorio Win11 |
| Secure Boot | **Enabled** | requiere desactivar para boots no firmados |
| CSM/Legacy | **Disabled** | con UEFI puro |
| SATA mode | **AHCI** | RAID solo con matrix/Intel RST |
| Fast Boot | Enabled/Disabled según diagnóstico | desactivar si falla el arranque de periféricos |
| VT-x / AMD-V | Enabled | requerido para Hyper-V/WSL2 |
| TPM | Enabled (Intel PTT / AMD fTPM) | requisito BitLocker/Win11 |
| Thunderbolt security | User authorization | seguridad en portátiles |
| Virtualization-based Security (VBS/HVCI) | Enabled | seguridad; puede costar rendimiento en GPU antigua |
**Acceso:** Supr / F2 / F10 / Esc / F12 (menú de arranque). HP: F10; Dell: F2/F12; Lenovo: F1/F2 + Fn.

### C8.3 — Clonado y migración de HDD a SSD

**P:** Clonado y migración de HDD a SSD

**R:**

1. Herramienta del fabricante del SSD (Samsung Data Migration, Crucial Acronis, Macrium Reflect, Clonezilla).
2. Conectar SSD por USB-SATA y clonar **sector a sector** o **solo datos + EFI/MSR**.
3. Tras clonar: en BIOS elegir el SSD; comprobar que arranca.
4. Verificar TRIM y alineación: `fsutil behavior query DisableDeleteNotify` → `0`.
5. Si el SSD es más pequeño que el origen → usar clonación con redimensionado de particiones o migración de datos + reinstalación limpia.
6. Tras migrar: `dfrgui` → en SSD, Windows ejecuta TRIM, **no** desfragmentar.

### C8.4 — Desactivar el "Arranque rápido" y sus efectos

**P:** Desactivar el "Arranque rápido" y sus efectos

**R:**
```text
powercfg /h off       # desactiva hibernación y arranque rápido
```
   O `Panel de control → Opciones de energía → Elegir qué hace el botón de apagado → Cambiar configuraciones no disponibles → desmarcar "Activar arranque rápido"`.
**Cuándo desactivarlo:** cuando no se puede entrar a BIOS/WinRE con el arranque rápido, cuando BitLocker se dispara tras apagar, o cuando hay dobles arranques.
**Efecto:** los apagados pasan a ser reinicios completos (un poco más lentos, pero más limpios).

---

## C9. Active Directory, GPO y cuentas de dominio

### C9.1 — Diagnóstico de replicación de AD

**P:** Diagnóstico de replicación de AD

**R:**
```text
repadmin /replsummary
repadmin /showrepl
repadmin /syncall /AdeP
dcdiag /test:dns /v
dcdiag /test:sysvolcheck /test:advertising
nltest /dsgetdc:empresa.local
```
**Errores comunes:**
- `1256` (no disponible remotamente) → firewall/RPC.
- `8524` (error de DNS) → revisar registros `_ldap._tcp.dc._msdcs`.
- `8606` / `8614` → replicación incompleta tras tumbastone (`tombstoneLifetime`).
- Diferencia de reloj > 5 min → `w32tm /stripchart /computer:dc01 /samples:5`.
**DNS correcto del cliente:** debe apuntar al DNS de AD, **no** a 8.8.8.8 (con excepción de forwarders en el propio DC).

### C9.2 — GPO: aplicar por OU, bloquear herencia y prioridad

**P:** GPO: aplicar por OU, bloquear herencia y prioridad

**R:**
```text
gpmc.msc → Group Policy Management
```
- **Enlace + orden de prioridad:** la GPO con número menor gana en el mismo nivel.
- **Enforced (Impuesta):** una GPO superior gana incluso si hay bloqueo.
- **Block Inheritance (Bloquear herencia):** la OU ignora GPO de niveles superiores (salvo Enforced).
- **WMI Filter:** filtrar por modelo/SO/serial.
- **Security Filter:** solo usuarios/grupos con "Leer" + "Aplicar grupo directiva".
- **Loopback processing:** (Merge/Replace) aplica GPO de **equipo** al perfil de usuario → esencial en kioscos/RDS.
**Diagnóstico:**
```text
gpresult /h C:\gp.html /f
rsop.msc
```

### C9.3 — Cuentas bloqueadas, Kerberos y tickets

**P:** Cuentas bloqueadas, Kerberos y tickets

**R:**
```powershell
Get-ADUser -Filter * -Properties LockedOut | Where LockedOut -eq $true |
  Select Name, LockedOut, LastLogonDate
Unlock-ADAccount -Identity "usuario1"
Get-ADDefaultDomainPasswordPolicy | Select MaxPasswordAge, LockoutThreshold, MinPasswordLength
Reset-ADAccountPassword -Identity "usuario1" -NewPassword (ConvertTo-SecureString "NuevaPass1!" -AsPlainText -Force)
```
**Kerberos:**
```text
klist                     # tickets TGT/TGS
klist purge               # borra tickets (tras cambio de contraseña)
setspn -L empresa\servidor01     # SPNs duplicados → error Kerberos
setspn -X                # busca SPNs duplicados en el dominio
```
**Errores:** `KRB_AP_ERR_MODIFIED` (SPN duplicado o clave de host cambiada), `KDC_ERR_S_PRINCIPAL_UNKNOWN` (SPN inexistente), `STATUS_PASSWORD_MUST_CHANGE` (contraseña caducada), `STATUS_ACCOUNT_LOCKED_OUT`.

### C9.4 — Perfiles móviles y redirección de carpetas

**P:** Perfiles móviles y redirección de carpetas

**Redirección de carpetas (GPO):** **Configuración del usuario → Plantillas administrativas → Sistema → Carpetas de usuario → Redirigir...** → Escritorio, Documentos, Inicio.
- **"Mover el contenido de X al nuevo destino"** = copia de datos al primer inicio.
- Modo **"Reaplicar"** vs **"Dejar en la carpeta anterior"** (más seguro).
**Perfiles móviles (`\\servidor\perfiles\%username%`):** lentos si contienen `AppData\Local`; usar **FSLogix** (C15) en RDS/W365.
**Errores:**
- **"No se pudo crear el perfil"** → SID duplicado en `ProfileList` → eliminar clave `.bak` + borrar `NTUSER.DAT` bloqueado.
- **"Perfil no sincronizado"** → espacio, permisos (usuario debe tener Modify en su carpeta de perfil).

---

## C10. Seguridad avanzada (Defender, firewall, AppLocker, WDAC, LAPS)

### C10.1 — Microsoft Defender: exclusiones, políticas y diagnóstico

**P:** Microsoft Defender: exclusiones, políticas y diagnóstico

**Exclusiones (solo cuando un proceso legítimo lo requiere y está aprobado):**
```powershell
Add-MpPreference -ExclusionPath "C:\App\logs"
Add-MpPreference -ExclusionProcess "miapp.exe"
Add-MpPreference -ExclusionExtension ".log"
Get-MpPreference | Select ExclusionPath, ExclusionProcess, DisableRealtimeMonitoring
```
**⚠ RIESGO:** cada exclusión es una ventana para malware. Documenta, limita a ruta/proceso concretos y revísala periódicamente. **Nunca** excluir `%TEMP%`, `AppData` o toda la unidad.
**Estado y diagnóstico:**
```powershell
Get-MpComputerStatus | Select AMServiceEnabled, RealTimeProtectionEnabled, AntivirusEnabled, FullScanAge, QuickScanAge
Get-MpThreatDetection | Sort InitialDetectionTime -Descending | Select -First 10
Get-MpThreat | Select ThreatName, SeverityID, IsActive
Set-MpPreference -DisableRealtimeMonitoring $false   # volver a activar
```
**Ataque/errores:** `0x800700aa` (servicio no iniciado), `0x80508023` (definiciones desactualizadas), Defender desactivado por política de tercero → revisa el administrador central.

### C10.2 — Firewall de Windows con reglas avanzadas y PowerShell

**P:** Firewall de Windows con reglas avanzadas y PowerShell

**R:**
```powershell
Get-NetFirewallProfile | Select Name, Enabled, DefaultInboundAction, DefaultOutboundAction
New-NetFirewallRule -DisplayName "Permitir SQL 1433" -Direction Inbound -Protocol TCP -LocalPort 1433 `
  -Action Allow -Profile Domain,Private -RemoteAddress 10.0.0.0/24
Enable-NetFirewallRule -DisplayGroup "File and Printer Sharing"
Get-NetFirewallRule -DisplayName "Permitir SQL 1433" | Get-NetFirewallPortFilter
Get-NetFirewallApplicationFilter | Where Program -like "*miapp*" | Get-NetFirewallRule
# Logs
Set-NetFirewallProfile -Profile Domain -LogAllowed True -LogBlocked True -LogFileName "C:\Windows\System32\LogFiles\Firewall\pfirewall.log" -LogMaxSizeKilobytes 32768
```
**Perfiles:** Domain (dominio), Private, Public. **Nunca** dejar Public con `DefaultInboundAction = Allow`.
**Reglas de conexión saliente:** por defecto `Allow` → si necesitas bloquear salidas, cambia `DefaultOutboundAction = Block` y crea excepciones (⚠ RIESGO: rompe apps).

### C10.3 — AppLocker: reglas de aplicación

**P:** AppLocker: reglas de aplicación

**R:**
```powershell
Get-AppLockerPolicy -Effective | Select -ExpandProperty RuleCollections
Test-AppLockerPolicy -Path "C:\Windows\System32\notepad.exe" -User Everyone
```
**Tipos de reglas:** **Path**, **Hash**, **Publisher** (certificado — recomendado).
**GPO:** `Computer Configuration → Windows Settings → Security Settings → Application Control Policies → AppLocker`.
**Errores:**
- Reglas no se aplican → servicio **Application Identity (`AppIDSvc`)** debe estar **Manual/Inicio**; AppLocker requiere que el servicio esté activo.
- Error `0x80070020` → regla de hash duplicada.
- Aplicación bloqueada → evento `8004`/`8005`/`8006`/`8007` en **Registro → Aplicaciones y Servicios → Microsoft → Windows → AppLocker**.
- `Get-AppLockerPolicy -Local` vs -Domain: aplica la correcta según GPO.

### C10.4 — Windows Defender Application Control (WDAC / Code Integrity)

**P:** Windows Defender Application Control (WDAC / Code Integrity)

**R:**
```powershell
Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard |
  Select CodeIntegrityPolicyEnforcementStatus, UsermodeCodeIntegrityPolicyEnforcementStatus
ConvertFrom-CIPolicy .\SiPolicy.xml C:\Windows\System32\CodeIntegrity\SIPolicy.p7b
New-CIPolicy -Level Publisher -FilePath .\cipolicy.xml -UserPEs -ScanPath C:\App
```
**Diferencia clave con AppLocker:** WDAC opera a nivel de **kernel/policy binaria**, es más resistente, pero su mala configuración puede **impedir el arranque o la actualización de Windows**.
**⚠ RIESGO ALTO:** aplicar WDAC sin probar en laboratorio puede dejar máquinas inutilizables. Siempre tener política de recuperación y modo de auditoría (`Audit` mode) primero.
**Vinculación con HVCI/VBS:** WDAC + HVCI requiere virtualización basada en seguridad habilitada (`bcdedit /set hypervisorlaunchtype auto`).

### C10.5 — Windows LAPS y administración de contraseñas locales

**P:** Windows LAPS y administración de contraseñas locales

**R:**
```powershell
# Habilitar LAPS (nativo desde Windows 11/2019+ con actualización KB)
Update-LapsADSchema                              # extiende esquema AD (solo admin de esquema)
Set-ADComputer -Identity "PC01" -msLAPS-PasswordExpirationTime (Get-Date).AddDays(30).ToFileTime()
Get-LapsADPassword -Identity "PC01" -AsPlainText
# LAPS local (sin AD) en Win10/11
lapscompute                 # cmdlet de módulo LAPS instalado
```
**Errores:** `0x80090016` (clave pública no disponible), `PasswordEncryptionPrincipal` no configurado, extensión de esquema no actualizada.
**⚠ RIESGO:** no expongas la contraseña de LAPS en logs, tickets o scripts. Acceso auditado.

### C10.6 — Protección Ransomware y control de carpetas

**P:** Protección Ransomware y control de carpetas

**Activar:**
```powershell
Set-MpPreference -EnableControlledFolderAccess Enabled
Add-MpPreference -ControlledFolderAccessProtectedFolders "C:\DatosCriticos"
Add-MpPreference -ControlledFolderAccessAllowedApplications "C:\App\miapp.exe"
```
**Eventos:** `Registro → Aplicaciones y Servicios → Microsoft → Windows → Windows Defender → Operacional` → IDs `1123` (acceso bloqueado), `1124` (audit).
**Errores:** `0x80070005` al activar si hay política de tercero; carpetas protegidas no accesibles para apps legítimas → añadir allowlist.

### C10.7 — Responder a un incidente de seguridad (checklist)

**P:** Responder a un incidente de seguridad (checklist)

**R:**

1. **Aislar:** desactivar Wi-Fi/desconectar de red, no apagar (para preservar memoria si es necesario).
2. **Preservar evidencias:** capturar `Get-MpThreatDetection`, logs de seguridad (`wevtutil epl Security C:\ev\security.evtx`), dumps de procesos sospechosos (`procdump -ma <pid>`), `autoruns`, listado de tareas (`schtasks /query /fo LIST /v`).
3. **Identificar alcance:** cuentas afectadas, equipos, datos accedidos.
4. **Contener:** deshabilitar cuentas comprometidas, rotar contraseñas, bloquear IPs/dominios, aplicar políticas de firewall.
5. **Erradicar:** eliminar persistencia (clave `Run`, tareas, servicios, drivers, WMI subscriptions), escaneo offline, formateo si hay confirmación de compromiso profundo.
6. **Recuperar:** desde copias verificadas (no infectadas) y con imágenes limpias.
7. **Documentar:** línea temporal, causa raíz, IOC (hashes, dominios, IPs), acciones tomadas, mejoras preventivas.

---

## C11. Hyper-V, WSL2 y virtualización

### C11.1 — Habilitar Hyper-V y diagnosticar fallos

**P:** Habilitar Hyper-V y diagnosticar fallos

**R:**
```powershell
Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All -NoRestart
Get-WindowsOptionalFeature -Online | Where FeatureName -match "Hyper-V" | Select FeatureName, State
Get-Service vmcompute, vmms | Select Status, StartType
```
**Errores:**
- **"No se pudo iniciar Hyper-V"** → BIOS: VT-x/AMD-V + SLAT habilitados; `bcdedit /set hypervisorlaunchtype auto`.
- **`vmcompute` no inicia** → dependencias: `Get-CimInstance Win32_Service -Filter "Name='vmcompute'"` → revisa `WMI` y espacio en `C:\ProgramData\Microsoft\Windows\Hyper-V`.
- **`0x80070002` al crear VM** → ruta de discos/VDI inexistente.
- **Desactivar sin desinstalar:** `bcdedit /set hypervisorlaunchtype off` (para Dual Boot con otro hypervisor o rendimiento de GPU en juegos).
- **VM no arranca:** revisar generación (Gen1=BIOS, Gen2=UEFI+Secure Boot), disco `.vhdx` en NTFS con espacio.

### C11.2 — WSL2: instalación, diagnóstico y red

**P:** WSL2: instalación, diagnóstico y red

**R:**
```powershell
wsl --status
wsl --list --verbose
wsl --update
wsl --set-default-version 2
wsl --install -d Ubuntu
wsl --shutdown
```
**Requisitos:** Virtual Machine Platform + Windows Subsystem for Linux habilitados; VT-x activo.
**Errores y solución:**
| Error | Causa | Solución |
|---|---|---|
| `WslRegisterDistribution failed 0x8007019e` | features no habilitadas | `wsl --install` o `Enable-WindowsOptionalFeature` |
| `0x80370102` | VM platform/VBS o VT-x desactivado | BIOS + `Enable-WindowsOptionalFeature -FeatureName VirtualMachinePlatform` |
| `0x800701b1` | archivo `ext4.vhdx` corrupto | `wsl --unregister` + reinstalar distro (⚠ borra datos) |
| `Wsl_E_Failed` con Docker | conflito con antivirus/LSP | desactivar inspección de tráfico o añadir exclusión |
| Sin red / `resolv.conf` | systemd o WSL no resuelve | `wsl --shutdown`; editar `/etc/resolv.conf` o usar `generateResolvConf` en `/etc/wsl.conf` |
| Rendimiento lento en `/mnt/c` | traducción 9P | trabajar dentro de `~/` (ext4) |
**Puertos:** WSL2 usa NAT; para exponer servicios en la LAN:
```powershell
Add-NetFirewallHyperVVMSetting -Name "{40E0AC32-46A5-438A-A0B2-2B479E8F2E90}" -DefaultInboundAction Allow
# o en C:\Users\<u>\.wslconfig: [wsl2] networkingMode=mirrored
```

### C11.3 — Contenedores y Docker en Windows

**P:** Contenedores y Docker en Windows

**R:**
```powershell
# Windows containers vs Linux containers
docker version
docker run --rm mcr.microsoft.com/powershell pwsh -c "Get-ComputerInfo OsName"
# Hyper-V isolation
docker run --isolation=hyperv mcr.microsoft.com/windows/servercore:ltsc2022 cmd /c echo hola
```
**Errores:**
- `error during connect: open //./pipe/docker_engine` → servicio Docker Desktop o `com.docker.service` no iniciado.
- `os/linux not supported` → intentando correr imagen Linux en contenedor Windows (o al revés): cambiar el modo de Docker Desktop (Linux/Windows containers).
- `The container operating system does not match` → imagen del host vs contenedor incompatibles (`ltsc2019` vs `ltsc2022`).
- Lentitud en `/mnt/c` → montar volumenes sobre WSL ext4.

### C11.4 — Rendimiento de VMs y Host

**P:** Rendimiento de VMs y Host

**R:**
```powershell
Get-VM | Select Name, State, MemoryAssigned, Uptime
Get-VMProcessor -VMName "VM01" | Select Count, CompatibilityForMigrationEnabled
Set-VMMemory -VMName "VM01" -DynamicMemoryEnabled $true -MinimumBytes 1GB -MaximumBytes 8GB
Get-VMNetworkAdapter -VMName "VM01" | Select SwitchName, MacAddress, IPAddresses
Get-VHD -Path "C:\VMs\VM01\disk.vhdx" | Select VhdType, VhdFormat, Size, FileSize
Optimize-VHD -Path "C:\VMs\VM01\disk.vhdx" -Mode Full
```
**Rendimiento:**
- Usar **Generation 2**, VHDX dinámico, desactivar compatibilidad de migración si no se necesita.
- Desactivar **Dynamic Memory** y asignar RAM fija para cargas estables.
- Desactivar **Checkpoints** en producción (crecen y fragmentan VHDs); usar `CheckpointType Standard` solo en lab.
- Verificar **GPU-PV**/DDA para VDI.

---

## C12. Registro de eventos y diagnóstico

### C12.1 — Consultas avanzadas de eventos

**P:** Consultas avanzadas de eventos

**R:**
```powershell
# Errores críticos del sistema en las últimas 24 h
Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2; StartTime=(Get-Date).AddHours(-24)} |
  Select TimeCreated, Id, ProviderName, Message | Format-Table -AutoSize -Wrap
# Por ID concreto
Get-WinEvent -FilterHashtable @{LogName='System'; Id=41} -MaxEvents 5 |
  Select TimeCreated, @{n='Reason';e={$_.Properties[0].Value}}
# Búsqueda de texto
Get-WinEvent -FilterXPath "*[System[TimeCreated[timediff(@SystemTime) <= 86400000]]] and *[EventData[Data[like(.,'0x800')]]]" `
  -LogName Application -MaxEvents 50
# Agrupar por origen
Get-WinEvent -LogName System -MaxEvents 500 | Group ProviderName | Sort Count -Descending | Select Count, Name
```

### C12.2 — Logs más útiles y sus IDs clave

**P:** Logs más útiles y sus IDs clave

**R:**

| Log | IDs relevantes | Qué indica |
|---|---|---|
| **System** | `41` Kernel-Power | apagado sin apagado limpio (BSOD/power) |
| | `1001` BugCheck | BSOD con código y parámetros |
| | `6008` | apagado inesperado |
| | `7000/7001/7009/7011` | servicios que no inician/timeout |
| | `7034/7031` | servicio terminó inesperadamente |
| | `2004` Resource-Exhaustion-Detector | falta de memoria virtual |
| | `153/129` (storahci/stornvme) | reinicio de controlador de disco |
| | `5120/5121` (iSCSI) | errores de almacenamiento |
| **Application** | `1000` | aplicación caída (faulting module) |
| | `1001` Watson | reporte de error |
| | `1026` | .NET runtime exception |
| | `8194`/`8198` | VSS (copia de seguridad) |
| **Security** | `4625` | inicio de sesión fallido |
| | `4624` (tipo 3/10) | inicio de sesión exitoso (red/Remoto) |
| | `4648` | inicio con credenciales explícitas |
| | `4720`/`4726` | usuario creado/eliminado |
| | `4732/4728` | miembro agregado a grupo local/dominio |
| | `4663/4660` | acceso/borrado de objeto |
| | `1102` | log de seguridad limpiado |
| **WindowsUpdateClient** | `19/20/43` | instalación exitosa/fallida |
| **DISM** | `...DISM-Operational` | fallos de imagen |

### C12.3 — Colectores de eventos y alertas

**P:** Colectores de eventos y alertas

**R:**
```powershell
# Crear un log personalizado
wevtutil sl "Soporte/MiLog" /e:true /rt:true /l:10485760
wevtutil sl "Soporte/MiLog" /cc                          # limpiar
# Forwarding a un servidor (WEC)
wecutil qc /q                                            # configurar como colector
wevtutil ss SubscriptionName /c:DC01                     # suscribirse
# Exportar/limpiar logs
wevtutil epl System C:\Backup\system.evtx
wevtutil cl Application
```
**Alertas:** usar **Task Scheduler + PowerShell** para leer logs y enviar correo/webhook:
```powershell
$action = New-ScheduledTaskAction -Execute PowerShell.exe -Argument '-NoProfile -Command "Get-WinEvent -LogName System -FilterXPath \"*[System[(EventID=41)]]\" | Send-MailMessage -To soporte@empresa.local -Subject \"Kernel-Power 41 en $env:COMPUTERNAME\" -SmtpServer smtp.empresa.local"'
Register-ScheduledTask -TaskName "AlertaKernelPower41" -Action $action -Trigger (New-ScheduledTaskTrigger -Once -At (Get-Date))
```

### C12.4 — Diagnóstico de un problema "sin errores en logs"

**P:** Diagnóstico de un problema "sin errores en logs"

**R:**

1. Amplía la ventana temporal y sube el nivel: `Get-WinEvent -LogName System -MaxEvents 1000` incluyendo `Information` y `Warning`.
2. Activa **auditoría avanzada** (C2.4) y **Verbose logging** de la app afectada.
3. Captura con **WPR/ETW** (C5.2) durante la reproducción.
4. Habilita **logging de diagnóstico de Windows** (`msdt.exe`, o `logman`).
5. Revisa **Registro de Windows → Aplicaciones y Servicios → Microsoft → Windows** (sublogs).
6. Correlaciona con cambios: `Get-WinEvent -LogName "Microsoft-Windows-WindowsUpdateClient/Operational"`, instalaciones (`msi` → `Event 11707/1033`), controladores (`DriverFrameworks-UserMode`).

---

## C13. PowerShell avanzado y automatización

### C13.1 — Manejo de errores, transcripciones y logging

**P:** Manejo de errores, transcripciones y logging

**R:**
```powershell
$ErrorActionPreference = 'Stop'
try {
  $res = Get-Service -Name "ServicioInexistente" -ErrorAction Stop
} catch [Microsoft.PowerShell.Commands.ServiceCommandException] {
  Write-Warning "Servicio no encontrado: $($_.Exception.Message)"
} finally {
  Write-Host "Fin del intento"
}
# Transcripción completa (auditoría de sesiones)
Start-Transcript -Path "C:\Logs\sesion_$(Get-Date -f yyyyMMdd_HHmm).log" -Append
Stop-Transcript
# Logging estructurado
Start-ThreadJob { Write-Output "job" } | Receive-Job
```
**Buenas prácticas:** nunca usar `SilentlyContinue` sin revisar `$?`; validar parámetros con `[Parameter(Mandatory)]` y `ValidateScript`; evitar `Invoke-Expression` (inyección).

### C13.2 — Script remoto, despliegue y ejecución masiva

**P:** Script remoto, despliegue y ejecución masiva

**R:**
```powershell
# Sesión persistente
$s = New-PSSession -ComputerName srv01, srv02 -Credential (Get-Credential)
Invoke-Command -Session $s -ScriptBlock { Restart-Service Spooler; Get-Service Spooler }
Invoke-Command -Session $s -FilePath .\fix.ps1
Remove-PSSession $s
# WinRM sobre firewall
Enable-PSRemoting -Force -SkipNetworkProfileCheck
Set-NetFirewallRule -Name "WINRM-HTTP-In-TCP-PUBLIC" -RemoteAddress Any   # ⚠ RIESGO: solo si es necesario
# Despliegue de módulo a varios equipos
Invoke-Command -ComputerName (Get-ADComputer -Filter * -SearchBase "OU=PCs,DC=empresa,DC=local").Name `
  -ScriptBlock { Install-Module MiModulo -Force } -ThrottleLimit 10
```
**⚠ RIESGO:** `Invoke-Command` con credenciales de dominio en muchos equipos amplía el impacto de un error. Prueba siempre en un grupo piloto.

### C13.3 — Monitoreo proactivo con PowerShell

**P:** Monitoreo proactivo con PowerShell

**R:**
```powershell
# Tarea programada: alerta de disco < 10 %
$act = New-ScheduledTaskAction -Execute powershell.exe -Argument '-NoProfile -c "Get-PSDrive C | Where-Object {$_.Free/1GB -lt 10} | ForEach-Object { Send-MailMessage -to soporte@empresa.local -subject \"Disco bajo en $env:COMPUTERNAME\" -SmtpServer smtp.empresa.local }"'
Register-ScheduledTask -TaskName "AlertaDiscoBajo" -Action $act -Trigger (New-ScheduledTaskTrigger -Daily -At 9am)
# Health check remoto
$results = foreach ($c in (Get-ADComputer -Filter *).Name) {
  [pscustomobject]@{
    PC = $c
    Ping = Test-Connection $c -Count 1 -Quiet
    DiskFree = Invoke-Command -ComputerName $c -ScriptBlock { (Get-PSDrive C).Free/1GB } -ErrorAction SilentlyContinue
    LastBoot = Invoke-Command -ComputerName $c -ScriptBlock { (Get-CimInstance Win32_OperatingSystem).LastBootUpTime } -ErrorAction SilentlyContinue
  }
}
$results | Export-Csv "C:\Informes\health_$(Get-Date -f yyyyMMdd).csv" -NoTypeInformation
```

### C13.4 — Módulos útiles para soporte

**P:** Módulos útiles para soporte

**R:**

| Módulo | Uso |
|---|---|
| `ActiveDirectory` | cuentas/grupos/OU/diagnóstico AD |
| `GroupPolicy` | GPO desde consola |
| `LAPS` | contraseñas locales administradas |
| `WindowsUpdate` / `PSWindowsUpdate` | gestión de updates vía PowerShell |
| `NetTCPIP`, `NetAdapter` | red |
| `Storage`, `Disk` | discos/volumenes |
| `DnsServer` | gestión DNS (Server) |
| `Hyper-V` | VMs |
| `Microsoft.PowerShell.Management` / `.Utility` | básico |
```powershell
Install-Module PSWindowsUpdate -Scope CurrentUser -Force
Get-WindowsUpdate -Install -AcceptAll -AutoReboot
```

---

## C14. Gestión remota (WinRM, SSH, RDP)

### C14.1 — Configurar y diagnosticar WinRM

**P:** Configurar y diagnosticar WinRM

**R:**
```powershell
winrm quickconfig
winrm enumerate winrm/config/listener
winrm get winrm/config
Get-Service WinRM | Select Status, StartType
Test-WSMan servidor01
# Kerberos vs NTLM
Get-Item WSMan:\localhost\Service\Auth\*
Set-Item WSMan:\localhost\Service\Auth\Kerberos -Value $true
Set-Item WSMan:\localhost\Service\Auth\Basic -Value $false   # ⚠ Basic envía credenciales en claro
```
**Errores:**
- `WinRM cannot process the request` / `0x80338012` → WinRM no escucha → `Enable-PSRemoting -Force`.
- `Access is denied` → CredSSP/credenciales → `Enable-PSRemoting -Force` + usuario en `Remote Management Users`.
- `0x80070005` → firewall (TCP 5985/5986) o GPO de remotización deshabilitada.
- `The WinRM client cannot process the request` con doble hop → **CredSSP** o delegación Kerberos (solo habilitar CredSSP con criterio: ⚠ expone credenciales al servidor destino).
```powershell
Enable-PSRemoting -Force
Set-Item WSMan:\localhost\Client\TrustedHosts -Value "servidor01" -Force   # solo NTLM, sin dominio
Set-Item WSMan:\localhost\Client\TrustedHosts -Value "*" -Force           # ⚠ RIESGO ALTO, evitar
```

### C14.2 — SSH en Windows

**P:** SSH en Windows

**R:**
```powershell
Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
Start-Service sshd
Set-Service sshd -StartupType Automatic
New-NetFirewallRule -Name sshd -DisplayName 'OpenSSH Server (sshd)' -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
# Claves públicas
Add-Content -Path "$env:ProgramData\ssh\administrators_authorized_keys" -Value "ssh-rsa AAAA... usuario@empresa"
icacls "$env:ProgramData\ssh\administrators_authorized_keys" /inheritance:r /grant "Administrators:F" /grant "SYSTEM:F"
```
**Errores:** permisos de `administrators_authorized_keys` incorrectos (debe ser Administrators+SYSTEM con herencia quitada), `sshd_config` con `PasswordAuthentication no` sin claves cargadas.

### C14.3 — Remote Desktop: diagnóstico de fallos

**P:** Remote Desktop: diagnóstico de fallos

**Errores comunes:**
| Error | Significado | Solución |
|---|---|---|
| `No se puede conectar... no está habilitado` | RDP desactivado | `System → Remote → Enable remote desktop` o `Set-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server' fDenyTSConnections 1` |
| `Error de autenticación del protocolo` | NLA/certificado | activar NLA, revisar certificado del host |
| `La composición de escritorio no funciona` | GPU/drivers, o límite de sesiones | actualizar GPU, revisar `rdpwrap`/SAL |
| `CredSSP` `0x90300`/encryption | política de credenciales | GPO: **Especificar el nivel de cifrado** + `EncryptionOracle Remediation` |
| `No hay sesiones disponibles` | límite de licencias RDS | activar RDS CALs, rol RD Session Host |
**Comandos:**
```powershell
Set-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server' -Name fDenyTSConnections -Value 0
Enable-NetFirewallRule -DisplayGroup "Remote Desktop"
qwinsta                      # sesiones activas
logoff <ID> /server:<host>   # cerrar sesión colgada
tscon <ID> /password:<pass>  # reconectar sesión
```
**⚠ RIESGO:** redirigir sesiones con `tscon` requiere conocer credenciales y es sensible; auditar su uso.

### C14.4 — Sysinternals y herramientas de diagnóstico esenciales

**P:** Sysinternals y herramientas de diagnóstico esenciales

**R:**

| Herramienta | Uso |
|---|---|
| `procexp` / `procexp64` | procesos con detalle, colores, `.dll` cargados |
| `procmon` | trazado de acceso a archivos/registro/red (¡muy verboso, filtrar!) |
| `autoruns` | todo lo que se ejecuta al inicio (con fondo rojo si el archivo no existe) |
| `handle` / `handle64` | qué proceso tiene un archivo abierto |
| `strings` | extraer cadenas de un binario |
| `tcpview` | conexiones TCP/UDP en vivo con proceso |
| `psloggedon` | quién está conectado |
| `psservice` | gestionar servicios remotamente |
| `sdelete` | borrado seguro de archivos (⚠ destructivo) |
| `dbgview` | mensajes DebugView/DbgPrint de drivers |
| `procdump` | dumps con reglas (hang, CPU, exception) |
```text
procdump -ma -n 3 -s 10 -cpu 80 notepad.exe C:\dumps\np
procmon /AcceptEula /BackingFile C:\pm.etl /MinSize 100
```

---

## C15. Perfiles de usuario, roaming, FSLogix y Outlook

### C15.1 — Diagnóstico de perfiles dañados en dominio

**P:** Diagnóstico de perfiles dañados en dominio

**Síntomas:** "Se ha creado un perfil temporal", "No se pudo cargar la carpeta", lentitud de inicio.
**Pasos:**
1. Identifica el SID del usuario: `whoami /user`.
2. `regedit` → `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList` → busca `S-1-5-21-...-1001`. Si hay una clave `.bak` junto a la correcta → perfil corrupto.
3. **⚠ RIESGO:** borrar la clave de registro del perfil = perder configuración. Exporta la clave antes.
4. Solución limpia: renombrar el perfil en disco, eliminar la entrada del registro y dejar que Windows cree uno nuevo; luego copiar datos.
5. Verifica permisos NTFS del nuevo perfil: el usuario debe ser dueño con control total.
6. Comprueba `ProfileImagePath` y que no apunte a una ruta antigua/red inaccesible.

### C15.2 — FSLogix en entornos RDS/W365/AVD

**P:** FSLogix en entornos RDS/W365/AVD

**R:**
```powershell
# Comprobar perfil
Get-ChildItem HKLM:\SOFTWARE\FSLogix\Profiles
# Redirigir contenedor de perfil
New-Item -Path "HKLM:\SOFTWARE\FSLogix\Profiles" -Force
Set-ItemProperty -Path "HKLM:\SOFTWARE\FSLogix\Profiles" -Name "Enabled" -Value 1 -Type DWord
Set-ItemProperty -Path "HKLM:\SOFTWARE\FSLogix\Profiles" -Name "VHDLocations" -Value "\\fs01\fslogix$\%username%" -Type String
```
**Errores:**
- `0x80070020` → VHD en uso por otra sesión → cerrar sesión y comprobar `Get-VHD`.
- Perfil no monta → **perfil del equipo** debe tener acceso SMB al share; comprobar que el share tenga `Full Control` para el usuario en NTFS y compartir.
- Crecimiento → configurar `SizeInMBs` + `SizeInMBs` con `VolumeType=VHDX` y `IsDynamic=1`.
- Outlook OST bloqueado → integrar con **Outlook Cached Mode** y revisar quotas.

### C15.3 — Outlook: OST/PST corruptos, caché y reparación

**P:** Outlook: OST/PST corruptos, caché y reparación

**Síntomas:** Outlook se congela al abrir, error `0x8004010F`, `0x80040115`, mensajes no se envían.
**Pasos:**
1. Cierra Outlook y matar procesos (`OUTLOOK.EXE` en Task Manager).
2. Compresión/arranque limpio: `out.exe /safe` (Safe Mode) → descarta add-ins.
3. Desactivar add-ins: **Archivo → Opciones → Complementos → Administrar: Complementos COM → Ir → desactivar** todos → activar de uno en uno.
4. Verificar archivo OST/PST: `scanpst.exe` (ubicación `C:\Program Files\Microsoft Office\root\Office16\` para M365; versión x86 en `Program Files (x86)`).
5. Si el OST está corrupto: cierra Outlook, renombra el `.ost` (`C:\Users\<u>\AppData\Local\Microsoft\Outlook\`) → Outlook lo recrea (para Exchange/IMAP el OST es regenerable; **un PST no** → solo `scanpst`).
6. **Corrupción de perfil de correo (error `0x80040115`):** crear perfil nuevo: **Panel de control → Correo → Mostrar perfiles → Agregar**.
7. Autodiscover fallando → comprobar registro SCP en AD (`Get-ClientAccessService`) y registros DNS `autodiscover.<dominio>`.

### C15.4 — OneDrive: sincronización detenida o bucles

**P:** OneDrive: sincronización detenida o bucles

**Pasos:**
1. `OneDrive.exe /reset` → sincronización completa (⚠ puede tardar).
2. Verificar cuentas: **Configuración → Cuentas** → quitar y volver a conectar.
3. Archivos con caracteres no soportados: Windows no permite `: * ? " < > |` → renombrar.
4. Archivos > 250.000 elementos o > 250 GB por carpeta → límite de sincronización.
5. Reanudar descargas: `OneDrive.exe /shutdown` y reabrir.
6. Errores `0x8004de40`, `0x8004de2a` → proxy/firewall → revisar reglas para `*.sharepoint.com`, `storage.live.com`, `oneclient.sfx.ms`.
7. Espacio: **Configuración → Almacenamiento y respaldo → Liberar espacio** (archivos bajo demanda requieren Windows 10/11 con Files On-Demand).

---

## C16. Discos avanzados: ReFS, VHD, RAID y recuperación

### C16.1 — Comparativa de sistemas de archivos

**P:** Comparativa de sistemas de archivos

**R:**

| FS | Uso | Características | Límites |
|---|---|---|---|
| **NTFS** | general, boot | permisos, cifrado EFS, compresión, journaling, quotas | 256 TB, sin checksums de datos |
| **ReFS** | datos/backup/VM | checksums de integridad, auto-reparación, *block cloning*, *VHD delgadas* | no se puede usar para boot en versiones normales; sin quotas/EFS |
| **FAT32** | USB/UEFI (EFI) | compatible | 4 GB por archivo, 32 GB en Windows |
| **exFAT** | USB/SD grandes | sin límite práctico por archivo, ligero | sin permisos/seguridad |
| **DFS-N/S** | red | namespace + replicación | requiere AD |

```powershell
Get-Volume | Select DriveLetter, FileSystem, FileSystemLabel, @{n='SizeGB';e={[math]::Round($_.Size/1GB)}}, @{n='FreeGB';e={[math]::Round($_.SizeRemaining/1GB)}}
Format-Volume -DriveLetter D -FileSystem ReFS -NewFileSystemLabel "Datos" -AllocationUnitSize 65536
```
**Integridad de ReFS:**
```powershell
Repair-Volume -DriveLetter D -Scan   # escaneo
Get-FileIntegrity -Path "D:\archivo.dat"   # estado de integridad
```

### C16.2 — VHD/VHDX: crear, montar y compactar

**P:** VHD/VHDX: crear, montar y compactar

**R:**
```powershell
New-VHD -Path C:\VMs\disco.vhdx -SizeBytes 100GB -Dynamic
Mount-VHD -Path C:\VMs\disco.vhdx
Get-Disk | Where PartitionStyle -eq RAW
Initialize-Disk -Number 2 -PartitionStyle GPT
New-Partition -DiskNumber 2 -UseMaximumSize -DriveLetter V | Format-Volume -FileSystem NTFS -Label "Datos"
Dismount-VHD -Path C:\VMs\disco.vhdx
Optimize-VHD -Path C:\VMs\disco.vhdx -Mode Full    # compacta (requiere Hyper-V)
```
**Errores:** `Mount-VHD` falla si el archivo está en uso; `.vhd` degenerada → intentar `chkdsk V: /f` tras montar; VHD en SMB requiere versión de SMB adecuada.

### C16.3 — Recuperación de datos y volumen dañado

**P:** Recuperación de datos y volumen dañado

**Flujo:**
1. **No escribir** sobre el volumen afectado.
2. Montar en modo solo lectura:
```text
diskpart → select volume X → attributes volume set readonly
```
3. Intentar `chkdsk X: /f` **solo si** el fallo es lógico y el disco está sano.
4. Clonar el disco con `dd`/`ddrescue` (desde Linux) o `dd` de Sysinternals antes de más intentos.
5. Software de recuperación: R-Studio, UFS Explorer, Recuva (archivos borrados recientemente).
6. VSS instantáneas: `vssadmin list shadows` → montar con `mklink` o ShadowExplorer.
7. ReFS: `Repair-Volume` + `Get-FileIntegrity`; ReFS puede recuperar archivos por checksum aunque el resto esté corrupto.
**⚠ RIESGO:** con SMART en fallo o ruidos mecánicos, el intento de recuperación empeora el daño. Apagar y acudir a laboratorio.

### C16.4 — Chkdsk en profundidad y estados de volumen

**P:** Chkdsk en profundidad y estados de volumen

**R:**
```text
fsutil dirty query C:            # ¿está marcado como sucio?
chkdsk C: /f /r /x /scan         # /scan = en línea (Win8+), menos intrusivo
chkdsk C: /offlinescanandfix     # arrancando desde otro SO/USB (más potente)
```
**Interpretación:**
- `El tipo del sistema de archivos es NTFS` + resumen OK → sano.
- `Se han corregido errores` → revisar log en `%SystemRoot%\Logs\CBS` o eventos `Wininit`/`Chkdsk` (ID 1001 en System con resumen).
- `No se pudo recuperar un archivo` → posible pérdida de datos sectorial → respaldo inmediato + reemplazo de disco si persiste.
**⚠ RIESGO:** en discos dañados, `/r` multiplica las lecturas y puede degradar el medio.

### C16.5 — RAID, discos dinámicos y Storage Spaces

**P:** RAID, discos dinámicos y Storage Spaces

**R:**
```powershell
Get-Disk | Select Number, FriendlyName, OperationalStatus, PartitionStyle, BusType
Get-VirtualDisk | Select FriendlyName, HealthStatus, Size
Get-StoragePool | Select FriendlyName, HealthStatus, AllocatedSize
New-StoragePool -FriendlyName "Pool01" -PhysicalDisks (Get-PhysicalDisk -CanPool $true)
New-VirtualDisk -StoragePoolFriendlyName "Pool01" -FriendlyName "VDisco" -Size 100GB -ResiliencySettingName Mirror
Initialize-Disk -Number (Get-Disk | Where OperationalStatus -eq Offline | Select -First 1).Number -PartitionStyle GPT
```
**Errores:** `HealthStatus = Unhealthy` → identificar disco fallido con `Get-PhysicalDisk | Where HealthStatus -ne OK` y sustituir; `Predictive Failure` → migrar datos; RAID de fabricante → usar utilidades del controlador (PERC, Smart Storage).

---

## C17. WSUS, Windows Update for Business y gestión de parches

### C17.1 — Configurar un cliente Windows para WSUS

**P:** Configurar un cliente Windows para WSUS

**R:**
```powershell
# Registrar el cliente con el servidor WSUS
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate" /v WUServer /t REG_SZ /d "http://wsus01:8530" /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate" /v WUStatusServer /t REG_SZ /d "http://wsus01:8530" /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU" /v UseWUServer /t REG_DWORD /d 1 /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU" /v NoAutoUpdate /t REG_DWORD /d 0 /f
net stop wuauserv && net start wuauserv
wuauclt /detectnow /reportnow      # Windows 10/11: USOClient StartInteractiveScan
gpupdate /force
```
**Diagnóstico de cliente no sincronizado:**
```text
wuauclt /resetauthorization /detectnow
```
- Revisar `%SystemRoot%\SoftwareDistribution\WSUS` y log `WindowsUpdate.log`.
- Comprobar que el cliente puede acceder a `http://wsus01:8530/SelfUpdate` (firewall, IIS).
- `Get-WindowsUpdateLog` para convertir el log binario a texto.

### C17.2 — Depurar el servidor WSUS

**P:** Depurar el servidor WSUS

**R:**
```powershell
# Espacio de contenido
Get-WsusServer | Select Name, PortNumber, Port
Get-WsusContent | Measure-Object -Property Size -Sum
# Sincronización
(Get-WsusServer).GetSubscription().GetLastSynchronizationInfo()
# Suspensión/reanudación de aprobaciones
(Get-WsusServer).GetApproval(...) | Select Name, Deadline
```
**Errores comunes:**
- **Clientes no aparecen en la consola** → `wsusutil reset`, revisar IIS `WsusPool` (Application Pools) → reiniciar, límite de memoria de IIS.
- **Sincronización fallida** → revisar proxy (`wsusutil configuressproxy`), certificados (si usa HTTPS), y logs en `C:\Program Files\Update Services\LogFiles`.
- **Sincronización lenta** → usar **URL alternativas** (rol WSUS con IIS), habilitar `Serve updates from upstream server` para branches, y replicar contenido.
- **"Error 0x80072EE2"** en clientes → timeout con el servidor; revisar proxy/MTU.

### C17.3 — Windows Update for Business, Anillos y pausas

**P:** Windows Update for Business, Anillos y pausas

**Configuración por GPO/Intune:**
- **Configuración del equipo → Plantillas administrativas → Componentes de Windows → Windows Update → Administrar experiencias de usuario → Seleccionar cuándo recibir actualizaciones de calidad** → *Aplazar características actualizaciones* / *Aplazar actualizaciones de calidad*.
- **Configuración de Windows Update para empresas** → políticas de entrega.
- **Anillos de implementación (deployment rings):** Piloto → Ampliado → General → Crítico (o niveles por OU).
- **Pausa global** desde Intune o `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\PauseQualityUpdates` / `PauseFeatureUpdatesStartTime`.
**Canales de servicio:** SAC (Servicing Channel) semestral; para Win10/11: `TargetReleaseVersion` para fijar versión:
```text
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate" /v TargetReleaseVersion /t REG_DWORD /d 1 /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate" /v ProductVersion /t REG_SZ /d "Windows 11" /f
reg add "HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate" /v TargetReleaseVersionInfo /t REG_SZ /d "24H2" /f
```

### C17.4 — Reporte de cumplimiento de parches

**P:** Reporte de cumplimiento de parches

**R:**
```powershell
# Qué falta en cada equipo
$report = Get-WindowsUpdate -MicrosoftUpdate -ErrorAction SilentlyContinue |
  Select ComputerName, KBArticleID, Title, Severity, @{n='MSSeverity';e={$_.MsrcSeverity}}
# Con PSWindowsUpdate sobre el dominio
$computers = (Get-ADComputer -Filter * -SearchBase "OU=PCs,DC=empresa,DC=local").Name
Invoke-Command -ComputerName $computers -ScriptBlock { Get-HotFix | Sort InstalledOn -Descending | Select -First 5 } |
  Export-Csv "C:\Informes\patches_$(Get-Date -f yyyyMMdd).csv" -NoTypeInformation
```
**Indicadores:** % de equipos con el último LCU, equipos con `Missing` crítico, equipos con bloqueo de Windows Update, edad media de parches (`LastBootUpTime` como proxy de reinicio).
**Automatizar:** SCCM/MECM, Intune, WSUS + GPO para forzar horario de reinicio (`NoAutoRebootWithLoggedOnUsers`, `AUOptions=4`).

---

## C18. Depuración de aplicaciones, controladores y fallos de compatibilidad

### C18.1 — Depurar una aplicación que falla (user-mode)

**P:** Depurar una aplicación que falla (user-mode)

**R:**

1. **Reproducir y capturar dump:** `procdump -ma -e 1 -n 3 <pid> C:\dumps\app.dmp` (captura en la 1ª excepción).
2. Abrir en **WinDbg**:
```text
.symfix C:\Symbols
.reload
!analyze -v
kb                     # stack de llamadas
lm m <modulename>      # info del módulo
!threads
!heap -s               # resumen de heap
```
3. Identificar el **módulo culpable** (`.dll` de terceros → buscar versión, actualizar/rollback; `.dll` de Windows → `sfc`/`DISM`).
4. Para **hang (no responde):** `procdump -ma -h <pid>` o `Task Manager → Create dump file`; analizar con `~*k` (stacks de todos los hilos) para ver el bloqueo (lock, espera de red, I/O).
5. **Application Event Log ID 1000:** `Faulting application name`, `Faulting module name`, `Exception code`:
   - `0xc0000005` acceso violación → puntero inválido/uso tras liberar.
   - `0xc0000409` aborto de seguridad (GS cookie) → corrupción de pila/Buffer overrun.
   - `0xe0434352` → excepción .NET gestionada (ver ID 1026 para el tipo).
   - `0x40010004` → DebuggerAttached.

### C18.2 — Compatibilidad: WOW64, redirigir y virtualización de registry/file system

**P:** Compatibilidad: WOW64, redirigir y virtualización de registry/file system

**R:**

- **WOW64:** apps de 32 bits en x64 → claves redirigidas a `HKLM\SOFTWARE\WOW6432Node` y `%ProgramFiles (x86)`.
- **Virtualización de UAC:** escrituras de apps sin privilegios a `C:\Program Files` → redirigen a `C:\Users\<u>\AppData\Local\VirtualStore`.
```powershell
# Ver si la app corre como WOW64
(Get-Item "C:\App\miapp.exe").VersionInfo | Select FileDescription, IsOS64Bit
corflags "C:\App\miapp.exe"      # 32/64 flags del ensamblado .NET
```
- **Errores típicos:** rutas hardcodeadas a `C:\Program Files` en apps 32 bits → usar `%ProgramFiles(x86)%`.
- **App que necesita .NET Framework 3.5:** `Enable-WindowsOptionalFeature -Online -FeatureName NetFx3 -All` (o agregar fuente con `/Source`).

### C18.3 — Análisis de inestabilidad y errores 0xc0000005 a nivel de sistema

**P:** Análisis de inestabilidad y errores 0xc0000005 a nivel de sistema

**R:**
```powershell
# Buscar excepciones fatales recientes
Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='Application Error'; StartTime=(Get-Date).AddDays(-7)} |
  Select TimeCreated, Message | Format-List
# Comprobar controladores firmados/no firmados
Get-WindowsDriver -Online | Where-Object OriginalFileName -ne $null |
  Select Driver, ProviderName, Date, Version, ClassName
```
**Herramientas:** `verifier` (C1.5), `Driver Verifier` con **Special Pool**, **Force IRQL checking**, **Low Resources**; análisis con `!analyze -v`.
**Compatibilidad de controladores:** verificar WHQL (logo de Windows), fecha, y release notes. Controladores de terceros (antivirus, VPN, monitores virtuales) son la causa #1 de BSOD en kernel.

### C18.4 — Automatizar la detección de regresiones tras cambios

**P:** Automatizar la detección de regresiones tras cambios

**R:**

1. **Baseline:** capturar estado con:
```powershell
Get-Service | Select Name, Status, StartType | Sort Name | Export-Csv baseline_svc.csv
Get-WindowsOptionalFeature -Online | Select FeatureName, State | Export-Csv baseline_feat.csv
Get-PnpDevice | Select Class, Status, InstanceId | Export-Csv baseline_pnp.csv
Get-HotFix | Select HotFixID, InstalledOn | Export-Csv baseline_hotfix.csv
Get-NetFirewallRule | Select DisplayName, Enabled | Export-Csv baseline_fw.csv
Get-ItemProperty HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run | Export-Csv baseline_run.csv
```
2. Tras el cambio, recapturar y **comparar** con `Compare-Object`.
3. Prueba de regresión: servicios clave, arranque, red, aplicaciones críticas, impresión, acceso a dominio.
4. Documentar rollback y punto de restauración (B16.1).

---

# APÉNDICE 1 — Índice de preguntas

> El índice es **solo de navegación**. No debe usarse como fuente de respuesta; las respuestas están en cada sección.

## Parte A — Nivel Básico

| ID | Pregunta |
|---|---|
| A1.1 | El equipo no enciende o se queda en pantalla negra |
| A1.2 | El equipo arranca muy lento |
| A1.3 | Windows se queda en "Preparando Windows" o bucle de reinicio |
| A1.4 | Cómo iniciar en modo seguro |
| A1.5 | Reparación de inicio cuando Windows no arranca |
| A1.6 | No recuerdo mi contraseña de Windows |
| A1.7 | El PIN o la huella dejó de funcionar |
| A1.8 | "Tu cuenta ha expirado" o "La cuenta está bloqueada" |
| A1.9 | Pantalla azul (BSOD) al arrancar o usar el equipo |
| A1.10 | El portátil no carga la batería o se apaga al quitar el cargador |
| A2.1 | El equipo va lento y el disco está al 100 % |
| A2.2 | La memoria (RAM) está al 90-100 % |
| A2.3 | El equipo se congela o va a tirones |
| A2.4 | El ventilador está siempre a tope / hace mucho ruido |
| A2.5 | Las aplicaciones tardan en abrir |
| A3.1 | No tengo conexión a Internet |
| A3.2 | El Wi-Fi no aparece o no conecta |
| A3.3 | Se conecta al Wi-Fi pero no carga páginas |
| A3.4 | El internet va lento |
| A3.5 | No puedo ver otros equipos o carpetas compartidas |
| A3.6 | No puedo conectarme a una VPN |
| A3.7 | "Tu conexión no es privada" o errores de certificado |
| A3.8 | Los puertos USB / adaptador de red externo no funcionan |
| A4.1 | Windows Update falla con error |
| A4.2 | Windows Update sigue comprobando o tarda eternamente |
| A4.3 | Una actualización dañó el equipo |
| A4.4 | Quiero posponer o controlar las actualizaciones |
| A4.5 | "Este dispositivo no cumple los requisitos de Windows 11" |
| A5.1 | He borrado un archivo por error, ¿lo recupero? |
| A5.2 | El Explorador de archivos se congela o no responde |
| A5.3 | No puedo crear, renombrar o mover archivos (acceso denegado) |
| A5.4 | Los archivos se abren con el programa equivocado |
| A5.5 | No veo las extensiones de archivo ni archivos ocultos |
| A5.6 | Un archivo ocupa mucho o "no cabe en el destino" |
| A6.1 | La impresora no imprime |
| A6.2 | "Spooler de impresión ha dejado de funcionar" |
| A6.3 | El escáner no encuentra el equipo |
| A6.4 | Los colores de impresión salen mal o en B/N |
| A7.1 | No hay sonido |
| A7.2 | Micrófono no funciona en videollamadas |
| A7.3 | La resolución de pantalla es incorrecta o borrosa |
| A7.4 | El Bluetooth no conecta o desapareció |
| A7.5 | Las notificaciones no aparecen o molestan |
| A8.1 | Un programa no responde |
| A8.2 | Un programa no instala o da error |
| A8.3 | Desinstalar un programa que no aparece en "Agregar o quitar" |
| A8.4 | "Esta aplicación no se instaló" o errores de Microsoft Store |
| A8.5 | Aplicaciones de Windows (Menú Inicio, Configuración, Calculadora) no abren |
| A8.6 | Un programa consume mucha CPU o RAM sin motivo |
| A9.1 | Cómo crear una cuenta de usuario nueva |
| A9.2 | Cómo cambiar el nombre de usuario o de la cuenta |
| A9.3 | Cómo activar la cuenta de administrador oculta |
| A9.4 | Cómo quitar la contraseña de Windows |
| A9.5 | Fondo cambiado, programas extra o publicidad (malware) |
| A9.6 | El perfil de usuario está dañado |
| A10.1 | El disco C: está lleno |
| A10.2 | "Disco casi lleno" sin motivo |
| A10.3 | Cómo comprobar la salud del disco |
| A10.4 | Cómo liberar espacio sin borrar mis archivos |
| A11.1 | Cómo hacer una copia de seguridad de mis archivos |
| A11.2 | Cómo restauro mi equipo desde una copia de seguridad |
| A11.3 | Cómo protejo mis archivos en la nube |
| A11.4 | Recuperar un equipo que no arranca con mis datos |
| A12.1 | Creo que tengo virus o malware |
| A12.2 | Cómo elegir y mantener una contraseña segura |
| A12.3 | Qué es el UAC y cómo funciona |
| A12.4 | El firewall de Windows bloquea un programa |
| A12.5 | Suplantación de identidad y phishing |
| A12.6 | Equipo corporativo: restricciones normales |
| A13.1 | El navegador va lento o se abre solo pestañas |
| A13.2 | No puedo descargar archivos o se bloquean |
| A13.3 | Outlook no recibe correo o "no responde" |
| A13.4 | Un sitio web no se ve bien o no funciona |
| A14.1 | El teclado o el ratón no responden |
| A14.2 | El segundo monitor no se detecta o se apaga |
| A14.3 | Auriculares/altavoces USB o jack no funcionan |
| A14.4 | USB se desconecta/conecta constantemente |
| A15.1 | Cómo obtengo la información de mi equipo para soporte |
| A15.2 | Cómo creo un USB de instalación/reparación de Windows |
| A15.3 | Cómo hago una captura de pantalla |
| A15.4 | Cómo sé qué cambió recientemente en mi equipo |
| A16.1 | Rutina mensual de mantenimiento (checklist) |
| A16.2 | Cómo evito que Windows se llene de basura |
| A16.3 | Buenas prácticas de seguridad para usuarios básicos |

## Parte B — Nivel Intermedio

| ID | Pregunta |
|---|---|
| B1.1 | Diagnóstico de red de forma sistemática (por capas) |
| B1.2 | Reinicio completo de la pila de red de Windows |
| B1.3 | Adaptador de red con icono de advertencia o desaparecido |
| B1.4 | Configurar IP estática, DNS y sufijo de dominio |
| B1.5 | Firewall avanzado: crear una regla |
| B1.6 | Wi-Fi se desconecta o tiene mala señal |
| B1.7 | Compartir Internet desde Windows (conexión compartida) |
| B1.8 | Pruebas con `Test-NetConnection` y `netsh` |
| B2.1 | SCM: servicio que no arranca (error 1068) |
| B2.2 | Servicios que debes saber gestionar (tabla) |
| B2.3 | Servicio en bucle de fallo / reinicio constante |
| B2.4 | Cómo deshabilitar servicios con seguridad |
| B3.1 | Cómo identificar el cuello de botella real |
| B3.2 | Programa con fuga de memoria |
| B3.3 | Administrador de tareas no responde o no muestra procesos |
| B3.4 | Optimización de rendimiento en SSD |
| B3.5 | Configurar y monitorear el pagefile |
| B4.1 | Diagnóstico avanzado de Windows Update |
| B4.2 | Cómo aplicar un paquete KB manualmente |
| B4.3 | Pausar, aplazar y aprobar actualizaciones |
| B4.4 | Errores de "requisitos de actualización" |
| B4.5 | Purgar el almacén de componentes de forma segura |
| B5.1 | Diagnosticar "Acceso denegado" en archivos/carpetas |
| B5.2 | UAC y cuentas de administrador (nivel técnico) |
| B5.3 | Cambiar el dueño (propietario) masivamente |
| B5.4 | Cuentas Microsoft vs locales vs de dominio |
| B6.1 | Programa que falla solo al iniciar Windows (autostart) |
| B6.2 | Aplicaciones UWP/Store que no se inician (errores) |
| B6.3 | Ejecutar un programa en modo de compatibilidad |
| B6.4 | Cómo aislar un problema de aplicación (método) |
| B7.1 | Administración de discos: crear, extender, reducir |
| B7.2 | Disco "Sin inicializar" o "Desconocido" |
| B7.3 | CHKDSK: cuándo sí y cuándo no |
| B8.1 | Copia con WBAdmin (imagen completa) |
| B8.2 | BitLocker: activar, desactivar y recuperar |
| B8.3 | Suspender BitLocker antes de actualizar firmware |
| B8.4 | Respaldar certificados, llaves y datos importantes |
| B9.1 | Flujo completo de reparación (DISM + SFC) |
| B9.2 | Reparación de Winsock y pila de componentes de red |
| B9.3 | Restauración del sistema falla o no hay puntos |
| B9.4 | Restablecer Windows vs instalación limpia |
| B10.1 | Códigos de error del Administrador de dispositivos |
| B10.2 | Cómo instalar un controlador correcto |
| B10.3 | Filtrar `UpperFilters`/`LowerFilters` rotos |
| B10.4 | Cómo hacer rollback de un controlador |
| B10.5 | Controladores firmados y Modo de prueba |
| B11.1 | El sonido se corta o tiene chasquidos (latencia DPC) |
| B11.2 | Reproducción de vídeo congelada o artefactos (GPU) |
| B11.3 | Multimonitor con escalado diferente |
| B12.1 | Diagnóstico del spooler de impresión |
| B12.2 | Impresión de red / impresora TCP/IP |
| B13.1 | Conexión a dominio: fallos al unir o credenciales |
| B13.2 | "Recurso de red no disponible" / autenticación fallida |
| B13.3 | Unirse a Azure AD / Entra ID |
| B13.4 | VPN corporativa con errores específicos (tabla) |
| B13.5 | Proxy corporativo y PAC |
| B14.1 | Cómo trabajar con el registro de forma segura |
| B14.2 | Claves y valores útiles para soporte (tabla) |
| B14.3 | Limpiar entradas de registro huérfanas |
| B15.1 | Comandos de soporte esenciales |
| B15.2 | Ejecución remota y ejecución elevada |
| B15.3 | Reportes automatizados para soporte |
| B15.4 | Script de diagnóstico rápido `soporte_base.ps1` |
| B16.1 | Crear y usar puntos de restauración |
| B16.2 | Errores frecuentes de restauración y solución |
| B16.3 | Recuperación de archivos borrados definitivamente |
| B16.4 | Plan de recuperación ante desastres (checklist) |

## Parte C — Nivel Experto

| ID | Pregunta |
|---|---|
| C1.1 | Configurar el volcado de memoria y localizar los dumps |
| C1.2 | Análisis con WinDbg (símbolos) |
| C1.3 | Códigos de detención (BSOD) y su causa raíz |
| C1.4 | Detener el reinicio automático para capturar la pantalla |
| C1.5 | Verifier para cazar drivers culpables |
| C1.6 | Flujo de triage de BSOD en producción |
| C2.1 | Modelo de permisos NTFS y orden de evaluación |
| C2.2 | Tomar propiedad de carpetas / TrustedInstaller |
| C2.3 | Permisos efectivos y diagnóstico de "trabajó ayer" |
| C2.4 | Auditoría de quién borró/modificó un archivo |
| C3.1 | Políticas de grupo: aplicar, forzar y depurar |
| C3.2 | Registro de políticas administrativas comunes |
| C3.3 | Auditoría y edición segura del registro a escala |
| C4.1 | DISM: operaciones clave del almacén de componentes |
| C4.2 | Montar y editar una imagen WIM/ESD |
| C4.3 | Aplicar una imagen con DISM (deploy manual) |
| C4.4 | Servicing stack y acumulativos encadenados |
| C4.5 | Servicio de preparación de Windows (Sysprep) |
| C4.6 | Administración de características de Windows |
| C5.1 | Contadores de rendimiento críticos (tabla) |
| C5.2 | Captura con WPR y análisis con WPA |
| C5.3 | Diagnóstico de arranque lento con WPR Boot |
| C5.4 | Detección de fugas de memoria y handle leaks |
| C5.5 | Latencia y priorización de procesos |
| C5.6 | Energía y throttling térmico |
| C6.1 | Diagnóstico DNS avanzado y limpieza de caché |
| C6.2 | Reset avanzado de la pila TCP/IP |
| C6.3 | Captura de tráfico con pktmon y netsh trace |
| C6.4 | Offload, RSS y jumbo frames en adaptadores |
| C6.5 | SMB multichannel y diagnóstico de shares |
| C6.6 | Wi-Fi corporativo: 802.1X, EAP y autenticación |
| C7.1 | Dependencias y orden de arranque de servicios |
| C7.2 | Servicio que falla por cuenta de servicio |
| C7.3 | Construir y depurar un servicio propio |
| C7.4 | Servicios de diagnóstico y telemetría |
| C8.1 | Flujo de instalación limpia profesional |
| C8.2 | Configuración de BIOS/UEFI relevante |
| C8.3 | Clonado y migración de HDD a SSD |
| C8.4 | Desactivar el "Arranque rápido" |
| C9.1 | Diagnóstico de replicación de AD |
| C9.2 | GPO: OU, bloquear herencia y prioridad |
| C9.3 | Cuentas bloqueadas, Kerberos y tickets |
| C9.4 | Perfiles móviles y redirección de carpetas |
| C10.1 | Microsoft Defender: exclusiones y diagnóstico |
| C10.2 | Firewall avanzado con PowerShell |
| C10.3 | AppLocker: reglas de aplicación |
| C10.4 | WDAC / Code Integrity |
| C10.5 | Windows LAPS |
| C10.6 | Protección contra ransomware y carpetas controladas |
| C10.7 | Responder a un incidente de seguridad (checklist) |
| C11.1 | Habilitar Hyper-V y diagnosticar fallos |
| C11.2 | WSL2: instalación, diagnóstico y red |
| C11.3 | Contenedores y Docker en Windows |
| C11.4 | Rendimiento de VMs y Host |
| C12.1 | Consultas avanzadas de eventos (PowerShell) |
| C12.2 | Logs y IDs de eventos clave (tabla) |
| C12.3 | Colectores de eventos y alertas |
| C12.4 | Diagnóstico de un problema "sin errores en logs" |
| C13.1 | Manejo de errores, transcripciones y logging |
| C13.2 | Script remoto, despliegue y ejecución masiva |
| C13.3 | Monitoreo proactivo con PowerShell |
| C13.4 | Módulos útiles para soporte |
| C14.1 | Configurar y diagnosticar WinRM |
| C14.2 | SSH en Windows |
| C14.3 | Remote Desktop: diagnóstico de fallos |
| C14.4 | Sysinternals y herramientas esenciales |
| C15.1 | Perfiles dañados en dominio |
| C15.2 | FSLogix en entornos RDS/W365/AVD |
| C15.3 | Outlook: OST/PST corruptos, caché y reparación |
| C15.4 | OneDrive: sincronización detenida o bucles |
| C16.1 | Comparativa de sistemas de archivos |
| C16.2 | VHD/VHDX: crear, montar y compactar |
| C16.3 | Recuperación de datos y volumen dañado |
| C16.4 | Chkdsk en profundidad y estados de volumen |
| C16.5 | RAID, discos dinámicos y Storage Spaces |
| C17.1 | Configurar un cliente Windows para WSUS |
| C17.2 | Depurar el servidor WSUS |
| C17.3 | Windows Update for Business, anillos y pausas |
| C17.4 | Reporte de cumplimiento de parches |
| C18.1 | Depurar una aplicación que falla (user-mode) |
| C18.2 | WOW64, redirección y virtualización de registry |
| C18.3 | Inestabilidad y errores 0xc0000005 |
| C18.4 | Automatizar la detección de regresiones tras cambios |

---

# APÉNDICE 2 — Glosario de términos y sinónimos (para recuperación)

> Cada entrada mapea **términos/sinónimos frecuentes del usuario → sección de respuesta**. Úsalo para ampliar la consulta de búsqueda (*query expansion*) cuando el usuario use lenguaje coloquial.

| Término / sinónimo del usuario | Ir a |
|---|---|
| no prende, no enciende, muerto, negra, sin imagen, no da video | A1.1 |
| tarda en prender, lento al arrancar, inicio lento, boot lento | A1.2, C5.3 |
| bucle de reinicio, reinicio infinito, preparing windows | A1.3 |
| modo seguro, safe mode, arranque mínimo | A1.4 |
| no arranca, no inicia windows, boot error, 0xc000000f | A1.5 |
| olvidé la contraseña, no recuerdo clave, clave bloqueada | A1.6, A1.8 |
| pin no funciona, huella, windows hello, rostro | A1.7 |
| pantalla azul, bsod, pantallazo azul, crash, error fatal | A1.9, C1.1–C1.6 |
| batería, no carga, cargador, autonomía, powercfg | A1.10, C5.6 |
| disco al 100%, 100% disco, system inactiv, disco saturado | A2.1, B3.1 |
| falta memoria, ram al 100%, sin memoria, pagefile | A2.2, B3.5 |
| se congela, se traba, tirones, lag, lento | A2.3, B3.1 |
| ventilador, calor, ruido, temperatura, fan | A2.4, C5.6 |
| no hay internet, sin conexión, no conecta, offline | A3.1, B1.1 |
| wifi, red inalámbrica, no ve redes, señal débil | A3.2, B1.6 |
| dns, no carga páginas, nombres no resuelven, internet parcial | A3.3, C6.1 |
| velocidad lenta, baja velocidad, mbps, velocidad internet | A3.4 |
| red local, compartir carpetas, no veo equipos, smb, workgroup | A3.5, C6.5 |
| vpn, l2tp, sstp, ikev2, pptp, no conecta vpn | A3.6, B13.4 |
| certificado, ssl, tls, conexión no privada, https | A3.7 |
| usb no funciona, puerto usb, hub, adaptador externo | A3.8, A14.4 |
| windows update, actualización, parche, kb, update falla | A4.1, B4.1 |
| update trabado, buscando actualizaciones | A4.2 |
| actualización dañó, revertir update, desinstalar kb | A4.3 |
| posponer update, pausar actualizaciones, aplazar | A4.4, B4.3, C17.3 |
| requisitos windows 11, tpm 2.0, secure boot, elegibilidad | A4.5, C8.2 |
| borré un archivo, recuperar archivo, papelera, undelete | A5.1, B16.3 |
| explorador no responde, file explorer crash, se cierra | A5.2 |
| acceso denegado, permisos, no puedo renombrar | A5.3, B5.1, C2.1 |
| abrir con, programa equivocado, asociar archivo, extensión | A5.4, A5.5 |
| no cabe en el destino, fat32, 4gb, exfat, ntfs | A5.6 |
| impresora no imprime, cola, spooler, error de impresión | A6.1, B12.1 |
| escáner, escanear, wia, no detecta escáner | A6.3 |
| no hay sonido, audio, altavoces, sin audio | A7.1 |
| micrófono, micro, no me oyen, audición en llamadas | A7.2 |
| resolución, pantalla borrosa, escala, dpi, monitor | A7.3, B11.3 |
| bluetooth, no conecta auriculares, dispositivo inalámbrico | A7.4 |
| notificaciones, avisos, toasts, no molestar | A7.5 |
| programa no responde, hang, se queda colgado, finalizar tarea | A8.1 |
| no instala, error de instalación, .net, visual c++, msi | A8.2 |
| desinstalar, quitar programa, borrar aplicación | A8.3 |
| microsoft store, tienda, error 0x80073d02 | A8.4 |
| menú inicio no abre, calculadora, configuración, app uwp | A8.5, B6.2 |
| cpu alta, consumo de cpu, proceso consuming | A8.6, B3.1 |
| crear usuario, cuenta nueva, usuario local | A9.1 |
| cambiar nombre de usuario o de equipo | A9.2 |
| cuenta administrator oculta, activar admin | A9.3 |
| sin contraseña, auto login, quitar clave | A9.4 |
| malware, virus, adware, fondo cambió, publicidad | A9.5, A12.1 |
| perfil dañado, perfil temporal, profile corrupt | A9.6, C15.1 |
| disco lleno, sin espacio, liberar espacio, cleanmgr | A10.1, A10.4 |
| salud del disco, smart, chkdsk, disco muriendo | A10.3, C16.4 |
| backup, copia de seguridad, respaldo, historial de archivos | A11.1, B8.1 |
| restaurar imagen, recuperación, disaster recovery | A11.2, B16.4 |
| antivirus, defender, escaneo, quarantena | A12.1, C10.1 |
| contraseña segura, 2fa, mfa, doble factor | A12.2 |
| uac, control de cuentas, permisos de administrador | A12.3, B5.2 |
| firewall bloquea, permitir aplicación | A12.4, C10.2 |
| phishing, suplantación, correo sospechoso | A12.5 |
| navegador lento, chrome lento, edge lento, extensiones | A13.1 |
| outlook no recibe, correo, pst, ost, 0x8004010f | A13.3, C15.3 |
| teclado no responde, ratón, mouse, periféricos | A14.1 |
| segundo monitor, pantalla extra, no detecta monitor | A14.2 |
| auriculares, jack, splitter, audio externo | A14.3 |
| msinfo32, winver, info del equipo, para soporte | A15.1 |
| usb de instalación, medio de creación, bootable | A15.2 |
| captura de pantalla, screenshot, win+shift+s | A15.3 |
| qué cambió, inventario de cambios | A15.4 |
| mantenimiento, checklist, rutina | A16.1–A16.3 |
| diagnóstico de red, capas, ping, tracert, ipconfig | B1.1, B1.8 |
| winsock reset, tcpip reset, reiniciar pila de red | B1.2, B9.2 |
| código 28/10/56, adaptador de red desaparece | B1.3 |
| ip estática, gateway, dns estático, sufijo dns | B1.4 |
| regla de firewall, puerto abierto, wf.msc | B1.5, C10.2 |
| 1068, servicio no inicia, dependencias de servicio | B2.1, C7.1 |
| servicios de windows, qué servicio deshabilitar | B2.2, B2.4, C7.4 |
| cuello de botella, perfmon, resmon, contadores | B3.1, C5.1 |
| fuga de memoria, memory leak, handle leak | B3.2, C5.4 |
| ssd, trim, desfragmentar, optimizar unidades | B3.4 |
| kb manual, catálogo de microsoft update, .msu | B4.2 |
| almacén de componentes, component store, startcomponentcleanup | B4.5, C4.1 |
| icacls, takeown, ntfs, dacL, herencia | B5.1, C2.1 |
| arranque limpio, clean boot, msconfig | B6.1 |
| modo de compatibilidad, compatibilidad de programas | B6.3 |
| partición, diskmgmt, extender volumen, reducir volumen | B7.1 |
| disco sin inicializar, disco desconocido, gpt, mbr | B7.2 |
| chkdsk, sectores malos, volumen sucio | B7.3, C16.4 |
| wbadmin, imagen del sistema, backup completo | B8.1 |
| bitlocker, clave de recuperación, cifrado, tpm | B8.2, B8.3 |
| sfc, scannow, dism, restorehealth, archivos del sistema | B9.1, C4.1 |
| error 0x80070091, puntos de restauración no aparecen | B9.3, B16.2 |
| restablecer windows, reset, quitar todo, conservar mis archivos | B9.4, C8.1 |
| código de error dispositivo, administrador de dispositivos | B10.1 |
| controlador, driver, rollback, pnputil | B10.2, B10.4 |
| upperfilters, lowerfilters, código 19/31/39, cd desaparece | B10.3 |
| testsigning, driver sin firma, código 52 | B10.5 |
| audio se corta, chasquidos, dpc latency, sample rate | B11.1 |
| artefactos de video, gpu, tdr, driver de video | B11.2 |
| impresión tcp/ip, puerto 9100, lpd, impresora de red | B12.2 |
| unirse al dominio, domain join, error de dominio | B13.1 |
| recurso de red no disponible, 0x80070035, klist | B13.2 |
| azure ad, entra id, cuenta de trabajo o escuela, dsregcmd | B13.3 |
| errores vpn 789 809 691 619, proxy pac | B13.4, B13.5 |
| regedit, registro de windows, claves de registro | B14.1–B14.3, C3.3 |
| powershell soporte, get-winevent, scripts | B15.1–B15.4, C13 |
| checkpoint-computer, restore-computer, vss, sombras | B16.1–B16.2 |
| winbg, minidump, memory.dmp, !analyze -v | C1.1–C1.2 |
| trustedinstaller, propietario, takeown de sistema | C2.2 |
| auditpol, 4663, quién borró el archivo | C2.4, C12.2 |
| gpresult, gpupdate, gpo, rsop, política de grupo | C3.1, C9.2 |
| montar wim, editar imagen, sysprep, features on demand | C4.2–C4.6 |
| wpr, wpa, etw, traza, rendimiento avanzado | C5.2–C5.3 |
| pktmon, netsh trace, captura de paquetes, pcap | C6.3 |
| 802.1x, eap, certificado de cliente wifi | C6.6 |
| sc create, timeout 1053, gMSA, cuenta de servicio | C7.2–C7.3 |
| bios uefi, secure boot, ahci, clean install | C8.1–C8.2 |
| clonar disco, migrar hdd a ssd, macrium | C8.3 |
| repadmin, dcdiag, replicación de ad, dc | C9.1 |
| klist, spn, kerberos, cuenta bloqueada | C9.3 |
| exclusiones de defender, ransomware, controlled folder access | C10.1, C10.6 |
| applocker, wdac, laps, sipolicy | C10.3–C10.5 |
| hyper-v, vm, vhdx | C11.1, C11.4, C16.2 |
| wsl, wsl2, docker, contenedores | C11.2–C11.3 |
| wevtutil, get-winevent, event id, registro de eventos | C12.1–C12.3 |
| winrm, psremoting, invoke-command, ssh, rdp | C14.1–C14.3 |
| sysinternals, procmon, autoruns, tcpview, procdump | C14.4 |
| fslogix, perfil roaming, avd, rds, w365 | C15.1–C15.2 |
| onedrive no sincroniza, archivos bajo demanda | C15.4 |
| refs, exfat, storage spaces, raid, vhd | C16.1–C16.5 |
| wsus, parches, cumplimiento, anillos de implementación | C17.1–C17.4 |
| 0xc0000005, faulting module, depurar aplicación, verifier | C18.1–C18.3 |

---

# APÉNDICE 3 — Códigos de error más buscados

| Código / mensaje | Nivel | Sección |
|---|---|---|
| `0x80070002`, `0x80070003` | Básico/Intermedio | A4.1, B4.4 |
| `0x80073712` | Intermedio | B4.4, B9.1 |
| `0x800f081f` | Experto | C4.4 |
| `0x800f0988` | Intermedio | B4.4 |
| `0x80070422` | Intermedio | B4.4 |
| `0x80073CF3`, `0x80073D02` | Básico | A8.4 |
| `0x803F7000` | Intermedio | B6.2 |
| `0x80070005` | Intermedio | B6.2, B16.2 |
| `0x8007007E` | Intermedio | B6.2 |
| `0x80070091` | Intermedio | B9.3, B16.2 |
| `0x8007001C` / `0x8007025d` | Intermedio | B16.2 |
| `0x8004010F`, `0x80040115` | Básico/Experto | A13.3, C15.3 |
| `0x80070035` | Intermedio | B13.2 |
| `0x800700aa`, `0x80508023` | Experto | C10.1 |
| `0x8007019e`, `0x80370102` | Experto | C11.2 |
| `0x800701b1` | Experto | C11.2 |
| `0x8007232b`, `0x8007007e` (Entra) | Intermedio | B13.3 |
| `0x80072EE2` | Experto | C17.2 |
| `0x80070020` | Experto | C10.3, C15.2 |
| `0x80070020` (installer) | Básico | A8.2 |
| Error 1068 / 1053 / 1067 (servicios) | Intermedio/Experto | B2.1, C7.1 |
| Error 789 / 809 / 691 / 619 (VPN) | Intermedio | B13.4 |
| Código 10/19/28/31/39/43/52/56 (dispositivos) | Intermedio | B10.1 |
| `NT_STATUS_ACCESS_DENIED` / `STATUS_HOST_UNREACHABLE` | Experto | C6.5 |
| `KRB_AP_ERR_MODIFIED` / `KDC_ERR_S_PRINCIPAL_UNKNOWN` | Experto | C9.3 |
| BSOD `CRITICAL_PROCESS_DIED` / `WHEA_UNCORRECTABLE_ERROR` / `IRQL_NOT_LESS_OR_EQUAL` | Experto | C1.3 |
| Eventos `41`, `1001`, `6008`, `7000`, `7034`, `2004` | Experto | C12.2 |
| Eventos `4624`, `4625`, `4663`, `1102` | Experto | C12.2, C2.4 |

---

**Fin del manual.**
*Documento autocontenido de 234 preguntas y respuestas distribuidas en 3 niveles, pensado para fragmentación y recuperación en sistemas RAG.*
