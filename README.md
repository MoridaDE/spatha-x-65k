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
Rechtsklick-Menü, DPI-Anzeige, Browserwahl beim ersten Start, Sprache nach
System mit Umschaltung in der App und im Tray. Version 1.3.0 bringt Pakete
für Shelly/CachyOS, Debian, RPM und ein AUR-Rezept. Gear Link von Asus ist
offiziell nur für Windows und macOS gedacht. Vollständig KI-generiert
(Cursor Agent), Feedback durch Morida.

</details>

## Why this rebuild exists

ASUS Gear Link is the official settings app for this mouse. The Gear Link FAQ
dated 12 November 2026 lists only Windows 10, Windows 11, and macOS. Gear Link
Companion is a Windows `setup.exe`. The Spatha X 65K product page lists Windows
10 and 11. ASUS does not ship a public Linux version.

Gear Link is also a Chromium web app. This rebuild runs locally:

- Settings live at `http://127.0.0.1:8765/`. The first launch asks which
  browser to use, including Firefox, Chromium, Chrome, Brave, Opera, Vivaldi,
  Edge, or the system default.
- Every settings area is local: buttons, SpeedShift, performance, lighting,
  calibration, power, dock.
- The tray shows the battery level. Left-click opens the app. Right-click opens
  the menu with settings, refresh, close window, choose browser, language, and quit.
- The interface follows the system language and can be changed in the app or the
  tray menu. The interface is available in languages such as German, English,
  French, Spanish, Italian, Portuguese, Dutch, Polish, Russian, Ukrainian,
  Czech, Slovak, Hungarian, Romanian, Swedish, Danish, Norwegian, Finnish,
  Turkish, Greek, Japanese, Korean, Chinese, Arabic, Hebrew, Hindi,
  Indonesian, Vietnamese, Thai, and several more European languages.
- A short DPI overlay appears when the DPI changes.
- Macros and button helpers run locally on the machine.

## Features

- HID access to `0b05:1de0` (wireless/dock; the udev rule also keeps the wired IDs ready)
- Local settings app: button assignment, performance, lighting, calibration, power, dock
- Remaining-time estimate and battery level
- Tray icon with the percentage on the symbol
- Right-click menu: open settings, refresh now, close window, choose browser, language, quit
- Language follows the system and can be changed in the app or the tray menu
- First launch asks which browser should open the settings
- DPI overlay in the bottom-right corner
- Local macros
- systemd user services, desktop launchers, udev rule

## Requirements

- Linux with KDE Plasma / a StatusNotifier host
- Python 3.11+, PyQt6, python-evdev
- For the DPI overlay: Qt 6 QML and KDE LayerShell
- A browser: Firefox, Chromium, Chrome, Brave, Opera, Vivaldi, Edge, or the
  system default. Optional `firefoxpwa` for a Firefox app window.
- udev `uaccess` for hidraw and the mouse events (see `packaging/`)

## Installation

Ready-made packages are on the
[v1.3.0 release](https://github.com/MoridaDE/spatha-x-65k/releases/tag/v1.3.0).
The packages install the udev rule and enable the user services. Unplug and
plug the mouse back in after the first package install.

### CachyOS / Arch, including Shelly

```bash
shelly install standard ./spatha-x-65k-1.3.0-1-any.pkg.tar.zst
# or: sudo pacman -U ./spatha-x-65k-1.3.0-1-any.pkg.tar.zst
```

Build the same package from a checkout:

```bash
cd packaging/arch
makepkg -si
# or: shelly build --install
```

### AUR

The AUR recipe is `packaging/aur/PKGBUILD`. After the package is on the AUR:

```bash
shelly install aur spatha-x-65k
```

Until then, build the recipe from the release assets or from this repository.

### Debian / Ubuntu

```bash
sudo apt install ./spatha-x-65k_1.3.0_all.deb
```

### Fedora / RPM

```bash
sudo dnf install ./spatha-x-65k-1.3.0-1.*.rpm
```

### From source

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

The first `spatha-open` asks which browser to use and stores the choice in
`~/.config/spatha-app/browser`. Change it later from the tray menu or with
`spatha-open --choose-browser`.

The app is then at `http://127.0.0.1:8765/`.

## Usage

| Action | Result |
|---|---|
| Left-click the tray | Open settings |
| Right-click the tray | Menu with settings, refresh, close window, choose browser, language, quit |
| DPI button on the mouse | Short DPI overlay |
| `spatha-ctl` | Read settings on the command line |
| `spatha-open --choose-browser` | Choose the browser again |

Config: `~/.config/spatha-app/` (`macros.json`, `browser`, `language`, optional `pwa-id`).
`language` is `system` or a language id such as `de` or `en`.

## Screenshots

Tray icon with the battery percentage:

![Tray icon](docs/screenshots/tray.png)

Right-click menu:

![Tray menu](docs/screenshots/tray-menu.png)

Browser choice on first launch:

![Browser choice](docs/screenshots/browser.png)

DPI overlay:

![DPI overlay](docs/screenshots/dpi.png)

Button assignment, top view:

![Button assignment](docs/screenshots/assign.png)

Button assignment, side view:

![Side buttons](docs/screenshots/assign-side.png)

SpeedShift:

![SpeedShift](docs/screenshots/speed.png)

Performance:

![Performance](docs/screenshots/performance.png)

Lighting:

![Lighting](docs/screenshots/lighting.png)

Calibration:

![Calibration](docs/screenshots/calibration.png)

Power:

![Power](docs/screenshots/power.png)

Dock:

![Dock](docs/screenshots/dock.png)

The mouse pictures are original contour sketches of the Spatha X, drawn for
this repository. Dock, calibration, and pad pictures are sketches as well.
ASUS / Gear Link product photos and graphics are not part of this repository.

## Layout

```
src/backend.py          HID status and settings for the local app
src/server.py           local server on 127.0.0.1:8765
src/tray.py             Plasma tray and right-click menu
src/browser.py          browser detection, first-launch choice, and window close
src/i18n.py             system language, stored choice, and string lookup
src/paths.py            user and system install locations
src/spatha-open         opens the settings in the chosen browser
src/spatha-ctl          HID tool
src/spatha-hotkeys      button helpers and macros
src/spatha-dpi-osd      DPI overlay
src/osd.qml             overlay for the DPI display
web/                    local UI
docs/screenshots/       tray, browser choice, and settings pages
packaging/              udev, systemd --user, .desktop, Arch, AUR, Debian, RPM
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
