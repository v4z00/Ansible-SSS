🇬🇧 [English](README.md) | 🇩🇪 [Deutsch](README.de.md)

# Ansible-SSS

[![CI (staging)](https://github.com/v4z00/Ansible-SSS/actions/workflows/ci.yml/badge.svg?branch=staging)](https://github.com/v4z00/Ansible-SSS/actions/workflows/ci.yml?query=branch%3Astaging)

Mit diesem Werkzeug können Vertrauenspersonen einen Zugang gemeinsam wiederherstellen. Jede Person erhält einen eigenen Brief. Wie viele Briefe für das Vaultwarden-Master-Passwort oder den getrennten Infrastrukturzugang nötig sind, legst du selbst fest. Der Master-Satz kann außerdem einen TOTP-Einrichtungsschlüssel oder 2FA-Wiederherstellungscode enthalten.

[![Herunterladen & Ausführen](https://img.shields.io/badge/Herunterladen_%26_Ausf%C3%BChren-ZIP-blue?style=for-the-badge)](https://github.com/v4z00/Ansible-SSS/archive/refs/heads/main.zip)

Für den Einzelbetrieb entpackst du die ZIP-Datei auf Debian und folgst [Auf Debian einrichten](#auf-debian-einrichten). Auf einem vorhandenen Ansible-Controller folgst du [Als Add-on einsetzen](#als-add-on-einsetzen).

## Inhalt

- [Wiederherstellung](#wie-eine-wiederherstellung-abläuft)
- [Einrichtung und sicherer Export](#auf-debian-einrichten)
- [Im Notfall](#im-notfall)
- [Controller-Integration](#als-add-on-einsetzen)
- [Architektur, Updates und Fehlersuche](#architektur-updates-und-fehlersuche)
- [Entwicklung](#entwicklung) · [Ökosystem](#ökosystem)

[Installation](INSTALL.de.md) · [Schnellstart](guides/START-HIER.md) · [Bedienungsanleitung](guides/BEDIENUNGSANLEITUNG.md).

## Wie eine Wiederherstellung abläuft

Beim Beispiel mit zwei von drei Anteilen treffen sich zwei der drei benannten Vertrauenspersonen mit ihren Briefen an einem Offline-Rechner. Sie öffnen die Wiederherstellungsseite, wählen dieselbe Kategorie und geben je einen Anteil aus ihrem Brief ein. Das Werkzeug prüft, ob die Anteile zum selben Satz gehören, und verifiziert das Ergebnis. Ein einzelner Brief reicht in diesem Beispiel nicht.

Der [Schnellstart](guides/START-HIER.md) ist für die Personen, die die Briefe öffnen. Die [Bedienungsanleitung](guides/BEDIENUNGSANLEITUNG.md) erklärt die Prüfung und Verwendung des Ergebnisses. Vor der Verteilung legt die Administration mit den [Vorlagen](examples/) das Quorum und die Empfänger fest.

**Version 0.1.2** ergänzt dieses Beispiel. Vorhandene Briefe und Offline-Werkzeuge bleiben verwendbar.

## Auf Debian einrichten

Verwende den Rechner, der die Briefe erzeugen soll. Wenn du die ZIP-Datei oben geladen hast, wechsle in das entpackte Verzeichnis `Ansible-SSS-main` und überspringe die ersten beiden Befehle. Prüfe `run.sh` und `setup.yml` vor dem Ausführen lokal.

```bash
git clone --branch main https://github.com/v4z00/Ansible-SSS.git
cd Ansible-SSS
sudo install -d -m 0700 /root/sss-config
sudo test -e /root/sss-config/config.yml || sudo install -m 0600 examples/config.yml.example /root/sss-config/config.yml
sudo test -e /root/sss-config/trustees.yml || sudo install -m 0600 examples/trustees.yml.example /root/sss-config/trustees.yml
sudoedit /root/sss-config/config.yml /root/sss-config/trustees.yml
```

Die beiden `install -m`-Befehle sind für die Ersteinrichtung. **Bei einem bestehenden System die privaten Originaldateien behalten.** Zur Migration die vorhandene Konfiguration und bisherige `treuhaender.yml` lokal an die beiden angegebenen Ziele kopieren (Eigentümer root, Modus 0600). Deutsche Feldnamen, bereits installierte Generator-Konfigurationen und vorhandene SSS1-/SSS2-Briefe bleiben lesbar.

Trag Kontakt, Aufbewahrungsorte und Freigabeanlässe ein. Vergib pro Bereich jede Nummer von 1 bis `shares` genau einmal. `false` heißt, die Person erhält in diesem Bereich keinen Teil. Die Beispiele beginnen jeweils mit 2 von 3. Erlaubt sind 2 bis 20 Teile und höchstens 1.000 mögliche Kombinationen je Bereich. Wähle `language: de` oder `en` und bestätige mit `confirmed: true`.

```bash
bash run.sh --check
bash run.sh
bash start-generator.sh --validate
bash start-generator.sh
```

Das Setup installiert bei Bedarf Ansible, Python und `ssss` und richtet `/root/rescue/SSS` lokal ein. `run.sh --check` setzt ein vorhandenes Ansible voraus. Vorschau und Setup stellen zuerst das vollständige Paket in einem privaten temporären Ordner unter `/root` zusammen und prüfen es dort samt Einstellungen und Python-Version. Das Setup installiert danach genau diese Dateien. Schlägt die Installation fehl, stellt es das bisherige Paket mit seiner Konfiguration wieder her. Nach einem Stromausfall dafür das Setup erneut starten. Setup und Generator können nicht gleichzeitig laufen. Der Generator benötigt Python ab 3.11 (Debian 12, Ubuntu 24.04). `--validate` und `--cleanup` installieren keine Pakete. Erzeuge die Briefe in einem privaten Terminal. Der Generator prüft jede zulässige Kombination, bevor er Briefe schreibt. Jede Person erhält nur ihren eigenen Brief. Für englische Briefe bei einem einzelnen Lauf genügt `bash start-generator.sh --lang en`.

### Export und automatisches Löschen

Alle Briefe zusammen ergeben einen vollständigen Schlüsselsatz im Klartext. Der Generator behält ihn nur während des Exports:

1. Ein Lauf schreibt einen versteckten `.work-`-Ordner (Modus 0700, Dateien 0600) unter `/root/rescue/SSS/ausgaben`, prüft jede Datei und sichert alles dauerhaft auf den Datenträger. Erst dann erhält der Satz seinen endgültigen Namen. Der Generator meldet `Created` und wartet. Einen `.work-`-Ordner nie verwenden.
2. Drucke die Briefe oder kopiere sie auf einen verschlüsselten Wechseldatenträger, zum Beispiel über ein zweites Root-Terminal. Kopiere bei Bedarf auch `manifest.json` als Nachweis. Die Datei enthält Namen und Einstellungen, aber keine Schlüsselteile.
3. Prüfe den Export und gib `EXPORTED` ein. Der Generator löscht den gesamten Ordner.

Auch bei Fehlern, Strg+C oder geschlossenem Terminal wird der Satz gelöscht. Erzeuge dann einen neuen. Nach Stromausfall, `SIGKILL` oder bei einem angehaltenen Prozess können Dateien liegen bleiben. Der Generator erstellt erst wieder einen Satz, wenn sie mit `--cleanup` entfernt sind. Nutze ein lokales Dateisystem: Lassen sich Verzeichnisänderungen nicht dauerhaft sichern, bricht der Generator ab.

**Nach dem Update von einer älteren Version** die Sätze früherer Läufe löschen. Prüfe vorher, ob alle Briefe verteilt sind. Der Befehl listet die Sätze auf und fragt nach:

```bash
bash start-generator.sh --cleanup
```

Bricht das Setup wegen einer zu alten Python-Version ab, führe im Checkout `sudo python3 files/generate.py --cleanup` aus.

### Backup-Ausschlüsse

Schließe `/root/rescue/SSS/ausgaben` von allen Dateisicherungen, Snapshot-Replikationen und Synchronisationen dieses Rechners aus. Dieses Projekt konfiguriert keine Backup-Software. Richte den Ausschluss dort ein und teste ihn. Ein Backup oder VM-Snapshot während des Exports kann alle Teile enthalten.

Das Löschen entfernt die Dateien aus dem Dateisystem. SSD-Zellen, vorhandene Snapshots, Backups und Druckwarteschlangen werden nicht überschrieben. Könnte ein früherer Satz in ein Backup gelangt sein, entferne ihn auch dort. Ist das nicht möglich, ändere die zugrunde liegenden Zugangsdaten und erzeuge neue Briefe. Nutze für den Generator einen verschlüsselten Datenträger.

## Im Notfall

Bereite den unabhängigen Wiederherstellungsrechner vorab vor. Vertrauenspersonen benötigen den gesamten Ordner `/root/rescue/SSS/offline` und die dokumentierte Tresorkopie. Browser und Terminal lesen die erforderliche Anzahl aus dem ersten Teil. Beim Korrigieren eines Teils behält der Browser die übrigen, bis die Wiederherstellung gelingt oder ihr **Leeren** wählt, Sprache oder Bereich wechselt oder die Seite verlasst. Prüft zur Abnahme Master-, Infrastruktur- und gegebenenfalls den separaten KDBX-Zugang. Alte Teile bleiben nach einem neuen Lauf gültig, solange sich die Zugangsdaten nicht ändern. [Schnellstart](guides/START-HIER.md) · [Bedienungsanleitung](guides/BEDIENUNGSANLEITUNG.md)

## Als Add-on einsetzen

Sichere auf einem Controller mit Allgm ab Version 0.8.1 die lokale `versions.txt` und füge diese beiden Zeilen einmal hinzu. Behalte die vorhandenen Moduleinträge und das leere Token-Feld am Zeilenende bei. Wenn der Controller signierte Releases prüft, hinterlege vorher die [Vertrauensregel für SSS](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md#deutsch) über den dafür vorgesehenen vertrauenswürdigen Weg.

```text
# addon=SSS
SSS|0.0.0|https://github.com/v4z00/Ansible-SSS.git|
```

Zeige im Controllerverzeichnis die Vorschau für die stabile Version an:

```bash
bin/control update-check --remote
```

Der Plan umfasst alle registrierten Module. Übernimm ihn nur, wenn er keine Konflikte oder Vertrauensfehler meldet und alle aufgeführten Änderungen beabsichtigt sind:

```bash
bin/control update-check --apply
bin/control module-versions
bin/control sss --help
```

Das Add-on liegt unter `playbooks/security/sss`. Private Eingaben bleiben unter `/root/sss-config`; fehlende Dateien kannst du anhand der mitgelieferten Beispiele anlegen. Prüfe das Setup mit `bin/control sss --check` und installiere die Wiederherstellungswerkzeuge lokal mit `bin/control sss --setup`. Erzeuge die Briefe separat in einem privaten Terminal.

## Entwicklung

Entwicklungsbranch ist `staging`. Git-Hooks mit `git config core.hooksPath .githooks` aktivieren. Für die Tests Python 3.11+, Node.js, Ansible und beide `ssss`-Programme installieren:

```bash
python3 -m unittest discover -s tests -v
ansible-playbook -i localhost, --connection local --syntax-check setup.yml
python3 .githooks/staging_manifest.py verify HEAD
```

Der Code ist mit KI-Unterstützung entstanden. Hinweise aus der Praxis sind willkommen. Bitte ausschließlich Beispieldaten in Issues posten. [MIT-Lizenz](LICENSE)

## Architektur, Updates und Fehlersuche

| Pfad | Zweck |
|---|---|
| `examples/` | Vorlagen für private Einstellungen und Vertrauenspersonen |
| `files/` | Generator, Wiederherstellung und Installationskomponenten |
| `setup.yml` | Lokales Ansible-Playbook |
| `guides/` | Anleitungen für Vertrauenspersonen in beiden Sprachen |
| `integration/` | Controller-Add-on |
| `tests/` | Automatisierte Prüfungen |

Für das Setup Debian-Familie, Python 3.11+, Administratorrechte und erreichbare Paketquellen verwenden. Voraussetzungen des Wiederherstellungsrechners vor dessen Netztrennung installieren. Die Konfiguration erfolgt über private YAML-Dateien, nicht über eine projektspezifische Umgebungsvariable. `DISPLAY` und `WAYLAND_DISPLAY` beeinflussen die grafische Wiederherstellung unter Linux.

Das ZIP ist ein veränderlicher `main`-Snapshot, kein authentifiziertes Release. Herkunft prüfen und, falls verfügbar, Prüfsumme oder Signatur mit einem unabhängig bezogenen Wert vergleichen, bevor es entpackt oder ausgeführt wird. Skripte prüfen. Für Updates private Konfiguration und installiertes Offline-Paket sicher sichern, neue Quellen prüfen, Setup wiederholen und Wiederherstellung mit berechtigten Vertrauenspersonen testen. Bei Installationsfehlern stellt das Setup den alten Stand wieder her; nach Unterbrechung Setup erneut starten. Die Rücksicherung eines gesicherten Pakets ist manuell und widerruft keine Anteile: bei Kompromittierung Zugangsdaten ändern. Private Dateien nie mit Beispielen überschreiben.

Fehlt bei der Vorschau Ansible, dieses vor `--check` installieren. Bei ungültigen Eingaben Eigentümer und Rechte prüfen. Verweigert der Generator wegen liegengebliebener Sätze den Start, vor `--cleanup` die Verteilung prüfen. Siehe [Installation und Fehlersuche](INSTALL.de.md).

## Ökosystem

| Projekt | Aufgabe |
|---|---|
| [Ansible-Allgm](https://github.com/v4z00/Ansible-Allgm/blob/main/README.de.md) | Controller-Basis, Inventar und signierte Updates |
| [Ansible-Homelab](https://github.com/v4z00/Ansible-Homelab/blob/main/README.de.md) | Ergänzende Infrastrukturrollen für den Controller |
| [Ansible-TUI](https://github.com/v4z00/Ansible-TUI/blob/main/README.de.md) | Terminaloberfläche, Katalog und Aufträge |
| [Ansible-SSS](README.de.md) | Geheimnisteilung als eigenes Projekt oder Add-on |
| [Windows-Core-DC](https://github.com/v4z00/Windows-Core-DC/blob/main/README.de.md) | PowerShell-Werkzeuge für Domänencontroller |
| [V4Z00-Mail-Relay](https://github.com/v4z00/V4Z00-Mail-Relay/blob/main/README.de.md) | SMTP-Relay mit Postfix und Compose (WIP) |
