🇬🇧 [English](INSTALL.md) | 🇩🇪 [Deutsch](INSTALL.de.md)

# Installation und Betrieb

[README](README.de.md) · [Schnellstart](guides/START-HIER.md) · [Bedienungsanleitung](guides/BEDIENUNGSANLEITUNG.md)

## Inhalt

- [Vorbereiten und beziehen](#vorbereiten-und-beziehen)
- [Konfigurieren](#konfigurieren)
- [Prüfen und installieren](#prüfen-und-installieren)
- [Erzeugen und exportieren](#erzeugen-und-exportieren)
- [Update, Rückweg und Diagnose](#update-rückweg-und-diagnose)
- [Controller-Add-on](#controller-add-on)

## Vorbereiten und beziehen

Verwende einen vertrauenswürdigen Rechner der Debian-Familie mit verschlüsseltem lokalem Dateisystem, Root- oder sudo-Rechten, Python 3.11+ und erreichbaren Paketquellen. Das Setup installiert Pakete und verändert den lokalen Rechner. Prüfe zuerst `run.sh`, `setup.yml` und die Skripte. Bereite den separaten Wiederherstellungsrechner und seine Voraussetzungen bei erreichbaren Paketquellen vor und trenne ihn zur Wiederherstellung vom Netz. Die erstmalige Windows-Vorbereitung kann einen Neustart erfordern; diesen separat abstimmen.

[main als ZIP herunterladen](https://github.com/v4z00/Ansible-SSS/archive/refs/heads/main.zip). Das ist ein veränderlicher Quellstand, kein authentifiziertes Release. Herkunft prüfen; falls verfügbar, Prüfsumme oder Signatur mit einem unabhängig vertrauenswürdig bezogenen Wert vergleichen. Vor dem Entpacken Archivinhalt auf unerwartete Pfade prüfen und in ein neues privates Verzeichnis entpacken. Keine unvertrauenswürdigen Dateien ausführen. Alternativ die öffentliche Quelle beziehen:

```bash
git clone --branch main https://github.com/v4z00/Ansible-SSS.git
cd Ansible-SSS
```

Beim ZIP stattdessen in das entpackte Verzeichnis `Ansible-SSS-main` wechseln. Für die öffentliche Quelle ist kein Token nötig.

## Konfigurieren

Vorhandene private Dateien nicht überschreiben. Zur Ersteinrichtung:

```bash
sudo install -d -m 0700 /root/sss-config
sudo test -e /root/sss-config/config.yml || sudo install -m 0600 examples/config.yml.example /root/sss-config/config.yml
sudo test -e /root/sss-config/trustees.yml || sudo install -m 0600 examples/trustees.yml.example /root/sss-config/trustees.yml
sudoedit /root/sss-config/config.yml /root/sss-config/trustees.yml
```

`sss.language` auf `en` oder `de` setzen, Kontakt, Orte und Zwecke ausfüllen und nach Prüfung `confirmed: true` setzen. `threshold` und `shares` getrennt für Master und Infrastruktur festlegen: 2–20 Teile und höchstens 1.000 mögliche Kombinationen je Bereich. Jede Nummer von 1 bis `shares` je Bereich genau einmal vergeben; `false` bedeutet kein Anteil. Die Vorlagen beginnen mit 2 von 3. Root als Eigentümer, Verzeichnis 0700 und Dateien 0600 verwenden; das Setup lehnt Symlinks und unsichere Dateien ab. Vorhandene deutsche Feldnamen und `treuhaender.yml` können an die privaten Pfade migriert werden, ohne die Originale zu überschreiben.

## Prüfen und installieren

Für `--check` muss Ansible bereits installiert sein; die Vorschau prüft einen vollständigen Kandidaten in einem privaten temporären Verzeichnis und ist kein vollständig netzfreier Test. Das normale Setup kann Ansible, Python und `ssss` über die Paketverwaltung installieren:

```bash
bash run.sh --check
bash run.sh
bash start-generator.sh --validate
```

Das Setup installiert das Paket unter `/root/rescue/SSS`; die Validierung prüft installierte Einstellungen ohne Paketinstallation. Setup und Generator laufen nicht gleichzeitig. Projektspezifische Umgebungsvariablen für diese Befehle gibt es nicht; unter Linux beeinflussen `DISPLAY` und `WAYLAND_DISPLAY` die grafische Wiederherstellung.

## Erzeugen und exportieren

Nur in einem privaten Terminal auf einem verschlüsselten lokalen Dateisystem ausführen. `/root/rescue/SSS/ausgaben` von Backups, Snapshots und Synchronisation ausschließen und die Ausschlüsse testen. Alle Briefe zusammen bilden einen vollständigen Schlüsselsatz im Klartext.

```bash
bash start-generator.sh
```

Für einen Lauf `bash start-generator.sh --lang de` oder `--lang en` verwenden. Der Generator prüft zulässige Kombinationen, erstellt ein privates `.work-`-Verzeichnis und benennt den endgültigen Satz erst nach dauerhaftem Schreiben. `.work-` nie verwenden. Nach `Created` jeden Brief sicher drucken oder kopieren, optional auch `manifest.json` (Namen und Einstellungen, keine Anteile). Export prüfen und `EXPORTED` eingeben, um den Satz zu löschen. Jede Person erhält nur den eigenen Brief. Fehler und Abbruch löschen ihn normalerweise; Stromausfall, `SIGKILL` oder ein angehaltener Prozess können Dateien hinterlassen.

Nach Prüfung der Verteilung verbliebene Sätze interaktiv auflisten und entfernen:

```bash
bash start-generator.sh --cleanup
```

Cleanup installiert keine Pakete. Ist Python für das Setup zu alt, im Checkout `sudo python3 files/generate.py --cleanup` verwenden. Löschen überschreibt keine SSD-Zellen, Snapshots, Backups oder Druckwarteschlangen. Gelangte Kopien nach Möglichkeit entfernen, sonst Zugangsdaten ändern und neue Briefe ausgeben. Neue Anteile allein widerrufen alte nicht.

## Update, Rückweg und Diagnose

Vor Prüfung und Installation eines Updates private Einstellungen und installiertes Paket sicher sichern. Bei Installationsfehlern stellt das Setup den vorherigen Stand wieder her; nach Stromausfall Setup wiederholen. Die Rücksicherung eines gesicherten Pakets erfolgt manuell unter Wahrung privater Eigentümer und Rechte. Vor Verteilung Master- und Infrastrukturzugang sowie gegebenenfalls separate KDBX-Voraussetzungen auf dem vorbereiteten Offline-Rechner testen; siehe [Bedienungsanleitung](guides/BEDIENUNGSANLEITUNG.md).

Findet die Vorschau Ansible nicht, zuerst installieren. Bei ungültigen Einstellungen Werte, Root-Eigentümer, exakte Rechte und Anteilszuordnung prüfen. Meldet der Generator verbliebene Sätze, vor Cleanup deren Verteilung prüfen. Lassen sich Verzeichnisänderungen nicht dauerhaft schreiben, ein lokales Dateisystem verwenden. Vertrauliche Ausgaben nicht in Tickets oder Protokolle übernehmen.

## Controller-Add-on

Ein vorhandener Allgm-Controller ab 0.8.1 kann das Projekt als Add-on installieren; es gibt keinen neuen Installer. `versions.txt` sichern, bei Bedarf die [Vertrauensregel für signierte Releases](https://github.com/v4z00/Ansible-Allgm/blob/main/descriptions/configurations/signed-releases.md#deutsch) über einen vertrauenswürdigen Kanal bereitstellen und einmal ergänzen:

```text
# addon=SSS
SSS|0.0.0|https://github.com/v4z00/Ansible-SSS.git|
```

Im Controllerverzeichnis `bin/control update-check --remote` ausführen. Der Plan umfasst alle Module: Erst nach Prüfung sämtlicher Änderungen und Beseitigung von Konflikten oder Vertrauensfehlern mit `bin/control update-check --apply` übernehmen. Mit `bin/control module-versions` und `bin/control sss --help` prüfen. `bin/control sss --check` zeigt das Setup vorab; `bin/control sss --setup` installiert das Paket. Briefe separat in einem privaten Terminal erzeugen.
