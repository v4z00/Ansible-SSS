# Changelog / Änderungsverlauf

## s0.1.6 – 2026-12-16 – Download and add-on guidance / Download und Add-on-Anleitung

The README links to the standalone source ZIP and explains how to preview and install the controller add-on. The catalog fallback title now matches the German title. Existing kits and letters require no action for these changes.

Die README verlinkt auf die Quell-ZIP für den Einzelbetrieb und erklärt Vorschau und Installation des Controller-Add-ons. Der Basistitel im Katalog entspricht jetzt dem deutschen Titel. Für vorhandene Notfallpakete und Briefe ist wegen dieser Änderungen nichts zu tun.

## 0.1.5 – 2026-12-16 – Safer setup, output and corrections / Sicherere Einrichtung, Ausgabe und Korrektur

- Setup validates the complete kit before changing the installed one. A failed installation restores the previous kit and configuration.
- A letter set appears under its final name only after every file has been checked and committed to disk. Incomplete sets stay in hidden `.work-` directories, which `--cleanup` also removes.
- Setup, generator and cleanup no longer run at the same time. Finish an open export before updating.
- The recovery page keeps the other shares while one is being corrected. Shares from different sets are rejected before anything is sent to the local service.

This version also contains the s0.1.4 changes below. Stable 0.1.4 does not include them. **After upgrading from stable 0.1.4, run `start-generator.sh --cleanup` once** when all letters have been distributed.

Run setup again to update the installed kit, then replace the offline copies given to trustees to use the new recovery page. Existing letters and offline copies remain valid.

- Das Setup prüft das vollständige Paket, bevor es das installierte ändert. Schlägt die Installation fehl, stellt es das bisherige Paket samt Konfiguration wieder her.
- Ein Briefsatz erhält seinen endgültigen Namen erst, wenn alle Dateien geprüft und dauerhaft gespeichert sind. Unvollständige Sätze bleiben in versteckten `.work-`-Ordnern, die `--cleanup` ebenfalls entfernt.
- Setup, Generator und Bereinigung laufen nicht mehr gleichzeitig. Einen offenen Export vor dem Update abschließen.
- Die Wiederherstellungsseite behält beim Korrigieren eines Teils die übrigen Teile. Teile aus verschiedenen Sätzen weist sie ab, bevor sie etwas an den lokalen Dienst sendet.

Diese Version enthält auch die unten genannten Änderungen aus s0.1.4. Im stabilen 0.1.4 fehlen sie. **Nach dem Update vom stabilen 0.1.4 einmal `start-generator.sh --cleanup` ausführen,** sobald alle Briefe verteilt sind.

Das Setup erneut ausführen, um das installierte Paket zu aktualisieren. Für die neue Wiederherstellungsseite danach die Offline-Kopien der Vertrauenspersonen ersetzen. Vorhandene Briefe und Offline-Kopien bleiben gültig.

## 0.1.4 – 2026-12-16

The Python generation and recovery tools are checked by Ruff and tested in CI on Ubuntu and Debian 12/13.

Die Python-Werkzeuge zur Erzeugung und Wiederherstellung werden mit Ruff geprüft und in der CI auf Ubuntu und Debian 12/13 getestet.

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
