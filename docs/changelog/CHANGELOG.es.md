# Registro de cambios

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
