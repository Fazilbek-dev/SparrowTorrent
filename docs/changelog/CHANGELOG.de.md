# Änderungsprotokoll

## 0.6.4

Die letzten Kleinigkeiten nach 0.6.1–0.6.3.

- Der überwachte Ordner nimmt eine .torrent-Datei erst, wenn sie vollständig kopiert ist, und meldet eine halb kopierte Datei nicht mehr als beschädigt. Er kann derselbe Ordner wie Ihre Downloads sein: Eine vom Browser gespeicherte .torrent-Datei wird von selbst hinzugefügt, eine .torrent-Datei in Ihren eigenen Downloads dagegen nicht. Wird der Ordner getrennt, steht das im Protokoll. Die Einstellung heißt „.torrent-Dateien aus einem Ordner hinzufügen“.
- Die Standardnamen der Kategorien folgen der Sprache, ihre Ordner ändern sich aber nicht mehr: Nach einem Sprachwechsel führt „Filme“ in denselben Ordner wie zuvor. Kategorien, die Sie selbst umbenannt haben, bleiben, wie sie sind.
- Der Hinweis nach einem fehlgeschlagenen Verschieben sagt, wie Sie es im jeweiligen Fall wiederholen: über den Menüpunkt „In den Zielordner verschieben“ oder indem Sie die Kategorie noch einmal auswählen.
- Im Übernahmefenster setzt „Erneut prüfen“ Ihre Häkchen nicht mehr zurück.
- Ein in uTorrent erzwungen gestarteter Torrent kommt laufend herüber. Ein unfertiger, automatisch verwalteter Torrent aus qBittorrent weiß, wohin er nach dem Fertigladen verschoben werden soll.

## 0.6.3

Feinschliff nach 0.6.1 und 0.6.2: verständliche Meldungen und kleine Korrekturen.

- Fehler beim Herunterladen per Link und beim Verschieben von Dateien erscheinen jetzt in der Sprache des Programms: „die Seite hat mit Fehler 404 geantwortet“, „die Datei ist zu groß“, „im Ordner liegen bereits Dateien mit denselben Namen“, „der Datenträger ist voll“ und andere.
- Ist das Verschieben eines fertigen Torrents aus dem temporären Ordner fehlgeschlagen, können Sie es wiederholen: „In den Zielordner verschieben“ im Menü des Torrents.
- Ein Magnet-Link im temporären Ordner wandert nicht mehr zu früh in den Zielordner, sondern erst nach dem Fertigstellen des Downloads. Wurde für ihn keine Kategorie gefunden, landen die fertigen Dateien in dem Ordner, den das Fenster zum Hinzufügen angezeigt hat.
- Das Fenster zum Hinzufügen merkt sich nur einen Ordner, den Sie selbst gewählt haben: Der Ordner einer Kategorie wird für „Ohne Kategorie“ nicht mehr angeboten.
- Das Fenster zum Hinzufügen per Link zeigt den Namen des Torrents und die Seite statt eines internen Dateinamens.
- Die Suche nach qBittorrent und uTorrent läuft im Hintergrund: Das Fenster friert nicht ein, selbst wenn die Ordner des alten Programms auf einem getrennten Laufwerk liegen. Die Zusammenfassung sagt ehrlich, wenn nichts Neues übernommen wurde.
- Ein aus uTorrent übernommener Torrent, der während der Prüfung angehalten oder fortgesetzt wurde, pausiert nicht mehr von selbst.
- Magnet-Links aus qBittorrent folgen der Einstellung „In eigenen Ordner legen“.

## 0.6.2

Torrents aus anderen Programmen übernehmen: aus qBittorrent und uTorrent in einem Zug, ohne etwas erneut herunterzuladen. Und eine .torrent-Datei einfach durch Einfügen eines Links hinzufügen.

- „Aus anderem Programm übernehmen…“ im Zahnrad-Menü: Das Programm findet die Torrents von qBittorrent, uTorrent und BitTorrent auf diesem Computer und zeigt sie als Liste mit Häkchen. Die Dateien bleiben, wo sie sind; Ordner, Pause, Dateiauswahl und Kategorien werden mit den Torrents übernommen. Torrents aus qBittorrent stehen sofort bereit, ohne erneute Prüfung; Torrents aus uTorrent nach der Prüfung ihrer Dateien.
- Schließen Sie das alte Programm, bevor Sie Torrents übernehmen: Sparrow Torrent fordert Sie selbst dazu auf. An seinen Daten wird nichts geändert oder gelöscht – entfernen Sie die Torrents dort selbst, wenn Sie sich überzeugt haben, dass alles an seinem Platz ist.
- Beim ersten Start fragt Sparrow Torrent einmal, ob die gefundenen Torrents übernommen werden sollen. Lehnen Sie ab, fragt es nicht wieder; der Menüpunkt bleibt.
- „Teilen bis…“ zählt ab dem Moment der Übernahme: Torrents, die im alten Programm schon viel geteilt haben, werden nicht sofort gestoppt.
- Die Schaltfläche „Per Link“ (früher „Magnet-Link“) nimmt sowohl einen Magnet-Link als auch eine .torrent-Dateiadresse (http:// oder https://) entgegen. Einen Link können Sie auch aus dem Browser auf das Fenster ziehen. Das Programm lädt nur diese Datei herunter, und zwar auf demselben Weg wie die Torrents: bei „Meine Adresse verbergen“ über den Proxy oder nur über das VPN.
- Seiten, die eine Anmeldung verlangen, liefern bei einem Link ohne Anmeldung die Anmeldeseite statt des Torrents, und das Programm sagt das auch. Laden Sie eine solche .torrent-Datei im Browser herunter und öffnen Sie sie per Doppelklick.

## 0.6.1

Ordnung in Ihren Dateien: Filme, Musik, Programme und Bücher landen von selbst in ihren eigenen Ordnern.

- Kategorien: „Filme“, „Musik“, „Programme“, „Bücher“ und „Sonstiges“, jede mit einem eigenen Ordner im Download-Ordner. Im Fenster zum Hinzufügen schlägt die App anhand des Torrent-Inhalts eine Kategorie vor (je nachdem, welche Dateien den meisten Platz belegen), und die Dateien werden direkt in deren Ordner heruntergeladen. Sie können den Vorschlag ändern oder selbst einen Ordner wählen: Dann wird der Torrent dorthin heruntergeladen.
- Der Inhalt eines Magnet-Links ist noch nicht bekannt, deshalb ist standardmäßig „Automatisch bestimmen“ eingestellt: Die Kategorie wird gewählt, sobald die Torrent-Informationen eintreffen.
- Die Kategorien stehen links unter den Filtern, mit der Anzahl der Torrents. Die Kategorie eines Torrents können Sie in seinem Menü ändern: Heruntergeladene Dateien wandern in den Ordner der neuen Kategorie. Liegen dort schon Dateien mit denselben Namen, lässt die App sie unangetastet und meldet, dass das Verschieben nicht geklappt hat.
- Eigene Kategorien, ihre Namen und Ordner finden Sie unter „Einstellungen → Kategorien“.
- „Während des Downloads Dateien in einem Ordner halten“: Unfertige Downloads bleiben in einem separaten Ordner, und fertige verschiebt die App in den Kategorie-Ordner.
- „.torrent-Dateien aus einem Ordner hinzufügen“: Eine neue .torrent-Datei, die im gewählten Ordner auftaucht, wird von selbst hinzugefügt, ohne Fenster, mit der vorgeschlagenen Kategorie. Die hinzugefügte Datei wird in „.torrent.added“ umbenannt, damit sie nicht zweimal hinzugefügt wird.

## 0.6.0

Sie können Ihre Dateien mit Freunden teilen, sodass nur Personen mit dem Link sie bekommen. Und der Computer schläft mitten im Download nicht mehr ein und kann sich selbst herunterfahren, wenn alles heruntergeladen ist.

- „Teilen…“ in der Symbolleiste und im Zahnrad-Menü: Wählen Sie eine Datei oder einen Ordner, die App macht daraus einen Torrent, beginnt zu teilen und gibt Ihnen einen Link für einen Freund. Ein solcher Torrent wird nirgends bekannt gegeben: nicht bei der Suche nach Peers, nicht bei Trackern, nicht im Heimnetz. Deshalb kann nur die Person, der Sie den Link gegeben haben, die Dateien finden und herunterladen. Ihr Freund öffnet ihn in Sparrow Torrent und verbindet sich direkt mit Ihnen.
- Damit sich Ihr Freund verbinden kann, muss Ihr Computer aus dem Internet erreichbar sein: Meist ist das die Portweiterleitung am Router (UPnP), die standardmäßig eingeschaltet ist. Das Fenster „Mit Freunden teilen“ zeigt, ob sich der Port öffnen ließ. Ändert Ihr Anbieter Ihre Adresse, müssen Sie den Link erneut kopieren: „Link für einen Freund kopieren“ im Torrent-Menü. Im Modus „Über einen Proxy“ ist Teilen nicht möglich.
- Das Entfernen Ihres eigenen Teilens löscht Ihre Dateien nicht: Es sind die Originale.
- „Computer während des Downloads nicht in den Ruhezustand wechseln lassen“ unter „Einstellungen → Allgemein“, standardmäßig eingeschaltet. Teilen und pausierte Torrents halten den Computer nicht wach.
- „Computer herunterfahren, wenn alles heruntergeladen ist“ im Zahnrad-Menü und im Infobereich. Wenn alles fertig ist, erscheint ein Fenster mit einem 60-Sekunden-Countdown und der Schaltfläche „Abbrechen“. Torrents, die wegen eines weggefallenen VPN pausiert sind, verzögern das Herunterfahren.
- Hat ein Magnet-Link nur eine Quelle, verbindet sich die App nach 10 Sekunden erneut mit ihr statt nach einer Minute.

## 0.5.2

Torrents stören weniger: ein Ruhemodus für Zeiten, in denen Sie das Internet brauchen, Teilen so lange, wie Sie es festlegen, und einen Film können Sie ansehen, ohne das Ende des Downloads abzuwarten.

- Ruhemodus: eine Schildkröte unten im Fenster neben den Geschwindigkeiten. Solange sie eingeschaltet ist, gelten die ruhigen Begrenzungen (standardmäßig 1 MB/s Download, 205 KB/s Upload). Unter „Einstellungen → Geschwindigkeit“ können Sie sie ändern und einen Zeitplan einschalten: Uhrzeit und Wochentage, zum Beispiel werktags von 9 bis 18 Uhr. Ein Klick auf die Schildkröte gilt bis zur nächsten Änderung im Zeitplan.
- „Teilen bis…“ unter „Einstellungen → Allgemein“: ohne Begrenzung (wie bisher), bis ich ebenso viel geteilt habe, 24 Stunden oder 7 Tage. Danach wird der Torrent mit „Teilen beendet“ pausiert oder aus der Liste entfernt; die Dateien bleiben. Ein einzelner Torrent kann in seinem Menü einen eigenen Wert bekommen. „Fortsetzen“ bei so einem Torrent hebt die Begrenzung auf, „Alle fortsetzen“ lässt sie unberührt.
- „Ansehen, während es lädt“ im Torrent-Menü und auf der Registerkarte „Dateien“ (Rechtsklick auf eine Videodatei). Die Datei wird der Reihe nach geladen, Anfang und Ende zuerst. Ist der Anfang fertig, erscheint auf der Karte „Bereit zum Ansehen“, und die Schaltfläche „Ansehen“ öffnet die Datei in Ihrem Player. Lädt der Download langsamer, als das Video läuft, hält der Player an und wartet.

## 0.5.1

Sie können Ihre Adresse jetzt vor anderen Peers und Trackern verbergen: über ein VPN oder über einen SOCKS5-Proxy. Standardmäßig funktioniert alles wie bisher; eingeschaltet wird es unter „Einstellungen → Erweitert → Meine Adresse verbergen“.

- „Über VPN“: Wählen Sie die VPN-Verbindung aus der Windows-Liste. Torrents laufen nur darüber. Wird das VPN getrennt, werden alle Torrents pausiert, und nichts läuft am VPN vorbei. Sobald es wieder da ist, laufen genau die Torrents weiter, die vorher liefen, auch wenn die App neu gestartet wurde. Unten im Fenster steht „Über VPN“ oder „VPN getrennt – Torrents pausiert“.
- „Über einen SOCKS5-Proxy“: Adresse, Port, Benutzername und Passwort. Das Passwort wird von Windows verschlüsselt gespeichert. Die Schaltfläche „Prüfen“ und die Prüfung nach dem Speichern zeigen, ob der Proxy funktioniert. Leitet der Proxy kein UDP durch, finden Torrents ohne Tracker keine Peers: Für volle Geschwindigkeit ist ein VPN besser.
- Solange Ihre Adresse verborgen ist, sind UPnP und die Suche nach Peers im Heimnetz ausgeschaltet: Sie könnten die Adresse verraten.
- Der „Anonyme Modus“ verrät Peers und Trackern nicht den Namen und die Version der App. Er verbirgt die Adresse nicht und ist standardmäßig aus.
- Updates werden weiterhin direkt bei GitHub geprüft.

## 0.5.0

Programme in Torrents werden nicht mehr von selbst heruntergeladen: Ein vorgetäuschter „Film“ kann Ihrem Computer kein schädliches Programm mehr unterschieben.

- Enthält ein Torrent Programme (`.exe`, `.msi`, `.bat`, `.lnk`-Verknüpfungen und andere), werden sie standardmäßig nicht heruntergeladen. Im Hinzufügen-Fenster nennt eine gelbe Leiste über der Dateiliste diese Dateien und hat die Schaltfläche „Auch diese laden“: Wenn Sie ein Spiel oder ein Installationsprogramm möchten, genügt ein Klick.
- Bei einem Magnet-Link kommt die Dateiliste später. Die Häkchen bei Programmen werden entfernt, sobald sie eintrifft, und im Infobereich erscheint eine Benachrichtigung: Ein Klick darauf öffnet die Registerkarte „Dateien“ dieses Torrents. Ein Torrent, der nur aus Programmen besteht, wird pausiert.
- Dateien, die sich als etwas anderes ausgeben (`film.mp4.exe`, eine im Namen versteckte Umkehrung der Buchstabenreihenfolge, viele Leerzeichen vor der Endung), werden rot angezeigt. Weder „Auch diese laden“ noch das Kontrollkästchen eines Ordners schaltet sie ein: nur das Kontrollkästchen an der Datei selbst.
- Jede heruntergeladene Datei bekommt dieselbe Markierung „aus dem Internet“ wie Dateien aus einem Browser. Windows fragt vor dem Start eines Programms nach, und Word und Excel öffnen das Dokument in der geschützten Ansicht. Bei abgespeckten Windows-Versionen ohne SmartScreen erscheint diese Frage womöglich nicht: Dann schützen Sie die abgewählten Kontrollkästchen.
- Torrents, die schon in Ihrer Liste waren, ändern sich nicht.
- „Info“, die Windows-App-Liste und die Eigenschaften der Programmdatei nennen jetzt den Autor: Fazilbek (Fazilbek-dev).

## 0.4.1

Die Programmdatei heißt jetzt `SparrowTorrent.exe`, und der Programmordner heißt „Sparrow Torrent“. Das Update zieht alles von selbst um: Ihre Downloads und Einstellungen bleiben erhalten.

- Das Programm wird in den Ordner „Sparrow Torrent“ neben dem alten Ordner „TorrentClient“ installiert, und die Dateien der alten Version werden dort entfernt. Wenn Sie selbst einen Ordner mit anderem Namen gewählt haben, bleibt das Programm darin.
- Beim ersten Start ziehen Downloads und Einstellungen von `%APPDATA%\TorrentClient` nach `%APPDATA%\SparrowTorrent` um.
- Das Öffnen von .torrent-Dateien und Magnet-Links sowie das an die Taskleiste angeheftete Symbol werden auf die neue Datei umgestellt.
- Windows fragt eventuell einmal, ob `SparrowTorrent.exe` auf das Netzwerk zugreifen darf (Firewall). Erlauben Sie es: So können sich andere Peers mit Ihnen verbinden.
- Das Projekt auf GitHub heißt jetzt [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent). Alte Links funktionieren weiterhin.
- Das Zahnrad-Symbol sitzt jetzt genau in der Mitte der Schaltfläche.

## 0.4.0

Das Programm heißt jetzt Sparrow Torrent (früher „Vorobey“). Dateien, Ordner, `TorrentClient.exe` und das Setup heißen weiterhin `TorrentClient`. Deshalb funktioniert das Update wie gewohnt, und Ihre Downloads und Einstellungen bleiben erhalten.

- Das Programm spricht 11 Sprachen: English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Die Sprache wählen Sie unter „Einstellungen → Darstellung → Sprache“; sie wechselt sofort nach „Speichern“, ohne Neustart.
- „Wie Windows“ nimmt die Sprache von Windows oder Englisch, wenn das Programm diese Sprache nicht hat. Nach einem Update von 0.3.x bleibt das Programm auf Russisch, bis Sie eine andere Sprache wählen.
- Zahlen, Größen, Geschwindigkeit und Zeit folgen den Regeln der gewählten Sprache: zum Beispiel „0,12×“ auf Deutsch und „0.12×“ auf Englisch.
- Ab dem nächsten Update zeigt das Fenster „Update verfügbar“ die Neuerungen in der Sprache des Programms.
- Das Setup spricht die Sprache von Windows (9 Sprachen; bei Windows auf Usbekisch oder Chinesisch erscheint es auf Englisch). Im Startmenü und auf dem Desktop gibt es nur noch eine Verknüpfung „Sparrow Torrent“; alte Verknüpfungen werden entfernt.
- Hat das Laufwerk keinen Papierkorb, sagt die Schaltfläche zum Löschen der Dateien jetzt klar „Endgültig löschen“.

## 0.3.1

- Das Fenster hängt nicht mehr, wenn der Download-Ordner auf einem getrennten Netzlaufwerk liegt: Der freie Speicherplatz wird jetzt im Hintergrund geprüft.
- Auch ein Magnet-Link, der in einen Ordner auf einem Netzlaufwerk hinzugefügt wird, hält das Fenster nicht mehr auf.
- Solange das Fenster minimiert ist, wird die Leiste unten nicht unnötig aktualisiert. Wird das Fenster wiederhergestellt, zeigt sie sofort aktuelle Daten.

## 0.3.0

Das Programm heißt jetzt „Vorobey“ (russisch für „Spatz“). Dateien, Ordner, `TorrentClient.exe` und das Setup heißen weiterhin `TorrentClient`. Deshalb funktioniert das Update von 0.2.1 wie gewohnt, und Downloads und Einstellungen bleiben erhalten.

- Neuer Name und neues Symbol.
- Neues Aussehen: Torrents erscheinen als Karten, links Filter, unten eine Statusleiste. Das Fenstermenü ist durch eine Zahnrad-Schaltfläche ersetzt: „Einstellungen“, „Nach Updates suchen“, „Info“, „Beenden“.
- Designs „Dunkel“, „Hell“ und „Wie Windows“, fünf Akzentfarben, Textgröße „Normal“ oder „Groß“. Die Einstellungen sind in Bereiche aufgeteilt, das Aussehen ändert sich sofort.
- Das Fenster merkt sich Größe, Position und Bildschirm.
- Verständliche Zustände statt technischer: was mit dem Torrent passiert und was zu tun ist, wenn er angehalten hat.
- Die Geschwindigkeit wird in MB/s (Bytes) und ungefähr in Mbit/s (Bits) angezeigt. Die Restzeit enthält Sekunden.
- Statt einer bloßen „Ratio“ steht auf der Karte „Hochgeladen: 0,12× der heruntergeladenen Menge“. Das ist nur bei privaten Trackern wichtig.
- Priorität des Torrents: „Hoch“ bekommt sofort einen Platz beim Herunterladen, und der niedrigste der ladenden Torrents wartet in der Warteschlange und zeigt „Geht nach ‚…‘ weiter“. Pausierte Torrents sind nicht betroffen. Die Priorität beschleunigt nichts, sie entscheidet, welche Torrents gerade laden.
- Priorität der Dateien: „Hoch“, „Normal“, „Niedrig“, „Nicht herunterladen“. Ein entferntes Häkchen bei einer Datei bedeutet „Nicht herunterladen“.
- Häkchen „In eigenen Ordner legen“ im Fenster zum Hinzufügen (wird gemerkt) und unter „Einstellungen → Allgemein“. Standardmäßig an; auch Torrents aus nur einer Datei bekommen einen Ordner.
- Der freie Speicherplatz wird im Fenster zum Hinzufügen und in der Statusleiste angezeigt.
- Auf einer Fehlerkarte verschiebt die Schaltfläche „Anderen Ordner wählen“ nichts: Der Torrent sucht im neuen Ordner und prüft die Dateien erneut.

## 0.2.1

- Behoben: Die Suche nach Updates konnte „keine Verbindung zu GitHub“ melden, wenn von Ihrer Adresse (VPN, gemeinsame Adresse des Anbieters) zu viele Anfragen an die GitHub-API kamen. Das Programm liest die Angaben zur Version jetzt direkt aus ihren Dateien, ohne API.

## 0.2.0

- Programm-Update über das Menü „Hilfe → Nach Updates suchen“; die automatische Suche ist ein Häkchen in den Einstellungen (standardmäßig aus).

## 0.1.0

- Erste Version.
