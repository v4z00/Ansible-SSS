🇬🇧 [English](GUIDE.md) | 🇩🇪 [Deutsch](BEDIENUNGSANLEITUNG.md)

# Anleitung für Vertrauenspersonen

[Projekt-README](../README.de.md) · [Schnellstart](START-HIER.md)

Für Personen, denen Wiederherstellungsbriefe anvertraut wurden. Der Schnellstart beschreibt die Bedienfolge; diese Anleitung erläutert Vorbereitung, Prüfung, Sicherheit und Nachbereitung. Der README-Link funktioniert in der Projektquelle; das kopierte Offline-Paket enthält diese Anleitungen, aber nicht die Projekt-README.

## Inhalt

- [Aufgaben und Vorbereitung](#aufgaben-und-vorbereitung)
- [Wiederherstellungsrechner vorbereiten und testen](#wiederherstellungsrechner-vorbereiten-und-testen)
- [Öffnung und Wiederherstellung](#öffnung-und-wiederherstellung)
- [Ergebnis prüfen und verwenden](#ergebnis-prüfen-und-verwenden)
- [Abschluss, Rückweg und Vorfallbehandlung](#abschluss-rückweg-und-vorfallbehandlung)
- [Fehlersuche](#fehlersuche)

## Aufgaben und Vorbereitung

Den persönlichen Brief verschlossen und getrennt von den anderen Briefen aufbewahren; ein beschädigtes Siegel dem im Brief genannten Kontakt melden. Öffnungsbedingungen, Notfallkontakt, vorgesehenes Konto und Ort der Tresorkopie kennen und wissen, wie das vollständige Offline-Paket ohne Controller erreichbar ist. Der Zugriff auf das Paket allein ersetzt die Briefe nicht.

Die Administration legt getrennte Schwellen für Master und Infrastruktur fest. Jede beteiligte Vertrauensperson muss einen unterschiedlichen Anteil aus demselben Satz, Bereich und Format beisteuern; der erste Teil nennt die benötigte Anzahl. Ohne Prüfung der Briefe und Zuordnung nicht annehmen, dass Personen- und Anteilszahl übereinstimmen. Eine Prüfsumme erkennt Übertragungsfehler, aber keine gefälschten oder ausgetauschten Briefe: Herkunft unabhängig prüfen.

Vor der Verteilung sollte die Administration einen autorisierten Wiederherstellungstest für Master und Infrastruktur organisieren und eine gegebenenfalls gesondert geschützte KDBX-Kopie prüfen. Ein Testsatz beweist nicht, dass tatsächliches Kontopasswort oder zweiter Faktor funktionieren; echte Zugänge nur autorisiert und ohne Offenlegung testen.

## Wiederherstellungsrechner vorbereiten und testen

Den gesamten Ordner `offline` von der Administration beschaffen und seine Dateien auf einem vertrauenswürdigen lokalen Rechner zusammenhalten. Bei erreichbaren Paketquellen vorbereiten und den Rechner für die tatsächliche Wiederherstellung vom Netz trennen. Im Notfall nicht auf einen unvorbereiteten Rechner angewiesen sein.

| Plattform | Vorbereitung und Start |
|---|---|
| Windows 10/11 | Gesamten Ordner lokal entpacken und `start-html.bat` öffnen. Beim ersten Start können WSL, Ubuntu, ein Linux-Konto und ein Neustart erforderlich sein; jeden Neustart separat freigeben lassen. |
| macOS | [Homebrew](https://brew.sh) vorher selbst installieren. Als regulärer Benutzer `start-html.command` öffnen oder `bash start-html.sh` ausführen; fehlende Pakete können installiert werden. |
| Debian / Ubuntu | Im Offline-Ordner `bash start-html.sh` ausführen. Fehlendes Python oder `ssss` kann mit Administratorrechten aus Paketquellen installiert werden. |

Prüfen, dass der Dienst startet und sich die lokale Browserseite öffnet. Der Starter zeigt eine vollständige `127.0.0.1`-Adresse mit temporärem Port und Pfad je Lauf. Adresse nur auf demselben Rechner öffnen, vertraulich behandeln und Starterfenster offen lassen. Die direkt geöffnete HTML-Datei zeigt lediglich Anweisungen. Unter macOS/Linux startet `bash start-html.sh --no-browser` ohne automatisches Öffnen des Browsers. Der lokale Dienst ersetzt nicht die physische Absicherung des Rechners.

## Öffnung und Wiederherstellung

1. Gemeinsam Öffnungsanlass, Notfallkontakt, vorgesehenes Konto, Satz-ID und Bereich prüfen. Herkunft jedes Briefs kontrollieren und sicherstellen, dass genügend unterschiedliche Teile vorliegen.
2. Den vorbereiteten Rechner vom Netz trennen, unberechtigte Einblicke verhindern und Aufzeichnungen abschalten. Dem [Schnellstart](START-HIER.md) folgen: Sprache und Bereich wählen und alle Zeichen des ersten Teils einschließlich Prüfsumme und aller `~`-Blöcke eingeben.
3. Genau die angezeigte Anzahl unterschiedlicher Teile eingeben. Das Formular prüft passenden Satz, Bereich und Format; der lokale Dienst setzt den Wert zusammen. Bei Fehlern Originalbriefe prüfen und Eingaben korrigieren. Andere Felder bleiben beim Bearbeiten erhalten; Sprach- oder Bereichswechsel, **Leeren**, Verlassen der Seite oder erfolgreiche Wiederherstellung leert sie.
4. **Jetzt anzeigen** nur wählen, wenn dies sicher ist. Das Ergebnis wird 60 Sekunden nach erfolgreicher Wiederherstellung geleert. Nach Gebrauch früher leeren. Bildschirm nicht fotografieren und Anteile nicht protokollieren oder über Chat, E-Mail, Tickets oder Cloud-Dienste senden.

Als Terminalalternative im Offline-Ordner `python3 recover.py` in einem privaten lokalen Terminal ohne Umleitung ausführen. Fehlt `ssss-combine`, kann der Voraussetzungen-Installer aufgerufen werden. Teile werden verdeckt abgefragt; angezeigten Satz, Bereich und Schwelle prüfen. `REVEAL` zeigt das Ergebnis; Leerzeichen zwischen den Markierungen erhalten. Danach Terminal schließen und den Terminalverlauf berücksichtigen.

## Ergebnis prüfen und verwenden

Für Master das dokumentierte Vaultwarden-Konto und den zugehörigen Server verwenden. Einen wiederhergestellten TOTP-Einrichtungsschlüssel nur in den laut Verfahren vertrauenswürdigen Authenticator übernehmen; einen 2FA-Wiederherstellungscode nur im dokumentierten Notfallverfahren einsetzen. Ersatz eines verbrauchten Einmalcodes veranlassen. Für Infrastruktur gelten das getrennte dokumentierte Konto und Verfahren.

Alle Leerzeichen im Passwort erhalten. Den Zugang durch das autorisierte Verfahren prüfen; aus Prüfsumme oder Anzeige allein keinen Erfolg ableiten. Eine Offline-KDBX-Kopie kann ein eigenes Passwort, eine Schlüsseldatei oder weitere Voraussetzungen haben: diese unabhängig prüfen. Der vorgesehene Dienst kann Netz benötigen; Verbindung nur am dafür vorgesehenen System gemäß Sicherheitsverfahren wiederherstellen und den Offline-Rechner nicht unnötig exponieren.

## Abschluss, Rückweg und Vorfallbehandlung

**Leeren** wählen, Browser schließen, im Starter Strg+C drücken und prüfen, dass der lokale Dienst beendet ist. Terminal schließen. Briefe vorschriftsgemäß getrennt aufbewahren oder erneut versiegeln. Beteiligte, Zeitpunkt, Anlass, Satz-ID und Ergebnis dokumentieren, aber keine Anteile, Zugangsdaten oder Bildschirmfotos. Zuständigen Kontakt informieren und verbrauchte Einmalcodes ersetzen.

Bei falschem Bereich oder Satz das Formular leeren und mit den richtigen Briefen neu beginnen; dadurch wird kein Konto verändert. Wurden Konto oder Faktor geändert, das dokumentierte autorisierte Wiederherstellungs- oder Rücksetzverfahren des jeweiligen Dienstes nutzen; dieses Werkzeug macht Kontoänderungen nicht rückgängig. Verlorene, offengelegte oder verdächtige Briefe melden. Ein neuer Satz macht den alten nicht ungültig: Für einen Widerruf zugrunde liegende Zugangsdaten ändern und neue Briefe verteilen.

Leeren oder Löschen ist keine sichere Löschung von Browserzustand, Terminalverlauf, Auslagerung, Backups, Snapshots oder Druckwarteschlangen. Bei möglichen Kopien und offengelegten Zugangsdaten das Vorfallverfahren befolgen. Den vollständigen Klartextsatz niemals in Backups oder Protokollen ablegen.

## Fehlersuche

- **Datei fehlt:** gesamten Offline-Ordner erneut kopieren und Starter, HTML, `recover.py` und Voraussetzungsskripte zusammenhalten.
- **Voraussetzungen fehlen:** bei erreichbaren Paketquellen vorbereiten; Debian/Ubuntu kann sudo oder Root erfordern, macOS ein vorab installiertes Homebrew. Unter Windows WSL und Ubuntu einschließlich eines separat freigegebenen etwaigen Neustarts fertig einrichten.
- **Kein Browser oder keine Seite:** Starter geöffnet lassen und seine vollständige angezeigte Adresse auf demselben Rechner öffnen. Direktes Öffnen der HTML-Datei stellt nichts wieder her. Unter Linux benötigt automatisches Öffnen eine grafische Sitzung.
- **Ungültige Teile oder Fehlschlag:** Bereich, Satz-ID, unterschiedliche Anteils-IDs, Format und alle Zeichen einschließlich Prüfsumme und `~`-Blöcken prüfen. Echtheit separat prüfen. Bleibt das Problem bestehen, zuständige Administration ohne Offenlegung von Anteilen kontaktieren.
- **Ergebnis verschwunden:** Der Browser leert es 60 Sekunden nach erfolgreicher Wiederherstellung. Falls nötig das autorisierte Verfahren wiederholen; Schutzmaßnahmen nicht deaktivieren und das Geheimnis nicht aufzeichnen.
