# Registro de cambios

## 0.6.4

Los últimos detalles pendientes tras 0.6.1–0.6.3.

- La carpeta vigilada toma un .torrent solo cuando ya se ha copiado por completo, en lugar de marcar como dañado un archivo a medio copiar. Puede ser la misma carpeta que la de tus descargas: un .torrent guardado por el navegador se añade solo, pero uno dentro de tus propias descargas no. Si la carpeta se desconecta, queda constancia en el registro. El ajuste se llama “Añadir archivos .torrent desde una carpeta”.
- Los nombres predeterminados de las categorías siguen al idioma, y sus carpetas ya no cambian: tras cambiar el idioma, “Películas” lleva a la misma carpeta que antes. Las categorías que has renombrado se quedan como están.
- La sugerencia tras un movimiento fallido dice cómo repetirlo en ese caso concreto: con la opción “Mover a la carpeta de destino” del menú o eligiendo la categoría otra vez.
- En la ventana de importación, “Comprobar de nuevo” ya no borra tus casillas marcadas.
- Un torrent iniciado a la fuerza en uTorrent llega en ejecución. Un torrent sin terminar de qBittorrent con gestión automática sabe adónde moverse cuando termine.

## 0.6.3

Pulido tras 0.6.1 y 0.6.2: mensajes claros y pequeñas correcciones.

- Los errores al descargar por enlace o al mover archivos ahora están en el idioma de la aplicación: “el sitio respondió con el error 404”, “el archivo es demasiado grande”, “en la carpeta ya hay archivos con los mismos nombres”, “el disco está lleno” y otros.
- Si falló el traslado de un torrent terminado desde la carpeta temporal, puedes repetirlo: “Mover a la carpeta de destino” en el menú del torrent.
- Un enlace magnet en la carpeta temporal ya no pasa a la carpeta de destino antes de tiempo, sino solo cuando termina de descargarse. Si no se encontró categoría para él, lo terminado va a la carpeta que mostraba la ventana de añadir.
- La ventana de añadir recuerda solo la carpeta que elegiste tú: la carpeta de una categoría ya no se ofrece para “Sin categoría”.
- La ventana de añadir por enlace muestra el nombre del torrent y el sitio en lugar de un nombre de archivo interno.
- La búsqueda de qBittorrent y uTorrent se hace en segundo plano: la ventana no se congela, aunque las carpetas del programa anterior estén en un disco desconectado. El resumen dice con claridad si no se trajo nada nuevo.
- Un torrent traído de uTorrent y pausado o reanudado durante su comprobación ya no se pone en pausa solo.
- Los enlaces magnet de qBittorrent respetan el ajuste “Poner en una carpeta aparte”.

## 0.6.2

Trae tus torrents de otros programas: de qBittorrent y uTorrent de una vez, sin descargar nada otra vez. Y añade un .torrent con solo pegar un enlace a él.

- “Traer desde otro programa…” en el menú del engranaje: el programa encuentra los torrents de qBittorrent, uTorrent y BitTorrent en este equipo y los muestra en una lista con casillas. Los archivos se quedan donde están; las carpetas, la pausa, la selección de archivos y las categorías pasan junto con los torrents. Los torrents de qBittorrent quedan listos al instante, sin volver a comprobar; los de uTorrent, después de comprobar sus archivos.
- Cierra el programa anterior antes de traer los torrents: Sparrow Torrent te lo pide él mismo. En sus datos no se cambia ni se borra nada: quita allí los torrents tú mismo cuando compruebes que todo está en su sitio.
- En el primer inicio Sparrow Torrent pregunta una vez si quieres traer los torrents que ha encontrado. Si dices que no, no vuelve a preguntar; la opción del menú se queda.
- “Compartir hasta…” cuenta desde el momento en que se trae el torrent: los torrents que ya compartieron mucho en el programa anterior no se detienen enseguida.
- El botón “Por enlace” (antes “Enlace magnet”) acepta tanto un enlace magnet como la dirección de un archivo .torrent (http:// o https://). También puedes arrastrar un enlace del navegador a la ventana. El programa descarga solo ese archivo y por el mismo camino que los torrents: con “Ocultar mi dirección”, a través del proxy o solo a través de la VPN.
- Los sitios que exigen iniciar sesión devuelven, al abrirlos por enlace sin sesión, la página de inicio de sesión en lugar del torrent, y el programa lo avisa. Descarga ese .torrent en el navegador y ábrelo con doble clic.

## 0.6.1

Orden en tus archivos: las películas, la música, los programas y los libros se colocan solos en sus carpetas.

- Categorías: “Películas”, “Música”, “Programas”, “Libros” y “Otros”, cada una con su propia carpeta dentro de la carpeta de descargas. En la ventana de añadir, la aplicación sugiere una categoría según el contenido del torrent (según qué archivos ocupan más espacio) y los archivos se descargan directamente en su carpeta. Puedes cambiar la sugerencia o elegir tú mismo una carpeta: entonces el torrent se descargará allí.
- De un enlace magnet aún no se conoce el contenido, así que por defecto está “Decidir automáticamente”: la categoría se elige cuando llegan los datos del torrent.
- Las categorías están a la izquierda, bajo los filtros, con el número de torrents. Puedes cambiar la categoría de un torrent en su menú: los archivos descargados se mueven a la carpeta de la nueva categoría. Si allí ya hay archivos con los mismos nombres, la aplicación no los toca y avisa de que no se pudo mover.
- Tus propias categorías, sus nombres y carpetas están en “Configuración → Categorías”.
- “Mientras se descarga, mantener los archivos en una carpeta”: lo que aún no está descargado se queda en una carpeta aparte, y lo terminado la aplicación lo mueve a la carpeta de la categoría.
- “Añadir archivos .torrent desde una carpeta”: un .torrent nuevo que aparece en la carpeta elegida se añade solo, sin ventana, con la categoría sugerida. El archivo añadido se renombra a “.torrent.added” para que no se añada dos veces.

## 0.6.0

Puedes compartir tus archivos con amigos de modo que solo los reciba quien tenga el enlace. Y el equipo ya no se suspende a mitad de una descarga y puede apagarse solo cuando todo se ha descargado.

- “Compartir…” en la barra de herramientas y en el engranaje: elige un archivo o una carpeta, la aplicación crea un torrent con ellos, empieza a compartir y te da un enlace para un amigo. Ese torrent no se anuncia en ningún sitio: ni en la búsqueda de pares, ni a los trackers, ni en la red doméstica. Por eso solo puede encontrar y descargar los archivos quien tenga el enlace. Tu amigo lo abre en Sparrow Torrent y se conecta directamente contigo.
- Para que tu amigo se conecte, tu equipo debe ser accesible desde internet: normalmente es la redirección de puertos en el router (UPnP), que viene activada por defecto. La ventana “Compartir con amigos” muestra si se pudo abrir el puerto. Si tu proveedor cambia tu dirección, hay que copiar el enlace de nuevo: “Copiar enlace para un amigo” en el menú del torrent. En el modo “A través de un proxy” no se puede compartir.
- Quitar un torrent que compartes tú no borra tus archivos: son los originales.
- “No dejar que el equipo se suspenda mientras haya descargas” en “Configuración → General”, activado por defecto. Compartir y los torrents en pausa no impiden que el equipo se suspenda.
- “Apagar el equipo cuando todo se haya descargado” en el engranaje y en la bandeja. Cuando todo está descargado, aparece una ventana con una cuenta atrás de 60 segundos y el botón “Cancelar”. Los torrents en pausa porque ha desaparecido la VPN retrasan el apagado.
- Si un enlace magnet tiene un solo origen, la aplicación vuelve a conectarse a él a los 10 segundos en lugar de al cabo de un minuto.

## 0.5.2

Los torrents estorban menos: un modo silencioso para cuando necesitas internet, compartir durante el tiempo que decidas, y puedes ver una película sin esperar a que termine de descargarse.

- Modo silencioso: una tortuga abajo en la ventana, junto a las velocidades. Mientras está activado, se aplican los límites silenciosos (por defecto 1 MB/s de descarga y 205 KB/s de subida). En “Configuración → Velocidad” puedes cambiarlos y activar un horario: hora y días de la semana, por ejemplo de lunes a viernes de 9 a 18. Un clic en la tortuga vale hasta el próximo cambio del horario.
- “Compartir hasta…” en “Configuración → General”: sin límite (como antes), hasta compartir tanto como pesa, 24 horas o 7 días. Después el torrent se pone en pausa con “Compartir terminado” o se quita de la lista; los archivos se quedan. Un torrent concreto puede tener su propio valor en su menú. “Reanudar” en un torrent así quita el límite, y “Reanudar todo” no lo toca.
- “Ver mientras se descarga” en el menú del torrent y en la pestaña “Archivos” (clic derecho en un archivo de video). El archivo se descarga en orden, primero el principio y el final. Cuando el principio está listo, la tarjeta muestra “Listo para ver” y el botón “Ver” abre el archivo en tu reproductor. Si la descarga es más lenta que la reproducción, el reproductor se detendrá y esperará.

## 0.5.1

Ahora puedes ocultar tu dirección a otros pares y a los trackers: mediante una VPN o un proxy SOCKS5. Por defecto todo funciona como antes; se activa en “Configuración → Avanzado → Ocultar mi dirección”.

- “A través de VPN”: elige la conexión VPN de la lista de Windows. Los torrents funcionan solo a través de ella. Si la VPN se desconecta, todos los torrents se ponen en pausa y nada sale por fuera de la VPN. Cuando vuelve, continúan exactamente los torrents que estaban en marcha, incluso si se reinició la aplicación. Abajo en la ventana se ve “A través de VPN” o “VPN desconectada: torrents en pausa”.
- “A través de un proxy SOCKS5”: dirección, puerto, usuario y contraseña. Windows guarda la contraseña cifrada. El botón “Comprobar” y la comprobación tras guardar indican si el proxy funciona. Si el proxy no deja pasar UDP, los torrents sin trackers no encontrarán pares: para la máxima velocidad es mejor una VPN.
- Mientras la dirección está oculta, UPnP y la búsqueda de pares en la red doméstica están desactivados: podrían revelar la dirección.
- El “Modo anónimo” no comunica a los pares ni a los trackers el nombre y la versión de la aplicación. No oculta la dirección y viene desactivado.
- Las actualizaciones se siguen comprobando directamente en GitHub.

## 0.5.0

Los programas dentro de los torrents ya no se descargan por sí solos: una “película” falsa no puede colarte en el ordenador un programa dañino.

- Si un torrent contiene programas (`.exe`, `.msi`, `.bat`, accesos directos `.lnk` y otros), no se descargan por defecto. En la ventana de añadir, una barra amarilla sobre la lista de archivos nombra estos archivos y tiene el botón “Descargarlos también”: si quieres un juego o un instalador, basta un clic.
- En un enlace magnet la lista de archivos llega más tarde. Los programas se desmarcan en cuanto llega, y aparece una notificación en la bandeja: haz clic en ella para abrir la pestaña “Archivos” de ese torrent. Un torrent que contiene solo programas se pone en pausa.
- Los archivos que se hacen pasar por otra cosa (`pelicula.mp4.exe`, inversión oculta de letras en el nombre, muchos espacios antes de la extensión) se muestran en rojo. Ni “Descargarlos también” ni la casilla de una carpeta los activan: solo la casilla del propio archivo.
- Cada archivo descargado recibe la misma marca “de Internet” que los archivos de un navegador. Windows pregunta antes de ejecutar un programa, y Word y Excel abren el documento en Vista protegida. En versiones reducidas de Windows sin SmartScreen puede que esta pregunta no aparezca: entonces lo que te protege son las casillas desmarcadas.
- Los torrents que ya estaban en tu lista no cambian.
- “Acerca de”, la lista de aplicaciones de Windows y las propiedades del archivo del programa ahora nombran al autor: Fazilbek (Fazilbek-dev).

## 0.4.1

El archivo del programa ahora se llama `SparrowTorrent.exe`, y la carpeta del programa, “Sparrow Torrent”. La actualización lo traslada todo sola: se conservan tus descargas y tu configuración.

- El programa se instala en la carpeta “Sparrow Torrent”, junto a la antigua carpeta “TorrentClient”, y los archivos de la versión anterior se eliminan de allí. Si elegiste tú una carpeta con otro nombre, el programa se queda en ella.
- En el primer inicio, tus descargas y tu configuración pasan de `%APPDATA%\TorrentClient` a `%APPDATA%\SparrowTorrent`.
- La apertura de archivos .torrent y enlaces magnet y el icono anclado a la barra de tareas pasan al nuevo archivo.
- Windows puede preguntar una vez si permites que `SparrowTorrent.exe` acceda a la red (firewall). Permítelo: así otros pares podrán conectarse contigo.
- El proyecto en GitHub ahora se llama [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent). Los enlaces antiguos siguen funcionando.
- El icono del engranaje queda justo en el centro del botón.

## 0.4.0

El programa ahora se llama Sparrow Torrent (antes, “Vorobey”). Los archivos, las carpetas, `TorrentClient.exe` y el instalador se siguen llamando `TorrentClient`, así que la actualización funciona como siempre y se conservan tus descargas y tu configuración.

- El programa habla 11 idiomas: English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Elige uno en “Configuración → Apariencia → Idioma”; cambia al pulsar “Guardar”, sin reiniciar.
- “Igual que Windows” usa el idioma de Windows o, si el programa no lo tiene, el inglés. Después de actualizar desde la 0.3.x, el programa sigue en ruso hasta que elijas otro idioma.
- Los números, los tamaños, la velocidad y el tiempo siguen las reglas del idioma elegido: por ejemplo, “0,12×” en español y “0.12×” en inglés.
- A partir de la próxima actualización, la ventana “Actualización disponible” muestra las novedades en el idioma del programa.
- El instalador habla el idioma de Windows (9 idiomas; con Windows en uzbeko o chino aparece en inglés). En el menú Inicio y en el escritorio queda un solo acceso directo “Sparrow Torrent”: los antiguos se quitan.
- Si la unidad no tiene Papelera de reciclaje, el botón para borrar archivos ahora dice claramente “Eliminar definitivamente”.

## 0.3.1

- La ventana ya no se queda colgada si la carpeta de descargas está en una unidad de red desconectada: el espacio libre ahora se comprueba en segundo plano.
- Añadir un enlace magnet a una carpeta en una unidad de red tampoco detiene ya la ventana.
- Mientras la ventana está minimizada, la barra inferior no se actualiza sin necesidad. Al restaurar la ventana, muestra al momento los datos al día.

## 0.3.0

El programa ahora se llama “Vorobey” (“gorrión” en ruso). Los archivos, las carpetas, `TorrentClient.exe` y el instalador se siguen llamando `TorrentClient`, así que la actualización desde la 0.2.1 funciona como siempre y se conservan las descargas y la configuración.

- Nombre e icono nuevos.
- Aspecto nuevo: los torrents se muestran como tarjetas, con filtros a la izquierda y una barra de estado abajo. El menú de la ventana se sustituye por un botón con engranaje: “Configuración”, “Buscar actualizaciones”, “Acerca de”, “Salir”.
- Temas “Oscuro”, “Claro” e “Igual que Windows”, cinco colores de acento y tamaño de texto “Normal” o “Grande”. La configuración está dividida en secciones y los cambios de aspecto se ven al momento.
- La ventana recuerda su tamaño, su posición y el monitor.
- Estados claros en lugar de técnicos: qué pasa con el torrent y qué hacer si se ha detenido.
- La velocidad se muestra en MB/s (bytes) y aproximadamente en Mbit/s (bits). El tiempo restante incluye los segundos.
- En lugar de una simple “proporción”, la tarjeta dice “Subido: 0,12× de lo descargado”. Solo importa en trackers privados.
- Prioridad del torrent: “Alta” consigue enseguida un sitio en la descarga, y el más bajo de los que se descargan espera en la cola y muestra “Seguirá después de ‘…’”. Los torrents en pausa no se ven afectados. La prioridad no acelera nada: decide cuáles se descargan ahora.
- Prioridad de los archivos: “Alta”, “Normal”, “Baja”, “No descargar”. Desmarcar un archivo significa “No descargar”.
- Casilla “Poner en una carpeta aparte” en la ventana para añadir (se recuerda) y en “Configuración → General”. Activada por defecto; los torrents de un solo archivo también reciben su carpeta.
- El espacio libre en el disco se muestra en la ventana para añadir y en la barra de estado.
- En la tarjeta de error, el botón “Elegir otra carpeta” no mueve nada: el torrent empieza a buscar en la nueva carpeta y vuelve a comprobar los archivos.

## 0.2.1

- Corregido: la búsqueda de actualizaciones podía decir “sin conexión con GitHub” cuando desde tu dirección (VPN, dirección compartida del proveedor) llegaban demasiadas consultas a la API de GitHub. Ahora el programa lee los datos de la versión directamente de sus archivos, sin la API.

## 0.2.0

- Actualización del programa desde el menú “Ayuda → Buscar actualizaciones”; la búsqueda automática es una casilla en la configuración (desactivada por defecto).

## 0.1.0

- Primera versión.
