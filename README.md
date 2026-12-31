# Spatha X 65K (Linux / KDE)

Local Linux app for the **ASUS ROG Spatha X 65K**. It reads and writes the mouse
settings over HID and shows battery, DPI, and a Plasma tray menu.

> ## 100% AI-generated
>
> **Development, implementation, protocol work, and this documentation were
> created entirely by an AI (Cursor Agent).** There is no hand-written application
> code — only requirements, testing, and feedback by **Morida**. Please treat the
> project accordingly (review, security, support).

<details>
<summary>Deutsch (Kurzfassung)</summary>

Nachbau für die Spatha X 65K unter Linux: lokale Einstellungsseite, Tray mit
Rechtsklick-Menü, DPI-Anzeige. Gear Link von Asus ist offiziell nur für Windows
und macOS gedacht. Vollständig KI-generiert (Cursor Agent), Feedback durch Morida.

</details>

## Why this rebuild exists

ASUS Gear Link is the official settings app for this mouse. The Gear Link FAQ
dated 12 November 2026 lists only Windows 10, Windows 11, and macOS. Gear Link
Companion is a Windows `setup.exe`. The Spatha X 65K product page lists Windows
10 and 11. ASUS does not ship a public Linux version.

Gear Link is also a Chromium web app. This rebuild runs locally:

- Settings live at `http://127.0.0.1:8765/` and open in Firefox, as a Firefox
  PWA, or in another browser.
- Every settings area is local: buttons, SpeedShift, performance, lighting,
  calibration, power, dock.
- The tray shows the battery level. Left-click opens the app. Right-click opens
  the menu with settings, refresh, close window, and quit.
- A short DPI overlay appears when the DPI changes.
- Macros and button helpers run locally on the machine.

## Features

- HID access to `0b05:1de0` (wireless/dock; the udev rule also keeps the wired IDs ready)
- Local settings app: button assignment, performance, lighting, calibration, power, dock
- Remaining-time estimate and battery level
- Tray icon with the percentage on the symbol
- Right-click menu: open settings, refresh now, close window, quit
- DPI overlay in the bottom-right corner
- Local macros
- systemd user services, desktop launchers, udev rule

## Requirements

- Linux with KDE Plasma / a StatusNotifier host
- Python 3.11+, PyQt6, python-evdev
- For the DPI overlay: Qt 6 QML and KDE LayerShell
- Firefox; optional `firefoxpwa` for the app window
- `curl` for the launcher helper
- udev `uaccess` for hidraw and the mouse events (see `packaging/`)

## Installation

```bash
git clone https://github.com/MoridaDE/spatha-x-65k.git
cd spatha-x-65k
pip install --user -r requirements.txt   # or distro packages: python-pyqt6, python-evdev
./install.sh
sudo cp packaging/72-spatha-x-65k.rules /etc/udev/rules.d/
sudo udevadm control --reload && sudo udevadm trigger
```

Then unplug and plug the mouse back in.

```bash
systemctl --user status spatha-app.service spatha-battery-tray.service
spatha-open
```

The app is then at `http://127.0.0.1:8765/`.

## Usage

| Action | Result |
|---|---|
| Left-click the tray | Open settings |
| Right-click the tray | Menu with settings, refresh, close window, quit |
| DPI button on the mouse | Short DPI overlay |
| `spatha-ctl` | Read settings on the command line |

Config: `~/.config/spatha-app/` (`macros.json`, optional `pwa-id`).

## Images

The public files contain original schematic drawings for the mouse, dock,
calibration, and pad picker. ASUS / Gear Link product photos and graphics are
not part of this repository. The settings themselves do not depend on these
drawings.

## Layout

```
src/backend.py          HID status and settings for the local app
src/server.py           local server on 127.0.0.1:8765
src/tray.py             Plasma tray and right-click menu
src/spatha-ctl          HID tool
src/spatha-hotkeys      button helpers and macros
src/spatha-dpi-osd      DPI overlay
src/osd.qml             overlay for the DPI display
web/                    local UI
packaging/              udev, systemd --user, .desktop
install.sh
```

## Sister projects

- [`mmx200-battery-tray`](https://github.com/MoridaDE/mmx200-battery-tray)
- [`8bitdo-2c-battery-tray`](https://github.com/MoridaDE/8bitdo-2c-battery-tray)

## License

MIT — see `LICENSE`.

## Disclaimer

Not official ASUS software. ASUS, ROG, Spatha, and Gear Link are trademarks of
their respective owners. HID behaviour may change with firmware. Use at your
own risk. This project does not flash firmware.
