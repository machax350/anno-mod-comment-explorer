# Handbuch — Anno Mod Comment Explorer v0.1

[Deutsches README](../README.de.md) · [日本語](GUIDE.ja.md) · [English](GUIDE.en.md)

## Installation und Start

Öffne das Windows-Terminal und gib `py -3 --version` ein. Ab Python 3.10 kannst du die vorhandene Installation verwenden. Andernfalls installiere den [Python install manager](https://www.python.org/downloads/windows/). Öffne das Terminal erneut und installiere mit `py install` die reguläre Python-Laufzeitumgebung. Mit `py -m tkinter` sollte ein kleines Testfenster erscheinen. Schließe es anschließend.

Entpacke die ZIP-Datei per Rechtsklick und **Alle extrahieren**. Auf GitHub steht auch **Code → Download ZIP** zur Verfügung. Lass die Python-Dateien, START.bat und den Ordner docs zusammen. Starte **START.bat** per Doppelklick und wähle oben **Deutsch**.

## Offline ausprobieren

Aktiviere **Offline-Demo**. Im Autorenfeld erscheint **Demo Studio**. Wähle ein Spiel und klicke auf **① Mods laden**. Lass **Alle Mods** ausgewählt und klicke auf **② Kommentare suchen**. Pro Spiel gibt es zwei erfundene Mods. Mit den Standardfiltern werden sechs von acht fiktiven Kommentaren angezeigt. Schalte den Dankesfilter aus, um alle acht zu sehen. Die Demo enthält keine externen Kommentarlinks.

## Eigene Zugangsdaten holen

1. Deaktiviere die Demo und öffne über **API-Key anfordern** die [Zugangsseite von mod.io](https://mod.io/me/access). Melde dich mit deinem eigenen Konto an.
2. Suche den Bereich API Access / API Key. Lies die Bedingungen und erstelle einen persönlichen Schlüssel für den Lesezugriff oder lass den vorhandenen Schlüssel anzeigen. Falls nach dem Zweck gefragt wird, nenne dieses Programm und die Suche nach Rückmeldungen zu Anno-Mods.
3. Kopiere **API Path** und **API Key** in die gleichnamigen Felder. API Path bezeichnet die Verbindungsadresse, etwa `https://u-123.modapi.io/v1`. Im Prototyp hieß sie „API URL“. Der API Key ist die geheime Zeichenfolge. Ein OAuth-Token ist nicht erforderlich.
4. Gib den Schlüssel bei jedem Start nur auf deinem PC ein. Er gehört weder in Dateien noch in Screenshots, Chats oder GitHub-Issues. Ist er offengelegt worden, benachrichtige mod.io und ersetze ihn über dein Konto.

## Suchen, lesen und speichern

Wähle das Spiel, gib den genauen Anzeigenamen oder die numerische Benutzer-ID des Mod-Autors ein und lade die Mods. Verwende die ID, wenn mehrere Personen denselben Namen haben. Berücksichtigt werden nur Mods, für die das Konto als Eigentümer eingetragen ist. Die Mitarbeit an fremden Mods reicht nicht aus. Wähle einen einzelnen Mod oder alle aufgeführten Mods.

Gib Anfangs- und Enddatum im Format JJJJ-MM-TT ein oder wähle die letzten 7, 30 oder 90 Tage. Beide Grenztage zählen nach japanischer Zeit (JST, UTC+9). Sieben Tage umfassen den heutigen und die sechs vorangegangenen Kalendertage. Klicke auf **② Kommentare suchen**. Nach einem Wechsel des Mods oder Zeitraums erneut suchen. Beim Abbrechen bleiben die Ergebnisse bereits vollständig verarbeiteter Mods erhalten.

Der Suchtext darf an beliebiger Stelle im Kommentar, Mod-Namen oder Verfassernamen stehen. Groß- und Kleinschreibung spielen keine Rolle. Der Dankesfilter erkennt nur kurze, fest hinterlegte Formulierungen. „Danke, aber der Eingang fehlt“ bleibt sichtbar. Ein Stern kennzeichnet den Mod-Eigentümer. Wenn du **Antworten des Autors anzeigen** abwählst, bleiben dessen eigenständige Kommentare weiterhin sichtbar.

Wähle eine Zeile, um den vollständigen Text und, sofern mitgeladen, den Ausgangskommentar zu lesen. **Original öffnen** ruft die Mod-Seite mit der Kommentar-ID auf. Springt der Browser nicht zum Beitrag, vergleiche im Bereich Discussion Text, Verfasser und Datum. Der CSV-Export übernimmt die sichtbaren Zeilen in der angezeigten Reihenfolge. UTF-8 mit BOM erhält Umlaute und japanische Schrift. Ein vorangestelltes Apostroph schützt formelähnliche Zellinhalte.

## Fehlerhilfe

| Problem | Abhilfe |
|---|---|
| BAT-Fenster schließt sich oder Tk fehlt | Im entpackten Ordner ein Terminal öffnen und `py -3 comment_explorer.py` ausführen. Python-Version und Tk wie oben prüfen. |
| HTTP 400 / 401 / 403 / 404 | Prüfen, ob Path und Key zusammengehören. Bei 401 den Schlüssel prüfen, bei 403 die Zugriffsrechte des Spiels oder der Kommentare, bei 404 die öffentliche Verfügbarkeit des Mods. |
| HTTP 429 oder lange Wartezeit | Vor der nächsten Suche warten. Das Programm beachtet Retry-After und beendet den Suchlauf bei langen Wartezeiten. |
| Keine Treffer | Spiel, Anzeigenamen bzw. Benutzer-ID und Datum in JST prüfen. Suchtext leeren, Dankeskommentare und Antworten einblenden. |
| Unvollständige Ergebnisse | Betroffene Mods und HTTP-Status beachten. Exportiert werden die bereits geladenen, sichtbaren Zeilen. |
| CSV gesperrt oder alles in einer Spalte | Datei in Excel schließen, beschreibbaren Ordner wählen. In Excel über Daten → Aus Text/CSV mit UTF-8 und Komma als Trennzeichen importieren. |

## Prüfstand und Nutzungsbedingungen

Am 3. Dezember 2026 wurden unter Linux mit Python 3.12 die Tk-Demo für beide Spiele, Einzel- und Gesamtauswahl, alle drei Sprachen, simulierte API-Antworten und die erzeugten CSV-Bytes geprüft. Unter Windows wurden für Anno 1800 der Dankesfilter in der Demo (sechs auf acht sichtbare Kommentare), der Abruf echter Kommentare und der CSV-Export bestätigt. Alle 24 exportierten Datensätze hatten zehn Spalten. Die kyrillische Schrift war in Excel lesbar. Für Anno 117 wurde unter Windows ebenfalls bestätigt, dass sich ein echter Kommentar abrufen und über „Original öffnen“ direkt aufrufen lässt. Der Sprung zum einzelnen Kommentar bei Anno 1800 und der Start über START.bat sind noch offen. Wähle für jedes Spiel einen Mod mit bekanntem Kommentar und den passenden Zeitraum. Vergleiche Verfasser, Text, Antwort, Originalseite und CSV. Die lokalen Tests starten im entpackten Ordner mit `py -3 -m unittest -v`.

Abschnitte 3.3–3.5 der API-Bedingungen behandeln Markenkennzeichnung, Anfragelimits und das Scraping-Verbot. Suche gezielt nach benötigten Rückmeldungen. Automatisches Sammeln und erneutes Veröffentlichen der Kommentare sind zu unterlassen. Eine Einzelfreigabe für die modübergreifende Suche und den CSV-Export liegt nicht vor. Für Rückfragen vor der Veröffentlichung nennt Abschnitt 14.1 eine Kontaktstelle. Kostenloses, inoffizielles Hobbyprojekt mit KI-Unterstützung. Updates und Support werden nicht garantiert. Belästigung und persönliche Angriffe sind untersagt.

[API-Einführung](https://docs.mod.io/restapi/introduction) · [API-Referenz](https://docs.mod.io/restapiref/) · [API-Bedingungen](https://mod.io/legal/apiterms) · [Nutzungsbedingungen](https://mod.io/legal/terms) · [Datenschutz](https://mod.io/legal/privacy) · [Verhaltensregeln](https://mod.io/legal/aup)
