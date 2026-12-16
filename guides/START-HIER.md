🇬🇧 [English](START-HERE.md) | 🇩🇪 [Deutsch](START-HIER.md)

# Hier anfangen: Zugang gemeinsam wiederherstellen

[Projekt-README](../README.de.md) · [Bedienungsanleitung](BEDIENUNGSANLEITUNG.md)

Diese Anleitung richtet sich an Vertrauenspersonen mit einem **bereits vorbereiteten** Wiederherstellungspaket. Administration und Installation stehen in der README. Links zur Projekt-README gelten im Quellverzeichnis; das kopierte Offline-Paket enthält die Anleitungen, aber nicht die Projekt-README.

## Inhalt

- [Vor dem Notfall](#vor-dem-notfall)
- [Lokalen Dienst starten](#lokalen-dienst-starten)
- [Wiederherstellen und prüfen](#wiederherstellen-und-prüfen)
- [Abschließen und sicheren Zustand herstellen](#abschließen-und-sicheren-zustand-herstellen)
- [Fehlersuche und Terminalalternative](#fehlersuche-und-terminalalternative)

## Vor dem Notfall

1. Originalbriefe verschlossen und getrennt aufbewahren. Öffnungsbedingungen, Notfallkontakt, vorgesehenes Konto und Satz-ID prüfen. Die erforderlichen unterschiedlichen Vertrauenspersonen zusammenbringen; für Master und Infrastruktur können unterschiedliche Schwellen gelten.
2. Den **gesamten** Ordner `offline` von der Administration und die dokumentierten Tresorkopien beschaffen. Einen vertrauenswürdigen Wiederherstellungsrechner vorbereiten und vor einem Notfall mit autorisiertem Testmaterial prüfen. Echte Anteile nicht an den Support senden oder in Cloud-Dienste stellen.
3. Voraussetzungen vorbereiten und testen, solange Paketquellen erreichbar sind. Die Starter können fehlendes Python und `ssss` installieren; auf Debian/Ubuntu erfordert das Paketquellen und Administratorrechte. Auf macOS [Homebrew](https://brew.sh) vorher selbst installieren und als regulärer Benutzer arbeiten; Homebrew kann fehlende Pakete installieren. Unter Windows können beim ersten Start WSL, Ubuntu, ein Linux-Konto und ein Neustart erforderlich sein. Jeden Neustart vorher ausdrücklich abstimmen; keine Freigabe annehmen.
4. Für die tatsächliche Wiederherstellung den vorbereiteten Rechner vom Netz trennen. Bildschirm und Tastatur vor Mitlesenden schützen und Aufzeichnungen abschalten. Ein Starttest ohne echte Anteile prüft nicht die tatsächlichen Zugangsdaten: diese separat und autorisiert testen.

## Lokalen Dienst starten

Alle Dateien des Pakets auf einem lokalen Laufwerk zusammenhalten. Im kopierten Ordner `offline` starten:

| Rechner | Start |
|---|---|
| Windows 10/11 | Den gesamten Ordner auf ein lokales Laufwerk entpacken und `start-html.bat` öffnen. Das Fenster offen lassen. |
| macOS | Im Finder `start-html.command` öffnen oder im Terminal als regulärer Benutzer `bash start-html.sh` ausführen. |
| Debian / Ubuntu | Im Offline-Ordner `bash start-html.sh` ausführen. |

Der Starter zeigt eine lokale Adresse und öffnet normalerweise den Browser. Andernfalls die **vollständig angezeigte Adresse** im Browser desselben Rechners eingeben. Sie verwendet `127.0.0.1`, einen temporären Port und einen Pfad je Lauf; Adresse nicht weitergeben. Direktes Öffnen der HTML-Datei zeigt nur den Startweg. Starter geöffnet lassen. Ohne automatisches Öffnen unter macOS/Linux `bash start-html.sh --no-browser` verwenden und die ausgegebene Adresse lokal öffnen.

## Wiederherstellen und prüfen

1. **Deutsch** und den vorgesehenen Bereich Master oder Infrastruktur wählen. Satz und Bereich der Briefe vergleichen; ihre Herkunft separat prüfen.
2. Den ersten vollständigen Teil einschließlich Prüfsumme und aller durch `~` getrennten Blöcke eingeben. Das Formular liest die Schwelle daraus und verlangt genau diese Anzahl verschiedener Teile. Von jeder beteiligten Person einen Teil eingeben. Keine Sätze, Bereiche oder Formate mischen.
3. Wiederherstellung starten. Übertragungsfehler anhand des Originalbriefs korrigieren; beim Bearbeiten bleiben die anderen Eingaben erhalten. Sprach- oder Bereichswechsel, **Leeren**, Verlassen der Seite oder erfolgreiche Wiederherstellung leert die Anteilsfelder.
4. Wenn niemand mitliest, **Jetzt anzeigen** wählen. Leerzeichen im Passwort erhalten. Das Ergebnis wird 60 Sekunden nach der Wiederherstellung geleert, nicht 60 Sekunden nach dem Anzeigen. Zugang mit dem vorgesehenen dokumentierten Konto und Verfahren prüfen; separate KDBX-Voraussetzungen berücksichtigen. Die [Bedienungsanleitung](BEDIENUNGSANLEITUNG.md) erklärt zweiten Faktor und Nachbereitung.

Prüfsummen erkennen Übertragungsfehler, belegen aber nicht die Echtheit eines Briefs. Herkunft und wiederhergestellten Zugang unabhängig prüfen.

## Abschließen und sicheren Zustand herstellen

**Leeren** wählen, Browser schließen, im Starter Strg+C drücken und Terminal schließen. Prüfen, dass der Dienst beendet ist. Briefe gemäß Vereinbarung verschlossen und getrennt halten. Beteiligte und Satz-ID dokumentieren, aber keine Anteile, Passwörter oder Bildschirmfotos. Ersatz verbrauchter Wiederherstellungscodes, Zugangsdatenwechsel und bei Bedarf neue Briefe koordinieren. Ein neuer Satz widerruft den alten **nicht**; dafür die zugrunde liegenden Zugangsdaten ändern.

Das Schließen der Oberfläche garantiert keine sichere Löschung: Browserzustand, Terminalverlauf, Auslagerung, Druckwarteschlangen, Backups und Snapshots gemäß Notfallverfahren berücksichtigen.

## Fehlersuche und Terminalalternative

- Fehlen Dateien, den gesamten Offline-Ordner erneut kopieren; Starter, `recover.py`, HTML und Voraussetzungsskripte zusammenhalten.
- Fehlen Pakete, nur nach dem freigegebenen Vorbereitungsverfahren erneut verbinden, Voraussetzungen installieren und wieder trennen. Auf macOS Homebrew separat installieren. Unter Windows WSL/Ubuntu und einen separat freigegebenen etwaigen Neustart vor dem nächsten Versuch abschließen.
- Öffnet sich die Seite nicht, die vollständige ausgegebene Adresse auf demselben Rechner öffnen; der Dienst ist lokal, keine entfernte Website. Prüfen, ob der Starter noch läuft. Direktes Öffnen der HTML-Datei stellt nichts wieder her.
- Bei Fehlschlag Bereich, Satz-ID, unterschiedliche Vertrauenspersonen und jedes Zeichen einschließlich Prüfsummen und Blöcken kontrollieren. Keine Anteile in Chats oder Fehlermeldungen einfügen.

Als Terminalalternative im Offline-Ordner `python3 recover.py` in einem privaten lokalen Terminal ohne Umleitung ausführen. Fehlt `ssss-combine`, kann das Programm den Voraussetzungen-Installer aufrufen; daher vorher vorbereiten. Teile verdeckt eingeben; angezeigten Bereich, Satz und Schwelle prüfen. `REVEAL` nur eingeben, wenn die Anzeige sicher ist. Das Terminal zeigt das Passwort zwischen Markierungen; Leerzeichen erhalten. Anschließend Terminal schließen und den Terminalverlauf berücksichtigen. Dies ist eine Alternative, kein Rücksetzen des zugrunde liegenden Kontos.
