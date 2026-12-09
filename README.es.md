[English](README.md) · [Русский](README.ru.md) · **Español** · [Português](README.pt.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

Un cliente BitTorrent sencillo para Windows 10/11 (x64), hecho con Python, libtorrent y PySide6. El programa habla 11 idiomas. No necesita permisos de administrador y solo escribe en `%APPDATA%\SparrowTorrent\` y en `HKCU`.

Autor: Fazilbek (Fazilbek-dev).

**Sobre el nombre.** Antes de la versión 0.4.0 el programa se llamaba “Vorobey” (“gorrión” en ruso), y antes de la 0.4.1 su archivo se llamaba `TorrentClient.exe` y sus carpetas, `TorrentClient`. Al actualizar, el programa pasa solo a la carpeta nueva y se conservan tus descargas y tu configuración. Solo el instalador se sigue llamando `TorrentClient-Setup-<versión>.exe`: las versiones anteriores encuentran la actualización por ese nombre.

Qué cambió en cada versión: [registro de cambios](docs/changelog/CHANGELOG.es.md).

## Instalación

1. Descarga `TorrentClient-Setup-<versión>.exe` de la página de [versiones](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) y ejecútalo.
2. Si Windows muestra “Windows protegió su PC”, haz clic en “Más información” y luego en “Ejecutar de todas formas”. Pasa porque el instalador no tiene firma digital.
3. El programa se instala en `%LOCALAPPDATA%\Programs\Sparrow Torrent`. En el asistente puedes dejar marcada la casilla “Abrir archivos .torrent y enlaces magnet con este programa” y crear un acceso directo en el escritorio.

El instalador habla el idioma de Windows: inglés, ruso, español, portugués de Brasil, francés, alemán, turco, ucraniano o japonés. Con otros idiomas de Windows aparece en inglés.

**Desinstalación.** “Configuración” de Windows → “Aplicaciones” → “Sparrow Torrent” → “Desinstalar”. Si el programa está abierto, te pedirá cerrarlo. El desinstalador pregunta si borrar la configuración y la lista de descargas. Los archivos descargados nunca se borran, respondas lo que respondas.

## Actualización

- En el programa: botón del engranaje → “Buscar actualizaciones…”. Si hay una versión nueva, el programa muestra una ventana con las novedades. “Actualizar ahora” descarga el instalador, comprueba la firma de la versión y la suma de comprobación del instalador, instala la nueva versión sin preguntas y vuelve a abrir el programa. Las descargas y la configuración se conservan.
- Para buscar automáticamente, activa “Buscar actualizaciones automáticamente” en “Configuración → General”. Viene desactivado. Si lo activas, la primera búsqueda es un minuto después de abrir el programa y luego una vez al día.
- El programa se conecta a GitHub (`github.com` y `*.githubusercontent.com`, adonde se redirigen las descargas; no se usa la API de GitHub) solo cuando pulsas ese botón o con la casilla activada. Antes de preguntarte, solo descarga el manifiesto, la firma y la lista de cambios de los archivos de la versión (unos pocos KB). El instalador no se descarga ni se instala sin tu permiso.
- Las novedades se muestran en el idioma del programa (desde la 0.4.0; la versión 0.3.x las muestra en ruso).
- La versión 0.1.0 no sabe actualizarse sola: una vez, ejecuta a mano el nuevo instalador encima de la versión antigua (si el programa está abierto, el instalador te ofrecerá cerrarlo). Después, las actualizaciones llegan desde el programa.
- La primera vez que instalas, Windows puede mostrar “Windows protegió su PC” (SmartScreen) porque el instalador no está firmado con un certificado de editor. Haz clic en “Más información” y luego en “Ejecutar de todas formas”. Las actualizaciones desde el programa se comprueban con una firma de versión aparte; Windows no marca como “de internet” un archivo que el programa descargó por sí mismo, así que esta ventana normalmente no aparece al actualizar.

## Idioma

Botón del engranaje → “Configuración…” → “Apariencia” → “Idioma”. Hay 11 idiomas, cada uno escrito en su propio idioma, y “Igual que Windows”: el programa usa el idioma de Windows o, si no lo tiene, el inglés. El nuevo idioma se aplica al pulsar “Guardar”, sin reiniciar.

Una instalación nueva empieza con “Igual que Windows”. Si actualizaste desde la 0.3.x, el programa sigue en ruso hasta que elijas otro idioma.

Los números, los tamaños y el tiempo siguen las reglas del idioma: “0,12×” en español, “0.12×” en inglés, “Mo/s” en francés, “10分23秒” en chino y japonés.

## Cómo se usa

**Estados.** Cada tarjeta de torrent dice con palabras sencillas qué está pasando: descargando, compartiendo con otros, en cola, en pausa, comprobando, error. Si un torrent se detuvo, la tarjeta explica por qué y qué hacer.

**Velocidad y tiempo.** La velocidad se muestra en MB/s (bytes) y, al lado, aproximadamente en Mbit/s (bits): los proveedores de internet suelen contar en bits. El tiempo restante incluye los segundos.

**Prioridad del torrent.** La prioridad no acelera nada: decide qué torrents se descargan ahora. Un torrent con prioridad “Alta” ocupa enseguida un puesto de descarga. El más bajo de los que se están descargando pasa a “En cola” y muestra “Seguirá después de ‘…’”. Los torrents en pausa no se ven afectados.

**Prioridad de archivos.** En la pestaña “Archivos” cada archivo tiene “Alta”, “Normal”, “Baja” o “No descargar”. Una casilla sin marcar significa “No descargar”.

**Compartir con amigos.** “Compartir…” en la barra de herramientas: elige un archivo o una carpeta y copia el enlace para un amigo. El torrent no se anuncia en ningún sitio, así que solo recibirá los archivos quien tenga el enlace (ábrelo en Sparrow Torrent). Tu equipo debe ser accesible: el puerto del router se abre por UPnP. Si tu dirección cambia, copia el enlace de nuevo desde el menú del torrent. Quitar un torrent que compartes tú no borra los archivos.

**Suspensión y apagado.** Mientras hay descargas, el equipo no se suspende (puedes desactivarlo en “General”). “Apagar el equipo cuando todo se haya descargado” está en el engranaje y en la bandeja, con una cuenta atrás de 60 segundos y “Cancelar”.

**Categorías.** Las películas, la música, los programas y los libros se descargan cada uno en su carpeta. La aplicación sugiere la categoría en la ventana de añadir según el contenido del torrent; puedes cambiarla ahí o en el menú del torrent (lo descargado se moverá). La lista de categorías está a la izquierda; tus propias categorías y carpetas están en “Configuración → Categorías”.

**Carpeta para lo que aún se descarga.** “Configuración → Categorías → Mientras se descarga, mantener los archivos en una carpeta”: lo no terminado se guarda aparte y lo terminado pasa a la carpeta de la categoría.

**Carpeta vigilada.** “Añadir archivos .torrent desde una carpeta”: pon un .torrent en la carpeta elegida y se añade solo; el archivo se renombra a “.torrent.added”.

**Añadir por enlace.** El botón “Por enlace” acepta un enlace magnet o la dirección de un archivo .torrent (http:// o https://); también puedes arrastrar un enlace desde el navegador. El archivo se descarga por el mismo camino que los torrents (con “Ocultar mi dirección”, a través del proxy o solo a través de la VPN). En los sitios que exigen iniciar sesión, descarga el .torrent en el navegador.

**Traer torrents de qBittorrent y uTorrent.** Menú del engranaje → “Traer desde otro programa…” (en el primer inicio la aplicación lo ofrece sola, una vez). Cierra el programa anterior y marca los torrents: pasan con sus carpetas, la pausa, la selección de archivos y las categorías; los archivos se quedan donde están. De qBittorrent, sin volver a comprobar; de uTorrent, tras comprobar los archivos. En el programa anterior no cambia nada.

**Modo silencioso.** La tortuga de abajo en la ventana activa límites de velocidad silenciosos (por defecto 1 MB/s de descarga y 205 KB/s de subida) para que los torrents no estorben cuando necesitas internet. En “Configuración → Velocidad” puedes fijar tus propios límites y un horario por hora y días de la semana.

**Compartir hasta.** “Configuración → General”: sin límite, hasta compartir tanto como pesa, 24 horas o 7 días, y después pausar (“Compartir terminado”) o quitar de la lista (los archivos se quedan). Un torrent puede tener su propio valor en su menú.

**Ver mientras se descarga.** En el menú del torrent o con clic derecho en un archivo de video en la pestaña “Archivos”. El archivo se descarga en orden; cuando su principio está listo, el botón “Ver” lo abre en tu reproductor. Si la descarga es más lenta que la reproducción, el reproductor esperará.

**Ocultar mi dirección.** “Configuración → Avanzado”: “No ocultar” (por defecto), “A través de VPN” (los torrents funcionan solo a través de la conexión elegida; si desaparece, se ponen en pausa, y cuando vuelve, continúan) o “A través de un proxy SOCKS5” (Windows guarda la contraseña cifrada, hay un botón “Comprobar”). Si el proxy no deja pasar UDP, los torrents sin trackers no encontrarán pares: para la máxima velocidad usa una VPN o “No ocultar”.

**Programas en torrents.** Los programas (`.exe`, `.msi`, `.bat`, accesos directos `.lnk` y similares) dentro de un torrent no se descargan por defecto: sobre la lista de archivos aparece una barra con el botón “Descargarlos también”. Los archivos que se hacen pasar por otra cosa (por ejemplo, `pelicula.mp4.exe`) se muestran en rojo y solo se pueden marcar a mano. Cada archivo descargado recibe la marca “de Internet”, como los de un navegador, así que Windows pregunta antes de ejecutar un programa.

**Subido: 0,12× de lo descargado.** Es cuánto has dado a otros en comparación con lo que descargaste: 0,12× significa que subiste el 12 % de lo descargado. Solo importa en trackers privados que exigen mantener este número alto. En los torrents públicos no influye en nada.

**Carpeta aparte.** Por defecto, cada torrent va a su propia carpeta dentro de la elegida, aunque tenga un solo archivo. Para desactivarlo, desmarca “Poner en una carpeta aparte” en la ventana de añadir (la elección se recuerda) o “Poner cada torrent en su propia carpeta” en “Configuración → General”.

**El espacio libre** se muestra en la ventana de añadir y en la barra de estado.

**Error de carpeta.** En una tarjeta de error, el botón “Elegir otra carpeta” no mueve nada: el torrent empieza a buscar en la carpeta nueva y vuelve a comprobar los archivos.

**Apariencia.** Botón del engranaje → “Configuración…” → “Apariencia”: tema “Oscuro”, “Claro” o “Igual que Windows”, cinco colores de énfasis, texto “Normal” o “Grande” y el idioma. La ventana recuerda su tamaño, su posición y el monitor. En el engranaje también están “Buscar actualizaciones…”, “Acerca de” y “Salir”.

**Borrar archivos.** Al quitar un torrent de la lista puedes borrar también sus archivos descargados: van a la Papelera de reciclaje. Si la unidad no tiene Papelera, el programa vuelve a preguntar y el botón dice “Eliminar definitivamente”.

## Traer descargas de otro cliente

De qBittorrent, uTorrent y BitTorrent lo más fácil es traerlo todo de una vez: menú del engranaje → “Traer desde otro programa…”. De otros programas, a mano:

1. Añade a Sparrow Torrent el mismo archivo `.torrent` o enlace magnet.
2. En la ventana de añadir, elige la carpeta donde ya están los archivos descargados.
3. El programa comprueba esos archivos por sí solo (estado “Comprobando”) y descarga solo lo que falta. Con un enlace magnet, la comprobación empieza cuando llega la información del torrent.

“Comprobar archivos” en el menú del torrent solo hace falta si pusiste los archivos en la carpeta después de añadir el torrent.

## Cómo comprobar que el programa no usa la red más de lo necesario

- La prueba `tests/test_no_network.py` comprueba que el código no tiene importaciones de red prohibidas (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` y otras). Las excepciones son `torrentclient/updater.py`: puede usar `urllib`, `ssl` y `http`, y la prueba comprueba que todas sus direcciones llevan solo a `https://github.com/Fazilbek-dev/SparrowTorrent/`; y `torrentclient/link_fetch.py`: descarga un .torrent solo desde un enlace que tú mismo has pegado o arrastrado (“Por enlace”), por el mismo camino que los torrents.
- El módulo `libtorrent` solo se importa en `torrentclient/engine.py`.
- En el modo “A través de un proxy SOCKS5” la aplicación se conecta al proxy que indicaste para comprobarlo (`torrentclient/proxy_check.py` y `torrentclient/link_fetch.py` son los únicos módulos a los que la prueba permite usar `socket`).
- En el “Monitor de recursos” de Windows, pestaña “Red”, solo deben verse conexiones con pares, trackers, DHT y tu router. La búsqueda de actualizaciones aparece ahí solo después de pulsar “Buscar actualizaciones…” o con la búsqueda automática activada, y solo hacia GitHub. No hay estadísticas.

## Cómo corregir una traducción

Todos los textos de un idioma están en un solo archivo, `torrentclient/i18n/<código>.py`. Los textos en español están en [torrentclient/i18n/es.py](torrentclient/i18n/es.py).

1. Busca el texto en `TEXTS` (las formas que dependen de un número están en `PLURALS`) y cámbialo. Deja tal cual los marcadores como `{name}` y las llaves `{{ }}`.
2. Ejecuta las pruebas: `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. Detectan una clave que falta, un marcador roto o jerga técnica en la pantalla principal.

Si no quieres tocar código, abre una incidencia (issue) en [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) con el texto actual, dónde lo viste y tu corrección.

## Para desarrolladores

Hace falta Python 3.13: libtorrent no tiene compilaciones para 3.14.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Ejecutar desde el código fuente:

```powershell
.venv\Scripts\python -m torrentclient
```

Pruebas:

```powershell
.venv\Scripts\python -m pytest -q
```

Las pruebas se ejecutan sin ventanas: `tests/conftest.py` pone `QT_QPA_PLATFORM=offscreen` por defecto. Para que las capturas en este modo muestren el texto, define `QT_QPA_FONTDIR=C:/Windows/Fonts`. `tools/demo.py` hace capturas de las ventanas.

### Estructura del código

- `torrentclient/i18n/`: traducciones. `__init__.py` guarda el idioma actual y las funciones `t()` (texto por clave) y `tp()` (forma según el número); si a un idioma le falta una clave, se usa el inglés y luego el ruso. Cada `<código>.py` es un idioma: `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (separador decimal, unidades, tiempo) y `FORBIDDEN` (jerga que no debe aparecer en la pantalla principal). `plurals.py` tiene las reglas de plural comunes. El orden de `LANGUAGES` es el orden de la lista en la configuración.
- `torrentclient/ui/`: la interfaz. `theme.py` (temas, colores de énfasis, tamaño del texto), `icons.py` y `icons/` (iconos de línea que se recolorean según el tema), `wording.py` (textos de estados y pistas en palabras sencillas), `formatting.py` (tamaños, velocidad y tiempo en el idioma actual), `qt_translations.py` (botones estándar de Qt en el idioma actual), `torrent_list.py` (modelo, filtro y dibujo de tarjetas), `sidebar.py` (filtros de la izquierda), `status_bar.py` (barra de estado), `window_geometry.py` (tamaño, posición y monitor), `torrent_actions.py` (acciones del menú del torrent), `widgets.py` (widgets comunes).
- Fuera de la interfaz: `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (espacio libre), `torrentclient/updater.py` (actualizaciones). Herramientas: `tools/make_icon.py` (icono), `tools/version_info.py` (propiedades del exe), `tools/release.py` (firma de la versión y notas de cambios).

### Cómo añadir un idioma

1. Copia `torrentclient/i18n/en.py` como `torrentclient/i18n/<código>.py` y tradúcelo: `NAME` (el nombre del idioma en ese idioma), `TEXTS`, `PLURALS` con tantas formas como necesite el idioma, `plural_index`, `NUMBERS` y `FORBIDDEN`.
2. Añade el código a `LANGUAGES` en `torrentclient/i18n/__init__.py`. Si Windows nombra el idioma con un código poco habitual, revisa ahí mismo `resolve_system()`.
3. Pruebas: añade el idioma a `tests/numbers_table.py` (`SPEC`, `PERCENT`, `ETA`) y a `NAMES`, `PLURAL_RULES` y, si se escribe con alfabeto latino, `LATIN_SCRIPT` en `tests/test_i18n_catalogs.py`. Para una escritura sin espacios entre palabras, añádelo a `SUBSTRING_LANGUAGES` en `torrentclient/ui/wording.py`.
4. Si Inno Setup trae un archivo de mensajes para ese idioma (`compiler:Languages\<Name>.isl`), añádelo a `[Languages]` y `[CustomMessages]` en `installer/TorrentClient.iss` y a `INSTALLER_LANGUAGES` en `tests/test_build_files.py`. Si no, el instalador sale en inglés para ese idioma.
5. Escribe `docs/changelog/CHANGELOG.<código>.md` con una sección para la versión actual y `README.<código>.md`, y añade el idioma a la barra de idiomas de cada README (y a `README_BAR` en `tests/test_build_files.py`).
6. Ejecuta todas las pruebas. `build.ps1` incluye todos los diccionarios por sí solo. Los botones estándar de Qt se traducen si PySide6 tiene `qtbase_<código>.qm`; si no, quedan en inglés.

### Compilación

```powershell
powershell -File build.ps1
```

El script crea la carpeta del programa `dist\SparrowTorrent` con PyInstaller (modo `--onedir`) y luego el instalador `dist\TorrentClient-Setup-<versión>.exe` con Inno Setup. La versión se toma de `torrentclient/__init__.py`.

Solo la carpeta del programa, sin instalador:

```powershell
powershell -File build.ps1 -NoInstaller
```

El instalador necesita Inno Setup 6 (solo para compilar; los usuarios no lo necesitan). Instálalo de una de estas formas:

- `choco install innosetup` desde PowerShell abierto como administrador;
- el instalador oficial de jrsoftware.org, opción “Install for me only”.

`build.ps1` busca `ISCC.exe` en `PATH`, en `%LOCALAPPDATA%\Programs\Inno Setup 6`, en `C:\Program Files (x86)\Inno Setup 6` y en `C:\Program Files\Inno Setup 6`.

El icono `torrentclient/ui/icon.ico` se crea a partir de `docs/superpowers/specs/assets/vorobey/icon-source.png` con `.venv\Scripts\python.exe -m tools.make_icon` (tamaños 16, 20, 24, 32, 40, 48, 64, 256). `build.ps1` toma las propiedades de `SparrowTorrent.exe` (descripción y producto “Sparrow Torrent”) de `tools/version_info.py`.

### Publicar una versión nueva

1. Sube `__version__` en `torrentclient/__init__.py`.
2. Añade una sección `## <versión>` con los cambios a `CHANGELOG.md` (en ruso) y la misma sección a cada traducción `docs/changelog/CHANGELOG.<código>.md` (todos los idiomas del programa).
3. Haz commit de todo: la carpeta de trabajo debe quedar limpia.
4. Sube el commit a GitHub: `git push`.
5. Ejecuta:

```powershell
powershell -File build.ps1 -Release
```

El repositorio de GitHub debe ser público: con uno privado, el programa recibe un 404 y a todos les dice “Tienes la última versión”. El script se niega a continuar si el repositorio no es público, si git tiene cambios sin commit, si el commit actual no está en GitHub, si `gh` no tiene sesión iniciada, si la versión `v<versión>` ya existe en GitHub o si a `CHANGELOG.md` o a alguna traducción `docs/changelog/CHANGELOG.<código>.md` le falta la sección de la versión. Después compila el instalador, firma el manifiesto `dist\update.json` (y `dist\update.json.sig`), escribe las notas de cambios `dist\release-notes.md` (en ruso, para la 0.3.x) y `dist\release-notes.<código>.md` en todos los idiomas (el programa muestra el archivo de su idioma), el texto de la página de la versión `dist\release-body.md` (inglés y ruso completos, los demás idiomas en bloques plegados) y pregunta si publicar la versión (y/n). Solo tras `y` llama a `gh release create`. Necesitas GitHub CLI instalado y con sesión iniciada (`gh auth login`) y la clave de versiones.

La primera vez, crea la clave con `.venv\Scripts\python -m tools.release keygen`; su parte pública va en `torrentclient/update_key.py`.

**Haz una copia de seguridad de `%USERPROFILE%\.torrentclient-release\release.key`.** Sin este archivo no se puede publicar una actualización: los programas instalados solo aceptan actualizaciones firmadas con esta clave. Nunca hagas commit de este archivo ni se lo des a nadie.
