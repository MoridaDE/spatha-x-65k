# Spatha X 65K (Linux / KDE)

Lokale Linux-App für die **ASUS ROG Spatha X 65K**. Sie liest und schreibt die Einstellungen der Maus direkt über HID und zeigt Akku, DPI und ein Tray-Menü in Plasma.

> ## 100% KI-generiert
>
> Entwicklung, Umsetzung, Protokollarbeit und diese Dokumentation wurden vollständig von einer KI (Cursor Agent) erstellt. Handgeschriebener Anwendungscode gibt es nicht — nur Anforderungen, Tests und Rückmeldungen von **Morida**. Bitte das Projekt entsprechend behandeln (Review, Sicherheit, Support).

<details>
<summary>Deutsch (Kurzfassung)</summary>

Nachbau für die Spatha X 65K unter Linux: lokale Einstellungsseite, Tray mit Rechtsklick-Menü, DPI-Anzeige. Gear Link von Asus ist offiziell nur für Windows und macOS gedacht. Vollständig KI-generiert (Cursor Agent), Feedback durch Morida.

</details>

## Warum dieser Nachbau existiert

Asus Gear Link ist die offizielle Oberfläche für diese Maus. Die Gear-Link-FAQ vom 12.11.2026 nennt als Systeme nur Windows 10, Windows 11 und macOS. Gear Link Companion ist ein Windows-Setup. Die Produktseite der Spatha X 65K listet als System nur Windows 10 und 11. Eine öffentliche Linux-Version von Asus gibt es nicht.

Gear Link ist außerdem eine Web-App für Chromium-Browser. Dieser Nachbau läuft lokal:

- Die Einstellungen liegen unter `http://127.0.0.1:8765/` und öffnen sich in Firefox, als Firefox-PWA oder in einem anderen Browser.
- Alle Bereiche der Oberfläche sind lokal da: Tasten, SpeedShift, Leistung, Beleuchtung, Kalibrierung, Energie, Dock.
- Das Tray zeigt den Akkustand. Linksklick öffnet die App. Rechtsklick öffnet das Menü mit Einstellungen, Aktualisieren, Fenster schließen und Beenden.
- Eine kurze DPI-Anzeige erscheint bei einem DPI-Wechsel.
- Makros und Tastenhelfer laufen lokal auf dem Rechner.

## Features

- HID-Zugriff auf `0b05:1de0` (Funk/Dock; die Regel hält auch die verdrahteten IDs bereit)
- Lokale Einstellungs-App: Tastenzuweisung, Leistung, Beleuchtung, Kalibrierung, Energie, Dock
- Restzeit-Schätzung und Akkustand
- Tray mit Prozentzahl auf dem Symbol
- Rechtsklick-Menü: Einstellungen öffnen, Jetzt aktualisieren, Fenster schließen, Beenden
- DPI-OSD unten rechts
- Lokale Makros
- systemd-User-Dienste, Desktop-Starter, udev-Regel

## Requirements

- Linux mit KDE Plasma / einem StatusNotifier-Host
- Python 3.11+, PyQt6, python-evdev
- Für die DPI-Anzeige: Qt 6 QML und KDE LayerShell
- Firefox; optional `firefoxpwa` für das App-Fenster
- `curl` für den Starthelfer
- udev `uaccess` für hidraw und die Maus-Events (siehe `packaging/`)

## Installation

```bash
git clone https://github.com/MoridaDE/spatha-x-65k.git
cd spatha-x-65k
pip install --user -r requirements.txt   # oder Distro-Pakete: python-pyqt6, python-evdev
./install.sh
sudo cp packaging/72-spatha-x-65k.rules /etc/udev/rules.d/
sudo udevadm control --reload && sudo udevadm trigger
```

Danach die Maus neu anstecken.

```bash
systemctl --user status spatha-app.service spatha-battery-tray.service
spatha-open
```

Die App liegt dann unter `http://127.0.0.1:8765/`.

## Usage

| Aktion | Ergebnis |
|---|---|
| Linksklick auf das Tray | Einstellungen öffnen |
| Rechtsklick auf das Tray | Menü mit Einstellungen, Aktualisieren, Fenster schließen, Beenden |
| DPI-Taste an der Maus | kurze DPI-Anzeige |
| `spatha-ctl` | Einstellungen auf der Kommandozeile lesen |

Konfiguration: `~/.config/spatha-app/` (`macros.json`, optional `pwa-id`).

## Bilder

Die öffentlichen Dateien enthalten eigene Schemazeichnungen für Maus, Dock, Kalibrierung und Pad-Auswahl. Produktfotos und Grafiken von Asus bzw. Gear Link sind nicht Teil dieses Repositories. Die Einstellungen selbst hängen nicht an diesen Zeichnungen.

## Layout

```
src/backend.py          HID-Status und Einstellungen für die lokale App
src/server.py           lokaler Server auf 127.0.0.1:8765
src/tray.py             Plasma-Tray und Rechtsklick-Menü
src/spatha-ctl          HID-Werkzeug
src/spatha-hotkeys      Tastenhelfer und Makros
src/spatha-dpi-osd      DPI-Anzeige
src/osd.qml             Overlay für die DPI-Anzeige
web/                    lokale Oberfläche
packaging/              udev, systemd --user, .desktop
install.sh
```

## Sister projects

- [`mmx200-battery-tray`](https://github.com/MoridaDE/mmx200-battery-tray)
- [`8bitdo-2c-battery-tray`](https://github.com/MoridaDE/8bitdo-2c-battery-tray)

## License

MIT — siehe `LICENSE`.

## Disclaimer

Keine offizielle Asus-Software. Asus, ROG, Spatha und Gear Link sind Marken der jeweiligen Inhaber. HID-Verhalten kann sich mit der Firmware ändern. Nutzung auf eigene Gefahr. Dieses Projekt flasht keine Firmware.
