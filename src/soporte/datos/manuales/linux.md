---
creado: 2026-11-19
tipo: manual
sistema-operativo: Linux (Ubuntu 22.04/24.04 LTS, Debian 12, Fedora 40+)
idioma: es
---

# Manual de Preguntas y Respuestas: Resolución de Problemas en Linux

**Alcance:** usuarios finales y técnicos de nivel 1/2. Ejemplos con Ubuntu (GNOME); cuando cambia en Fedora/Debian se indica.
**Formato:** cada entrada `### L<bloque>.<n> — <título>` es una pregunta completa con **P:** (cómo lo dice el usuario), **R:** (respuesta), **Pasos:** y **Comandos:**. Los comandos con `sudo` requieren una cuenta con permisos de administrador.

---

## L1. Arranque e inicio de sesión

### L1.1 — El equipo se queda en pantalla negra o en el logo al arrancar

**P:** Prendo el computador con Ubuntu y se queda en negro o en el logo, no llega a la pantalla de inicio de sesión.

**R:** Suele ser el controlador de vídeo, una actualización del kernel incompleta o el disco lleno.
**Pasos:**
1. Espera 2 minutos: el primer arranque tras una actualización puede tardar.
2. Reinicia y mantén `Mayús` (BIOS) o pulsa `Esc` (UEFI) para abrir el menú **GRUB**.
3. Elige **Opciones avanzadas para Ubuntu** y arranca con el **kernel anterior**. Si funciona, el problema es el kernel nuevo o su controlador.
4. Si tampoco arranca, elige el modo **(recovery mode)** → **root** y revisa el espacio en disco (ver L5.1).
5. Con equipos con tarjeta NVIDIA, reinstala el controlador recomendado (ver L6.2).

**Comandos (en recovery mode o terminal):**
```bash
df -h /
journalctl -b -1 -p err --no-pager | tail -n 50   # errores del arranque anterior
sudo apt install --reinstall ubuntu-desktop
```

### L1.2 — Olvidé mi contraseña de Linux

**P:** No recuerdo la contraseña de mi usuario en Ubuntu.

**R:** En un equipo de la institución, la contraseña la restablece la mesa de ayuda: no intentes saltarte la seguridad. En un equipo personal, un administrador puede restablecerla.
**Pasos:**
1. Si el equipo es institucional o está unido a un dominio/LDAP: solicita el restablecimiento a soporte TI (requiere verificar tu identidad).
2. Si otro usuario del equipo es administrador: puede ejecutar `sudo passwd <tu_usuario>`.
3. Si el disco está cifrado (LUKS), sin la frase de cifrado no hay forma de recuperar los datos.

**Advertencia:** cambiar la contraseña de otra persona sin autorización es una acción no permitida.

### L1.3 — Inicio sesión y vuelve a la pantalla de login (bucle)

**P:** Escribo bien la contraseña, la pantalla se pone negra un segundo y vuelvo al inicio de sesión.

**R:** Casi siempre el directorio personal está lleno, tiene permisos incorrectos o el archivo `.Xauthority` pertenece a root.
**Pasos:**
1. En la pantalla de login pulsa `Ctrl+Alt+F3` para abrir una consola de texto e inicia sesión.
2. Revisa el espacio libre y los permisos del directorio personal.
3. Corrige el dueño de `.Xauthority` y vuelve con `Ctrl+Alt+F1` (o F2).

**Comandos:**
```bash
df -h ~
ls -la ~ | grep -E "Xauthority|ICEauthority"
sudo chown $USER:$USER ~/.Xauthority
```

## L2. Red e Internet

### L2.1 — No tengo conexión a Internet en Linux

**P:** El computador con Ubuntu no navega, el ícono de red tiene un signo de pregunta.

**R:** Comprueba en orden: enlace físico/Wi-Fi, dirección IP, puerta de enlace y DNS.
**Pasos:**
1. Activa y desactiva la red desde el menú superior derecho (o el modo avión).
2. Comprueba si tienes IP y si respondes a la puerta de enlace.
3. Si haces `ping 8.8.8.8` y responde, pero no abren las páginas, es DNS (ver L2.3).
4. Reinicia NetworkManager.

**Comandos:**
```bash
ip -br addr
ip route | grep default
ping -c 3 8.8.8.8
sudo systemctl restart NetworkManager
```

### L2.2 — El Wi-Fi no aparece o no conecta en Linux

**P:** No me aparece la lista de redes Wi-Fi o se desconecta a cada rato.

**R:** Puede faltar el controlador (firmware) de la tarjeta, estar bloqueada por hardware o por `rfkill`.
**Pasos:**
1. Revisa que el Wi-Fi no esté bloqueado (tecla de función o modo avión).
2. Comprueba el bloqueo con `rfkill` y desbloquéalo.
3. Identifica la tarjeta y, en Ubuntu, abre **Software y actualizaciones → Controladores adicionales**.
4. Olvida la red y vuelve a conectarte si cambió la contraseña.

**Comandos:**
```bash
rfkill list
sudo rfkill unblock wifi
lspci -nnk | grep -iA3 net
nmcli device wifi list
```

### L2.3 — Hay conexión pero las páginas no cargan (DNS)

**P:** Tengo IP y el ping a una IP funciona, pero el navegador dice que no encuentra el sitio.

**R:** El servidor DNS no responde o está mal configurado.
**Pasos:**
1. Prueba la resolución de nombres.
2. Limpia la caché DNS de systemd-resolved.
3. Si persiste, configura DNS manuales en **Configuración → Red → (engranaje) → IPv4 → DNS** (por ejemplo 1.1.1.1, 8.8.8.8) o usa los que indique la institución.

**Comandos:**
```bash
resolvectl status
resolvectl query uc.cl
sudo resolvectl flush-caches
```

### L2.4 — No puedo conectarme a la VPN desde Linux

**P:** La VPN de la institución no conecta en Ubuntu.

**R:** Instala el complemento de NetworkManager del tipo de VPN (OpenVPN, WireGuard, Cisco AnyConnect/OpenConnect) e importa el perfil que entrega soporte TI.
**Pasos:**
1. Instala el plugin correspondiente.
2. **Configuración → Red → VPN → +** → **Importar desde archivo** (perfil `.ovpn` o `.conf`).
3. Si falla, revisa los registros de NetworkManager mientras intentas conectar.

**Comandos:**
```bash
sudo apt install network-manager-openvpn-gnome network-manager-openconnect-gnome
journalctl -u NetworkManager -f
```

## L3. Impresoras

### L3.1 — La impresora no imprime en Linux

**P:** Mando a imprimir desde Ubuntu y no sale nada.

**R:** Linux usa CUPS. Revisa la cola, que la impresora esté habilitada y el controlador.
**Pasos:**
1. **Configuración → Impresoras**: verifica que la impresora no esté en pausa.
2. Abre la cola, cancela trabajos atascados y vuelve a imprimir una página de prueba.
3. Si es de red, agrégala con su IP (protocolo IPP) o usa **controlador sin controlador (IPP Everywhere)**.
4. Reinicia el servicio CUPS.

**Comandos:**
```bash
lpstat -p -d
cancel -a
sudo systemctl restart cups
```
**Interfaz web de CUPS:** http://localhost:631

## L4. Actualizaciones y software

### L4.1 — Error al actualizar con apt ("Could not get lock" o paquetes rotos)

**P:** Al instalar o actualizar sale "Could not get lock /var/lib/dpkg/lock" o "paquetes rotos".

**R:** Otra actualización está en curso (espera) o una instalación quedó a medias.
**Pasos:**
1. Espera unos minutos: puede estar corriendo la actualización automática.
2. Cierra el Centro de software y comprueba procesos de apt.
3. Termina la configuración pendiente y corrige dependencias.
4. No borres los archivos de bloqueo si hay un proceso de apt activo.

**Comandos:**
```bash
ps aux | grep -E "apt|dpkg" | grep -v grep
sudo dpkg --configure -a
sudo apt --fix-broken install
sudo apt update && sudo apt upgrade
```

### L4.2 — Cómo instalar un programa en Linux

**P:** ¿Cómo instalo Zoom, Chrome o un programa que necesito en Ubuntu?

**R:** Usa en orden: el **Centro de aplicaciones** (Ubuntu Software / App Center), el paquete `.deb` oficial del fabricante o Snap/Flatpak. En equipos institucionales puede que necesites permisos de administrador: pídelo a soporte TI.
**Pasos:**
1. Busca el programa en el Centro de aplicaciones.
2. Si el fabricante entrega `.deb` (Zoom, Chrome), descárgalo del sitio oficial e instálalo con apt (resuelve dependencias).
3. Evita scripts de sitios no oficiales.

**Comandos:**
```bash
sudo apt install ./zoom_amd64.deb
snap list
flatpak list
```

### L4.3 — Un programa no responde o se cerró solo en Linux

**P:** Una aplicación se congeló y no puedo cerrarla.

**R:** Ciérrala con el monitor del sistema o desde la terminal.
**Pasos:**
1. Abre **Monitor del sistema** → busca el proceso → **Finalizar** (o **Matar** si no responde).
2. Si se congeló toda la sesión, pulsa `Ctrl+Alt+F3`, inicia sesión y termina el proceso.

**Comandos:**
```bash
pgrep -a firefox
pkill firefox
kill -9 <PID>        # solo si no responde a pkill
```

## L5. Disco y rendimiento

### L5.1 — El disco está lleno en Linux

**P:** Me aparece "poco espacio en disco" o no puedo guardar archivos.

**R:** Identifica qué ocupa espacio antes de borrar. Lo habitual: caché de apt, versiones viejas de snaps, registros del sistema y la papelera.
**Pasos:**
1. Abre **Analizador de uso de disco (Baobab)** o usa `du`.
2. Vacía la papelera y la carpeta Descargas.
3. Limpia caché de paquetes y registros antiguos.

**Comandos:**
```bash
df -h
du -h --max-depth=1 ~ | sort -h | tail
sudo apt autoremove --purge && sudo apt clean
sudo journalctl --vacuum-time=7d
```
**Advertencia:** no borres archivos dentro de `/usr`, `/etc` o `/var/lib` a mano.

### L5.2 — El equipo con Linux está lento

**P:** Ubuntu anda muy lento, se pega al abrir programas.

**R:** Revisa qué consume CPU y memoria, el espacio en disco y si está usando mucha memoria de intercambio (swap).
**Pasos:**
1. Abre **Monitor del sistema** u `htop` y ordena por CPU/memoria.
2. Cierra pestañas del navegador y programas que no uses.
3. Revisa el espacio libre (L5.1) y las aplicaciones de inicio (**Aplicaciones al inicio**).
4. Si usa mucha swap con poca RAM, considera ampliar memoria.

**Comandos:**
```bash
free -h
top -o %MEM
systemd-analyze blame | head
```

## L6. Hardware, pantalla y audio

### L6.1 — No hay sonido en Linux

**P:** No suena nada en Ubuntu, ni videos ni Zoom.

**R:** Revisa la salida seleccionada, el volumen y el servidor de audio (PipeWire/PulseAudio).
**Pasos:**
1. **Configuración → Sonido → Salida**: elige el dispositivo correcto (parlantes, HDMI, audífonos).
2. Revisa que no esté silenciado con `alsamixer` (tecla `M` activa/desactiva el silencio).
3. Reinicia el servicio de audio del usuario.

**Comandos:**
```bash
pactl list short sinks
alsamixer
systemctl --user restart pipewire pipewire-pulse wireplumber
```

### L6.2 — La pantalla o el segundo monitor no se detecta (controlador de vídeo)

**P:** Conecto un monitor por HDMI y no lo detecta, o la resolución está mal.

**R:** Revisa la configuración de pantallas y el controlador de vídeo.
**Pasos:**
1. **Configuración → Pantallas**: pulsa **Detectar** y elige resolución.
2. Con NVIDIA, instala el controlador recomendado desde **Controladores adicionales**.
3. Prueba otro cable o puerto.

**Comandos:**
```bash
xrandr --query        # en sesión X11
ubuntu-drivers devices
sudo ubuntu-drivers install
```

### L6.3 — El micrófono o la cámara no funcionan en videollamadas (Linux)

**P:** En Zoom o Teams desde Linux no me escuchan o no se ve mi cámara.

**R:** Revisa que el dispositivo exista, que la aplicación tenga permiso (Snap/Flatpak) y que esté elegido en la app.
**Pasos:**
1. **Configuración → Sonido → Entrada**: elige el micrófono y habla para ver el nivel.
2. Comprueba la cámara con la aplicación **Cheese**.
3. Si la app es Snap/Flatpak, revisa sus permisos (Configuración → Aplicaciones).
4. Dentro de Zoom/Teams elige el dispositivo correcto en Audio/Vídeo.

**Comandos:**
```bash
arecord -l
ls /dev/video*
snap connections zoom-client
```

### L6.4 — Bluetooth no conecta en Linux

**P:** No puedo emparejar mis audífonos o mouse Bluetooth.

**R:** Comprueba que el adaptador esté activo y no bloqueado, y reintenta el emparejamiento.
**Pasos:**
1. Activa Bluetooth en el menú superior y en **Configuración → Bluetooth**.
2. Quita el dispositivo, ponlo en modo emparejamiento y agrégalo de nuevo.

**Comandos:**
```bash
rfkill unblock bluetooth
sudo systemctl restart bluetooth
bluetoothctl devices
```

## L7. Archivos, permisos y respaldo

### L7.1 — "Permiso denegado" al abrir o guardar un archivo en Linux

**P:** Me sale "Permission denied" al guardar o abrir un archivo.

**R:** El archivo pertenece a otro usuario o no tiene permisos de escritura. No uses `sudo` para abrir tus documentos ni `chmod 777`.
**Pasos:**
1. Revisa dueño y permisos.
2. Si es tuyo pero quedó como root (por usar sudo), recupera la propiedad.
3. Si está en una carpeta compartida de otra persona, pídele acceso.

**Comandos:**
```bash
ls -l archivo.txt
sudo chown $USER:$USER archivo.txt
chmod u+rw archivo.txt
```

### L7.2 — Recuperar un archivo borrado en Linux

**P:** Borré un archivo por error en Ubuntu.

**R:** Si lo borraste desde el explorador, está en la **Papelera**. Si usaste `rm` en la terminal, no pasa por la papelera: solo se recupera desde un respaldo.
**Pasos:**
1. Abre **Archivos → Papelera** → clic derecho → **Restaurar**.
2. Si estaba en OneDrive/Google Drive, revisa la papelera de la nube.
3. Si tienes **Copias de seguridad (Déjà Dup)**, usa **Restaurar**.
4. Deja de escribir en el disco y contacta a soporte si el archivo es crítico.

### L7.3 — Cómo hacer una copia de seguridad en Linux

**P:** ¿Cómo respaldo mis documentos en Ubuntu?

**R:** Usa **Copias de seguridad (Déjà Dup)** hacia un disco externo o la nube, o sincroniza con el almacenamiento institucional.
**Pasos:**
1. Abre **Copias de seguridad** → **Carpetas a guardar** (Carpeta personal) → **Ubicación** (disco externo o carpeta de red).
2. Activa **Copias automáticas**.
3. Prueba una restauración de un archivo.

**Comandos:**
```bash
rsync -avh --progress ~/Documentos /media/$USER/DiscoExterno/respaldo/
```

## L8. Seguridad

### L8.1 — Sospecho que mi equipo Linux está comprometido

**P:** Veo procesos raros, mi contraseña cambió o recibí avisos de inicios de sesión que no hice.

**R:** Es un incidente de seguridad: desconecta el equipo de la red y avisa de inmediato a soporte TI. No borres nada (sirve para la investigación).
**Pasos:**
1. Desconecta el cable de red o el Wi-Fi.
2. Desde otro equipo, cambia las contraseñas de tus cuentas institucionales.
3. Informa a soporte TI la hora y lo que observaste.

**Comandos (solo observar, sin modificar):**
```bash
last -n 20
who
ss -tupn
```
