[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · [Français](README.fr.md) · **Deutsch** · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

Ein einfacher BitTorrent-Client für Windows 10/11 (x64), geschrieben in Python mit libtorrent und PySide6. Das Programm spricht 11 Sprachen. Es braucht keine Administratorrechte und schreibt nur nach `%APPDATA%\SparrowTorrent\` und in `HKCU`.

Autor: Fazilbek (Fazilbek-dev).

**Zum Namen.** Vor Version 0.4.0 hieß das Programm „Vorobey“ (russisch für „Spatz“), und vor 0.4.1 hieß seine Datei `TorrentClient.exe` und seine Ordner `TorrentClient`. Beim Update zieht das Programm von selbst in den neuen Ordner um, und Ihre Downloads und Einstellungen bleiben erhalten. Nur das Setup heißt weiterhin `TorrentClient-Setup-<Version>.exe`: Ältere Versionen finden das Update an diesem Namen.

Was sich in jeder Version geändert hat: [Änderungsprotokoll](docs/changelog/CHANGELOG.de.md).

## Installation

1. Laden Sie `TorrentClient-Setup-<Version>.exe` von der Seite [Releases](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) herunter und starten Sie es.
2. Wenn Windows „Der Computer wurde durch Windows geschützt“ meldet, klicken Sie auf „Weitere Informationen“ und dann auf „Trotzdem ausführen“. Das passiert, weil das Setup keine digitale Signatur hat.
3. Das Programm wird nach `%LOCALAPPDATA%\Programs\Sparrow Torrent` installiert. Im Assistenten können Sie das Häkchen „.torrent-Dateien und Magnet-Links mit diesem Programm öffnen“ gesetzt lassen und eine Verknüpfung auf dem Desktop anlegen.

Das Setup spricht die Sprache von Windows: Englisch, Russisch, Spanisch, brasilianisches Portugiesisch, Französisch, Deutsch, Türkisch, Ukrainisch oder Japanisch. Bei anderen Windows-Sprachen erscheint es auf Englisch.

**Deinstallieren.** Windows-„Einstellungen“ → „Apps“ → „Sparrow Torrent“ → „Deinstallieren“. Läuft das Programm, werden Sie gebeten, es zu schließen. Die Deinstallation fragt, ob die Einstellungen und die Liste der Downloads gelöscht werden sollen. Heruntergeladene Dateien werden nie gelöscht, egal was Sie antworten.

## Updates

- Im Programm: Zahnrad-Schaltfläche → „Nach Updates suchen…“. Gibt es eine neue Version, zeigt das Programm ein Fenster mit den Neuerungen. „Jetzt aktualisieren“ lädt das Setup herunter, prüft die Signatur der Version und die Prüfsumme des Setups, installiert die neue Version ohne Rückfragen und startet das Programm neu. Downloads und Einstellungen bleiben erhalten.
- Für die automatische Suche setzen Sie das Häkchen „Automatisch nach Updates suchen“ unter „Einstellungen → Allgemein“. Standardmäßig ist es aus. Ist es an, sucht das Programm eine Minute nach dem Start und danach einmal am Tag.
- Das Programm verbindet sich mit GitHub (`github.com` und `*.githubusercontent.com`, wohin Downloads umgeleitet werden; die GitHub-API wird nicht benutzt) nur über diese Schaltfläche oder bei gesetztem Häkchen. Bevor es Sie fragt, lädt es nur das Manifest, die Signatur und die Liste der Änderungen aus den Dateien der Version (einige KB). Das Setup wird ohne Ihre Zustimmung weder heruntergeladen noch installiert.
- Die Neuerungen erscheinen in der Sprache des Programms (ab 0.4.0; Version 0.3.x zeigt sie auf Russisch).
- Version 0.1.0 kann sich nicht selbst aktualisieren: Starten Sie einmal das neue Setup von Hand über der alten Version (läuft das Programm, bietet das Setup an, es zu schließen). Danach kommen die Updates aus dem Programm.
- Bei der ersten Installation kann Windows „Der Computer wurde durch Windows geschützt“ (SmartScreen) zeigen, weil das Setup nicht mit einem Herausgeberzertifikat signiert ist. Klicken Sie auf „Weitere Informationen“ und dann auf „Trotzdem ausführen“. Updates aus dem Programm werden mit einer eigenen Signatur der Version geprüft; eine Datei, die das Programm selbst heruntergeladen hat, markiert Windows nicht als „aus dem Internet“, daher erscheint dieses Fenster beim Update normalerweise nicht.

## Sprache

Zahnrad-Schaltfläche → „Einstellungen…“ → „Darstellung“ → „Sprache“. Es gibt 11 Sprachen, jede in ihrer eigenen Sprache benannt, und „Wie Windows“: Das Programm nimmt die Sprache von Windows oder Englisch, wenn es diese Sprache nicht hat. Die neue Sprache gilt sofort nach „Speichern“, ohne Neustart.

Eine neue Installation beginnt mit „Wie Windows“. Wenn Sie von 0.3.x aktualisiert haben, bleibt das Programm auf Russisch, bis Sie eine andere Sprache wählen.

Zahlen, Größen und Zeiten folgen den Regeln der Sprache: „0,12×“ auf Deutsch, „0.12×“ auf Englisch, „Mo/s“ auf Französisch, „10分23秒“ auf Chinesisch und Japanisch.

## Bedienung

**Zustände.** Jede Torrent-Karte sagt in einfachen Worten, was passiert: lädt herunter, wird mit anderen geteilt, wartet, pausiert, Prüfung, Fehler. Hat ein Torrent angehalten, steht auf der Karte, warum und was zu tun ist.

**Geschwindigkeit und Zeit.** Die Geschwindigkeit wird in MB/s (Bytes) angezeigt und daneben ungefähr in Mbit/s (Bits): Internetanbieter rechnen meist in Bits. Die Restzeit enthält Sekunden.

**Priorität des Torrents.** Die Priorität beschleunigt nichts, sie entscheidet, welche Torrents gerade laden. Ein Torrent mit Priorität „Hoch“ bekommt sofort einen Platz beim Herunterladen. Der niedrigste der ladenden Torrents geht auf „Wartet“ und zeigt „Geht nach ‚…‘ weiter“. Pausierte Torrents sind nicht betroffen.

**Priorität der Dateien.** Auf der Registerkarte „Dateien“ hat jede Datei „Hoch“, „Normal“, „Niedrig“ oder „Nicht herunterladen“. Ein entferntes Häkchen bedeutet „Nicht herunterladen“.

**Mit Freunden teilen.** „Teilen…“ in der Symbolleiste: Wählen Sie eine Datei oder einen Ordner und kopieren Sie den Link für einen Freund. Der Torrent wird nirgends bekannt gegeben, deshalb bekommt die Dateien nur, wer den Link hat (er wird in Sparrow Torrent geöffnet). Ihr Computer muss erreichbar sein: Der Router-Port wird per UPnP geöffnet. Ändert sich Ihre Adresse, kopieren Sie den Link erneut aus dem Torrent-Menü. Das Entfernen Ihres eigenen Teilens löscht die Dateien nicht.

**Ruhezustand und Herunterfahren.** Während etwas heruntergeladen wird, wechselt der Computer nicht in den Ruhezustand (das lässt sich unter „Allgemein“ ausschalten). „Computer herunterfahren, wenn alles heruntergeladen ist“ gibt es im Zahnrad-Menü und im Infobereich, mit einem 60-Sekunden-Countdown und „Abbrechen“.

**Kategorien.** Filme, Musik, Programme und Bücher werden jeweils in einen eigenen Ordner heruntergeladen. Die App schlägt die Kategorie im Fenster zum Hinzufügen anhand des Torrent-Inhalts vor; Sie können sie dort oder im Torrent-Menü ändern (Heruntergeladenes wird verschoben). Die Kategorien stehen links; eigene Kategorien und Ordner finden Sie unter „Einstellungen → Kategorien“.

**Ordner für Unfertiges.** „Einstellungen → Kategorien → Während des Downloads Dateien in einem Ordner halten“: Unfertiges bleibt separat, Fertiges wandert in den Kategorie-Ordner.

**Überwachter Ordner.** „.torrent-Dateien aus einem Ordner hinzufügen“: Legen Sie eine .torrent-Datei in den gewählten Ordner, und sie wird von selbst hinzugefügt; die Datei wird in „.torrent.added“ umbenannt.

**Per Link hinzufügen.** Die Schaltfläche „Per Link“ nimmt einen Magnet-Link oder die Adresse einer .torrent-Datei (http:// oder https://) entgegen; einen Link können Sie auch aus dem Browser hineinziehen. Die Datei wird auf demselben Weg heruntergeladen wie die Torrents (bei „Meine Adresse verbergen“ – über den Proxy oder nur über das VPN). Bei Seiten, die eine Anmeldung verlangen, laden Sie die .torrent-Datei im Browser herunter.

**Torrents aus qBittorrent und uTorrent übernehmen.** Zahnrad-Menü → „Aus anderem Programm übernehmen…“ (beim ersten Start bietet die App das von selbst an, einmal). Schließen Sie das alte Programm und haken Sie die Torrents an – sie kommen mit ihren Ordnern, der Pause, der Dateiauswahl und den Kategorien herüber; die Dateien bleiben, wo sie sind. Aus qBittorrent ohne erneute Prüfung, aus uTorrent nach der Prüfung der Dateien. Im alten Programm ändert sich nichts.

**Ruhemodus.** Die Schildkröte unten im Fenster schaltet ruhige Geschwindigkeitsbegrenzungen ein (standardmäßig 1 MB/s Download, 205 KB/s Upload), damit Torrents nicht stören, wenn Sie das Internet brauchen. Unter „Einstellungen → Geschwindigkeit“ können Sie eigene Begrenzungen und einen Zeitplan nach Uhrzeit und Wochentagen festlegen.

**Teilen bis.** „Einstellungen → Allgemein“: ohne Begrenzung, bis ich ebenso viel geteilt habe, 24 Stunden oder 7 Tage, und danach pausieren („Teilen beendet“) oder aus der Liste entfernen (Dateien bleiben). Ein Torrent kann in seinem Menü einen eigenen Wert haben.

**Ansehen, während es lädt.** Im Torrent-Menü oder per Rechtsklick auf eine Videodatei auf der Registerkarte „Dateien“. Die Datei wird der Reihe nach geladen; ist ihr Anfang fertig, öffnet die Schaltfläche „Ansehen“ sie in Ihrem Player. Lädt der Download langsamer, als das Video läuft, wartet der Player.

**Meine Adresse verbergen.** „Einstellungen → Erweitert“: „Nicht verbergen“ (Standard), „Über VPN“ (Torrents laufen nur über die gewählte Verbindung; fällt sie weg, werden sie pausiert, ist sie wieder da, laufen sie weiter) oder „Über einen SOCKS5-Proxy“ (das Passwort wird von Windows verschlüsselt gespeichert, es gibt die Schaltfläche „Prüfen“). Leitet der Proxy kein UDP durch, finden Torrents ohne Tracker keine Peers: Für volle Geschwindigkeit nehmen Sie ein VPN oder „Nicht verbergen“.

**Programme in Torrents.** Programme (`.exe`, `.msi`, `.bat`, `.lnk`-Verknüpfungen und so weiter) in einem Torrent werden standardmäßig nicht heruntergeladen: Über der Dateiliste erscheint eine Leiste mit der Schaltfläche „Auch diese laden“. Dateien, die sich als etwas anderes ausgeben (zum Beispiel `film.mp4.exe`), werden rot angezeigt und lassen sich nur von Hand anhaken. Jede heruntergeladene Datei bekommt die Markierung „aus dem Internet“ wie aus einem Browser, deshalb fragt Windows vor dem Start eines Programms nach.

**Hochgeladen: 0,12× der heruntergeladenen Menge.** Das ist, wie viel Sie anderen gegeben haben, im Verhältnis zu dem, was Sie heruntergeladen haben: 0,12× heißt, Sie haben 12 % der heruntergeladenen Menge hochgeladen. Das ist nur bei privaten Trackern wichtig, die verlangen, diesen Wert hoch genug zu halten. Bei öffentlichen Torrents spielt die Zahl keine Rolle.

**Eigener Ordner.** Standardmäßig kommt jeder Torrent in einen eigenen Ordner innerhalb des gewählten, auch wenn er nur eine Datei hat. Ausschalten können Sie das mit dem Häkchen „In eigenen Ordner legen“ im Fenster zum Hinzufügen (die Wahl wird gemerkt) oder „Jeden Torrent in einen eigenen Ordner legen“ unter „Einstellungen → Allgemein“.

**Der freie Speicherplatz** steht im Fenster zum Hinzufügen und in der Statusleiste.

**Ordnerfehler.** Auf einer Fehlerkarte verschiebt die Schaltfläche „Anderen Ordner wählen“ nichts: Der Torrent sucht im neuen Ordner und prüft die Dateien erneut.

**Darstellung.** Zahnrad-Schaltfläche → „Einstellungen…“ → „Darstellung“: Design „Dunkel“, „Hell“ oder „Wie Windows“, fünf Akzentfarben, Text „Normal“ oder „Groß“ und die Sprache. Das Fenster merkt sich Größe, Position und Bildschirm. Im Zahnrad-Menü gibt es außerdem „Nach Updates suchen…“, „Info“ und „Beenden“.

**Dateien löschen.** Wenn Sie einen Torrent aus der Liste entfernen, können Sie auch seine heruntergeladenen Dateien löschen: Sie kommen in den Papierkorb. Hat das Laufwerk keinen Papierkorb, fragt das Programm noch einmal, und die Schaltfläche heißt „Endgültig löschen“.

## Downloads aus einem anderen Client übernehmen

Aus qBittorrent, uTorrent und BitTorrent übernehmen Sie am einfachsten alles auf einmal: Zahnrad-Menü → „Aus anderem Programm übernehmen…“. Aus anderen Programmen von Hand:

1. Fügen Sie dieselbe `.torrent`-Datei oder denselben Magnet-Link in Sparrow Torrent hinzu.
2. Wählen Sie im Fenster zum Hinzufügen den Ordner, in dem die heruntergeladenen Dateien schon liegen.
3. Das Programm prüft diese Dateien selbst (Zustand „Prüfung“) und lädt nur das Fehlende nach. Bei einem Magnet-Link beginnt die Prüfung, sobald die Infos zum Torrent da sind.

„Dateien prüfen“ im Torrent-Menü brauchen Sie nur, wenn Sie die Dateien erst nach dem Hinzufügen des Torrents in den Ordner gelegt haben.

## So prüfen Sie, dass das Programm das Netz nicht mehr als nötig nutzt

- Der Test `tests/test_no_network.py` prüft, dass der Code keine verbotenen Netzwerk-Importe enthält (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` und andere). Die Ausnahmen sind `torrentclient/updater.py`: Es darf `urllib`, `ssl` und `http` nutzen, und der Test prüft, dass alle Adressen darin nur zu `https://github.com/Fazilbek-dev/SparrowTorrent/` führen; und `torrentclient/link_fetch.py`: Es lädt eine .torrent-Datei nur von einem Link herunter, den Sie selbst eingefügt oder hineingezogen haben („Per Link“), auf demselben Weg wie die Torrents.
- Das Modul `libtorrent` wird nur in `torrentclient/engine.py` importiert.
- Im Modus „Über einen SOCKS5-Proxy“ verbindet sich die App zur Prüfung mit dem Proxy, den Sie eingegeben haben (`torrentclient/proxy_check.py` und `torrentclient/link_fetch.py` sind die einzigen Module, denen der Test `socket` erlaubt).
- Im Windows-„Ressourcenmonitor“, Registerkarte „Netzwerk“, sollten nur Verbindungen zu Peers, Trackern, DHT und Ihrem Router zu sehen sein. Die Suche nach Updates erscheint dort nur nach einem Klick auf „Nach Updates suchen…“ oder bei eingeschalteter automatischer Suche, und nur zu GitHub. Es gibt keine Statistik.

## Eine Übersetzung korrigieren

Alle Texte einer Sprache stehen in einer Datei, `torrentclient/i18n/<Code>.py`. Die deutschen Texte stehen in [torrentclient/i18n/de.py](torrentclient/i18n/de.py).

1. Suchen Sie den Text in `TEXTS` (Formen, die von einer Zahl abhängen, stehen in `PLURALS`) und ändern Sie ihn. Platzhalter wie `{name}` und `{{ }}` bleiben, wie sie sind.
2. Starten Sie die Tests: `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. Sie finden einen fehlenden Schlüssel, einen kaputten Platzhalter oder Fachjargon auf dem Hauptbildschirm.

Wenn Sie den Code nicht anfassen möchten, öffnen Sie ein Issue auf [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) mit dem jetzigen Text, wo Sie ihn gesehen haben, und Ihrer Korrektur.

## Für Entwickler

Sie brauchen Python 3.13: Für 3.14 gibt es keine Builds von libtorrent.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Aus dem Quellcode starten:

```powershell
.venv\Scripts\python -m torrentclient
```

Tests:

```powershell
.venv\Scripts\python -m pytest -q
```

Die Tests laufen ohne Fenster: `tests/conftest.py` setzt standardmäßig `QT_QPA_PLATFORM=offscreen`. Damit Bildschirmfotos in diesem Modus Text zeigen, setzen Sie `QT_QPA_FONTDIR=C:/Windows/Fonts`. `tools/demo.py` macht Bildschirmfotos der Fenster.

### Aufbau des Codes

- `torrentclient/i18n/`: Übersetzungen. `__init__.py` hält die aktuelle Sprache und die Funktionen `t()` (Text nach Schlüssel) und `tp()` (Form nach Zahl); fehlt einer Sprache ein Schlüssel, wird Englisch, dann Russisch genommen. Jede `<Code>.py` ist eine Sprache: `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (Dezimaltrennzeichen, Einheiten, Zeit) und `FORBIDDEN` (Jargon, der nicht auf dem Hauptbildschirm stehen darf). `plurals.py` enthält gemeinsame Pluralregeln. Die Reihenfolge von `LANGUAGES` ist die Reihenfolge der Liste in den Einstellungen.
- `torrentclient/ui/`: die Oberfläche. `theme.py` (Designs, Akzentfarben, Textgröße), `icons.py` und `icons/` (Liniensymbole, passend zum Design eingefärbt), `wording.py` (Texte für Zustände und Hinweise in einfachen Worten), `formatting.py` (Größen, Geschwindigkeit und Zeit in der aktuellen Sprache), `qt_translations.py` (Standardschaltflächen von Qt in der aktuellen Sprache), `torrent_list.py` (Modell, Filter und Zeichnen der Karten), `sidebar.py` (Filter links), `status_bar.py` (Statusleiste), `window_geometry.py` (Größe, Position und Bildschirm), `torrent_actions.py` (Aktionen des Torrent-Menüs), `widgets.py` (gemeinsame Widgets).
- Außerhalb der Oberfläche: `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (freier Speicherplatz), `torrentclient/updater.py` (Updates). Werkzeuge: `tools/make_icon.py` (Symbol), `tools/version_info.py` (Eigenschaften der exe), `tools/release.py` (Signatur der Version und Änderungsnotizen).

### Eine Sprache hinzufügen

1. Kopieren Sie `torrentclient/i18n/en.py` nach `torrentclient/i18n/<Code>.py` und übersetzen Sie: `NAME` (Name der Sprache in ihr selbst), `TEXTS`, `PLURALS` mit so vielen Formen, wie die Sprache braucht, `plural_index`, `NUMBERS` und `FORBIDDEN`.
2. Tragen Sie den Code in `LANGUAGES` in `torrentclient/i18n/__init__.py` ein. Meldet Windows die Sprache mit einem ungewöhnlichen Kürzel, prüfen Sie dort `resolve_system()`.
3. Tests: Tragen Sie die Sprache in `tests/numbers_table.py` (`SPEC`, `PERCENT`, `ETA`) ein und in `NAMES`, `PLURAL_RULES` und, bei lateinischer Schrift, `LATIN_SCRIPT` in `tests/test_i18n_catalogs.py`. Für eine Schrift ohne Leerzeichen zwischen Wörtern tragen Sie sie in `SUBSTRING_LANGUAGES` in `torrentclient/ui/wording.py` ein.
4. Hat Inno Setup eine Nachrichtendatei für die Sprache (`compiler:Languages\<Name>.isl`), tragen Sie sie in `[Languages]` und `[CustomMessages]` in `installer/TorrentClient.iss` und in `INSTALLER_LANGUAGES` in `tests/test_build_files.py` ein. Sonst ist das Setup für diese Sprache englisch.
5. Schreiben Sie `docs/changelog/CHANGELOG.<Code>.md` mit einem Abschnitt für die aktuelle Version und `README.<Code>.md`, und fügen Sie die Sprache in die Sprachleiste jeder README ein (und in `README_BAR` in `tests/test_build_files.py`).
6. Starten Sie alle Tests. `build.ps1` packt alle Wörterbücher von selbst ein. Die Standardschaltflächen von Qt sind übersetzt, wenn PySide6 `qtbase_<Code>.qm` mitbringt; sonst bleiben sie englisch.

### Bauen

```powershell
powershell -File build.ps1
```

Das Skript baut den Programmordner `dist\SparrowTorrent` mit PyInstaller (Modus `--onedir`) und dann das Setup `dist\TorrentClient-Setup-<Version>.exe` mit Inno Setup. Die Version kommt aus `torrentclient/__init__.py`.

Nur der Programmordner, ohne Setup:

```powershell
powershell -File build.ps1 -NoInstaller
```

Für das Setup brauchen Sie Inno Setup 6 (nur zum Bauen; Benutzer brauchen es nicht). Installieren Sie es auf eine dieser Arten:

- `choco install innosetup` aus einer PowerShell, die als Administrator läuft;
- das offizielle Setup von jrsoftware.org, Variante „Install for me only“.

`build.ps1` sucht `ISCC.exe` in `PATH`, in `%LOCALAPPDATA%\Programs\Inno Setup 6`, in `C:\Program Files (x86)\Inno Setup 6` und in `C:\Program Files\Inno Setup 6`.

Das Symbol `torrentclient/ui/icon.ico` wird aus `docs/superpowers/specs/assets/vorobey/icon-source.png` mit `.venv\Scripts\python.exe -m tools.make_icon` gebaut (Größen 16, 20, 24, 32, 40, 48, 64, 256). Die Eigenschaften von `SparrowTorrent.exe` (Beschreibung und Produkt „Sparrow Torrent“) nimmt `build.ps1` aus `tools/version_info.py`.

### Eine neue Version veröffentlichen

1. Erhöhen Sie `__version__` in `torrentclient/__init__.py`.
2. Fügen Sie in `CHANGELOG.md` (Russisch) einen Abschnitt `## <Version>` mit den Änderungen hinzu und denselben Abschnitt in jeder Übersetzung `docs/changelog/CHANGELOG.<Code>.md` (alle Sprachen des Programms).
3. Committen Sie alles: Der Arbeitsordner muss sauber sein.
4. Schicken Sie den Commit zu GitHub: `git push`.
5. Starten Sie:

```powershell
powershell -File build.ps1 -Release
```

Das Repository auf GitHub muss öffentlich sein: Bei einem privaten bekommt das Programm 404 und zeigt allen „Sie haben die neueste Version“. Das Skript bricht ab, wenn das Repository nicht öffentlich ist, wenn git nicht committete Änderungen hat, wenn der aktuelle Commit nicht auf GitHub ist, wenn `gh` nicht angemeldet ist, wenn das Release `v<Version>` auf GitHub schon existiert oder wenn in `CHANGELOG.md` oder in einer Übersetzung `docs/changelog/CHANGELOG.<Code>.md` der Abschnitt der Version fehlt. Dann baut es das Setup, signiert das Manifest `dist\update.json` (und `dist\update.json.sig`), schreibt die Änderungsnotizen `dist\release-notes.md` (Russisch, für 0.3.x) und `dist\release-notes.<Code>.md` in allen Sprachen (das Programm zeigt die Datei seiner Sprache), den Text der Release-Seite `dist\release-body.md` (Englisch und Russisch vollständig, die anderen Sprachen in eingeklappten Blöcken) und fragt, ob das Release veröffentlicht werden soll (y/n). Erst nach `y` ruft es `gh release create` auf. Sie brauchen eine installierte und angemeldete GitHub CLI (`gh auth login`) und den Release-Schlüssel.

Beim ersten Mal erzeugen Sie den Schlüssel mit `.venv\Scripts\python -m tools.release keygen`; sein öffentlicher Teil kommt in `torrentclient/update_key.py`.

**Sichern Sie `%USERPROFILE%\.torrentclient-release\release.key`.** Ohne diese Datei können Sie kein Update veröffentlichen: Installierte Programme nehmen nur Updates an, die mit diesem Schlüssel signiert sind. Committen Sie die Datei nie und geben Sie sie niemandem.
