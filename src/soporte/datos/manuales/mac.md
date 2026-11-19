---
creado: 2026-11-19
tipo: manual
sistema-operativo: macOS (Ventura 13, Sonoma 14, Sequoia 15 y posteriores)
idioma: es
---

# Manual de Preguntas y Respuestas: Resolución de Problemas en macOS

**Alcance:** usuarios finales y técnicos de nivel 1/2. Los nombres de menús corresponden a macOS 13 o posterior (**Configuración del Sistema**; en versiones antiguas se llamaba **Preferencias del Sistema**).
**Formato:** cada entrada `### M<bloque>.<n> — <título>` es una pregunta completa con **P:**, **R:**, **Pasos:** y, si aplica, **Comandos:** para la app **Terminal**.

---

## M1. Arranque e inicio de sesión

### M1.1 — El Mac no enciende o se queda en pantalla negra

**P:** Aprieto el botón y el Mac no prende, o la pantalla queda negra.

**R:** Descarta energía, pantalla y luego el arranque.
**Pasos:**
1. Conecta el cargador original y espera 10 minutos (batería totalmente descargada).
2. Mantén el botón de encendido 10 segundos para forzar el apagado y vuelve a encender.
3. Sube el brillo (puede estar al mínimo) y prueba un monitor externo.
4. Si aparece el logo y se queda ahí, entra al **modo de recuperación** (ver M1.3).

### M1.2 — Olvidé la contraseña de mi Mac

**P:** No recuerdo la contraseña para entrar a mi Mac.

**R:** Tras tres intentos fallidos, macOS ofrece restablecerla con tu **Apple ID** o con la **clave de recuperación de FileVault**. En un Mac institucional, la restablece soporte TI (no intentes saltarte la seguridad).
**Pasos:**
1. Intenta tres veces y elige **Restablecer con Apple ID** si aparece.
2. Si el equipo es de la institución (administrado por MDM), pide el restablecimiento a soporte TI.
3. Sin contraseña ni clave de recuperación de FileVault, los datos cifrados no se pueden recuperar.

### M1.3 — Cómo entrar al modo de recuperación o modo seguro en Mac

**P:** ¿Cómo inicio el Mac en modo seguro o recuperación para repararlo?

**R:** Depende del procesador. Míralo en  → **Acerca de este Mac** (Chip Apple o Intel).
**Pasos (Apple Silicon M1/M2/M3/M4):**
1. Apaga el Mac. Mantén pulsado el botón de encendido hasta ver **Cargando opciones de arranque**.
2. **Opciones** → Continuar = recuperación. Para **modo seguro**: elige el disco, mantén `Mayús` y pulsa **Continuar en modo seguro**.
**Pasos (Intel):**
1. Recuperación: enciende y mantén `Cmd+R`.
2. Modo seguro: enciende y mantén `Mayús`.
**Notas:** en recuperación puedes usar **Utilidad de Discos → Primera ayuda** o reinstalar macOS sin borrar tus datos.

## M2. Rendimiento

### M2.1 — El Mac está lento o la rueda de colores gira mucho

**P:** Mi Mac anda lento y aparece la rueda de colores (pelota de playa).

**R:** Busca qué proceso consume CPU o memoria, revisa el espacio libre y los ítems de inicio.
**Pasos:**
1. Abre **Monitor de Actividad** (Spotlight: `Cmd+Espacio` → "Monitor de Actividad") y ordena por **% CPU** y **Memoria**. Revisa la **presión de memoria** (si está en rojo, falta RAM).
2. Cierra apps que no uses (`Cmd+Q`) y pestañas del navegador.
3. **Configuración del Sistema → General → Ítems de inicio**: quita lo innecesario.
4. Revisa el espacio en disco (M4.1). Reinicia el Mac al menos una vez por semana.

**Comandos:**
```bash
top -o cpu -n 10
```

### M2.2 — Una aplicación no responde en Mac

**P:** Un programa se congeló y no se cierra.

**R:** Usa **Forzar salida**.
**Pasos:**
1. Pulsa `Cmd+Opción+Esc`, elige la app y **Forzar salida**.
2. Si no aparece, búscala en **Monitor de Actividad** → botón **X** → **Forzar salida**.

**Comandos:**
```bash
killall "Microsoft Teams"
```

## M3. Red e Internet

### M3.1 — El Mac no tiene Internet o el Wi-Fi no conecta

**P:** Mi Mac dice conectado al Wi-Fi pero no navega, o no se conecta.

**R:** Comprueba la red, renueva la dirección IP y, si persiste, olvida la red y vuelve a conectarte.
**Pasos:**
1. Apaga y enciende el Wi-Fi desde el Centro de control.
2. **Configuración del Sistema → Red → Wi-Fi → Detalles → TCP/IP → Renovar concesión DHCP**.
3. **Detalles → Olvidar esta red** y conéctate de nuevo.
4. Mantén `Opción` y haz clic en el ícono Wi-Fi → **Abrir Diagnóstico inalámbrico**.

**Comandos:**
```bash
networksetup -getinfo Wi-Fi
ping -c 3 8.8.8.8
sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder   # limpiar caché DNS
```

### M3.2 — La VPN no conecta en Mac

**P:** No puedo conectarme a la VPN institucional desde el Mac.

**R:** Usa el cliente o perfil que entrega soporte TI y verifica que tenga permisos de extensión de red.
**Pasos:**
1. Reinstala el cliente VPN oficial o el perfil de configuración.
2. **Configuración del Sistema → General → Ítems de inicio y extensiones / Privacidad y seguridad**: permite la extensión de red del cliente VPN.
3. Comprueba que la hora del Mac sea automática (los certificados fallan con hora incorrecta).

## M4. Disco, archivos y respaldo

### M4.1 — El disco del Mac está lleno

**P:** Me sale "Tu disco está casi lleno".

**R:** Revisa qué ocupa espacio con la herramienta de almacenamiento de macOS.
**Pasos:**
1. **Configuración del Sistema → General → Almacenamiento**: revisa las categorías y las recomendaciones (vaciar papelera automáticamente, optimizar).
2. Borra descargas e instaladores `.dmg` antiguos.
3. Si usas iCloud/OneDrive, activa **Optimizar almacenamiento del Mac** / **Archivos a petición**.

**Comandos:**
```bash
df -h /
du -sh ~/Downloads ~/Library/Caches
```
**Advertencia:** no borres carpetas del sistema ni de `~/Library` sin saber qué son.

### M4.2 — Recuperar un archivo borrado en Mac

**P:** Borré un archivo por error en el Mac.

**R:** Revisa la **Papelera** y luego **Time Machine**.
**Pasos:**
1. Abre la **Papelera** del Dock → clic derecho → **Devolver**.
2. Con Time Machine: abre la carpeta donde estaba, entra a **Time Machine** desde la barra de menús, busca la fecha y **Restaurar**.
3. Si el archivo estaba en OneDrive o Google Drive, revisa la papelera de la nube.

### M4.3 — Cómo configurar Time Machine (respaldo)

**P:** ¿Cómo respaldo mi Mac?

**R:** Conecta un disco externo y actívalo como disco de Time Machine.
**Pasos:**
1. **Configuración del Sistema → General → Time Machine → Agregar disco de respaldo**.
2. Elige el disco, activa **Cifrar respaldos** y deja que haga el primer respaldo (puede tardar horas).
3. Verifica la fecha del último respaldo en esa misma pantalla.

### M4.4 — No puedo abrir una app: "no se puede abrir porque es de un desarrollador no identificado"

**P:** macOS no me deja abrir un programa que descargué.

**R:** Gatekeeper bloquea apps sin firma. Solo ábrela si la descargaste del sitio oficial del fabricante. En equipos institucionales, pide la app a soporte TI.
**Pasos:**
1. **Configuración del Sistema → Privacidad y seguridad** → baja hasta el mensaje de la app → **Abrir de todos modos**.
2. No desactives Gatekeeper para todo el sistema.

## M5. Impresoras, pantalla y audio

### M5.1 — La impresora no imprime desde el Mac

**P:** Mando a imprimir y no sale nada desde el Mac.

**R:** Revisa la cola y vuelve a agregar la impresora.
**Pasos:**
1. **Configuración del Sistema → Impresoras y escáneres** → elige la impresora → **Cola de impresión**: elimina trabajos atascados y reanuda.
2. Quita la impresora (botón **−** o clic derecho → **Eliminar**) y agrégala de nuevo (**Agregar impresora**), preferiblemente con **AirPrint** o por IP.
3. Si sigue fallando, clic derecho en la lista → **Restablecer el sistema de impresión** (borra todas las impresoras configuradas).

### M5.2 — No hay sonido o el micrófono no funciona en el Mac

**P:** No escucho nada o en Zoom no me escuchan desde el Mac.

**R:** Revisa la salida/entrada elegida y los permisos de micrófono de la app.
**Pasos:**
1. **Configuración del Sistema → Sonido → Salida/Entrada**: elige el dispositivo correcto y revisa el volumen.
2. **Privacidad y seguridad → Micrófono / Cámara**: activa Zoom, Teams o el navegador.
3. Dentro de la app de videollamada, elige el micrófono y los parlantes correctos.

**Comandos:**
```bash
sudo killall coreaudiod   # reinicia el audio del sistema
```

### M5.3 — El monitor externo no se detecta en el Mac

**P:** Conecto un monitor o proyector y el Mac no lo muestra.

**R:** Revisa el adaptador/cable y la configuración de pantallas. Los MacBook Air con chip M1/M2 solo admiten un monitor externo de forma nativa.
**Pasos:**
1. Prueba otro cable o adaptador USB-C/HDMI.
2. **Configuración del Sistema → Pantallas**: mantén `Opción` para que aparezca **Detectar pantallas**.
3. Elige **Duplicar** o **Extender** según necesites.

## M6. Cuentas y seguridad

### M6.1 — El llavero (Keychain) pide la contraseña a cada rato

**P:** El Mac me pide una y otra vez la contraseña del "llavero de inicio de sesión".

**R:** La contraseña del llavero quedó distinta a la de tu usuario (por ejemplo, tras un cambio de contraseña).
**Pasos:**
1. Escribe tu contraseña anterior cuando lo pida; si la recuerdas, el llavero se actualiza.
2. Si no la recuerdas: **Acceso a Llaveros → Configuración → Restablecer llaveros por omisión** (se pierden las contraseñas guardadas en el llavero).

### M6.2 — Sospecho de un virus o phishing en el Mac

**P:** Me aparecen ventanas raras, el navegador cambió solo o hice clic en un correo sospechoso.

**R:** Si ingresaste tu contraseña en un enlace sospechoso, es un incidente: cambia la contraseña desde otro equipo y avisa a soporte TI.
**Pasos:**
1. Desconecta el Mac de la red si ves actividad extraña.
2. Revisa **Configuración del Sistema → General → Ítems de inicio** y **Privacidad y seguridad → Perfiles** por elementos que no reconozcas.
3. Elimina extensiones del navegador que no instalaste.
4. Informa a soporte TI: no borres los correos sospechosos (sirven para bloquear al remitente).
