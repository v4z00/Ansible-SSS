# Changelog / Änderungsverlauf

## s0.1.4 – 2026-12-15 – Plaintext key sets / Klartext-Schlüsselsätze

- The generator deletes the complete set after the confirmed export and after errors, Ctrl+C or a closed terminal.
- `start-generator.sh --cleanup` removes sets left by earlier versions. **Run it once after upgrading.** New sets are blocked while old output exists.
- The generator checks for Python 3.11 before asking for passwords. Older versions previously failed after writing the letters.
- `run.sh --check` now validates the private settings. `--validate` no longer installs packages.
- The macOS launcher no longer downloads an unpinned Homebrew installer. Install Homebrew beforehand.
- The README documents the backup exclusion for `/root/rescue/SSS/ausgaben`.

Existing letters and recovery kits remain valid.

- Der Generator löscht den vollständigen Satz nach bestätigtem Export sowie bei Fehlern, Strg+C oder geschlossenem Terminal.
- `start-generator.sh --cleanup` entfernt Sätze früherer Versionen. **Nach dem Update einmal ausführen.** Solange alte Ausgaben vorhanden sind, entsteht kein neuer Satz.
- Der Generator prüft vor der Passwortabfrage auf Python 3.11. Ältere Versionen brachen bisher erst nach dem Schreiben der Briefe ab.
- `run.sh --check` prüft jetzt die privaten Einstellungen. `--validate` installiert keine Pakete mehr.
- Der macOS-Starter lädt keinen ungepinnten Homebrew-Installer mehr herunter. Homebrew vorab installieren.
- Die README beschreibt den Backup-Ausschluss für `/root/rescue/SSS/ausgaben`.

Vorhandene Briefe und Notfallpakete bleiben gültig.

## 2026-12-06 – CI and dependencies / CI und Abhängigkeiten

CI checks repository Ruff settings and formatting. Weekly grouped dependency updates target staging.

CI prüft die Ruff-Regeln des Repositories und die Formatierung. Wöchentlich gruppierte Abhängigkeitsupdates zielen auf staging.

## s0.1.2 – 2026-12-04 – Continuous integration

CI checks Ubuntu and Debian 12/13, including the offline recovery tests.
Existing recovery kits require no update.

CI prüft Ubuntu und Debian 12/13 einschließlich der Offline-Wiederherstellung.
Vorhandene Notfallpakete benötigen kein Update.
