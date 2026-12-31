"""Pick and launch the browser used for the local Spatha settings app."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import i18n
except ImportError:
    i18n = None

APP_URL = "http://127.0.0.1:8765/"
CONFIG_DIR = Path.home() / ".config/spatha-app"
BROWSER_FILE = CONFIG_DIR / "browser"
PWA_ID_PATH = CONFIG_DIR / "pwa-id"
PROFILE_ROOT = CONFIG_DIR / "browser-profiles"

# id, fallback label, binaries, kind
CANDIDATES = (
    ("firefox-pwa", "Firefox (App-Fenster)", ("firefoxpwa",), "pwa"),
    ("firefox", "Firefox", ("firefox",), "firefox"),
    ("chromium", "Chromium", ("chromium", "chromium-browser"), "chromium"),
    ("chrome", "Google Chrome", ("google-chrome-stable", "google-chrome"), "chromium"),
    ("brave", "Brave", ("brave-browser", "brave"), "chromium"),
    ("opera", "Opera", ("opera", "opera-stable"), "chromium"),
    ("vivaldi", "Vivaldi", ("vivaldi-stable", "vivaldi"), "chromium"),
    ("edge", "Microsoft Edge", ("microsoft-edge-stable", "microsoft-edge"), "chromium"),
    ("xdg", "Standardbrowser des Systems", ("xdg-open",), "xdg"),
)
LABEL_KEYS = {
    "firefox-pwa": "browser_firefox_pwa",
    "xdg": "browser_system",
}


def _label(ident: str, fallback: str) -> str:
    key = LABEL_KEYS.get(ident)
    if i18n is None or not key:
        return fallback
    return i18n.translate(key)


def _which(names: tuple[str, ...]) -> str | None:
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    return None


def pwa_id() -> str:
    try:
        return PWA_ID_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def available() -> list[dict]:
    found = []
    for ident, label, names, kind in CANDIDATES:
        binary = _which(names)
        if not binary:
            continue
        if kind == "pwa" and not pwa_id():
            continue
        found.append({"id": ident, "label": _label(ident, label), "binary": binary, "kind": kind})
    return found


def read_choice() -> str:
    try:
        return BROWSER_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def write_choice(ident: str) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    BROWSER_FILE.write_text(ident + "\n", encoding="utf-8")


def find_choice(ident: str) -> dict | None:
    for item in available():
        if item["id"] == ident:
            return item
    return None


def choose_browser(force: bool = False) -> dict | None:
    current = find_choice(read_choice())
    if current and not force:
        return current
    options = available()
    if not options:
        return None
    if not (os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY")):
        chosen = options[0]
        write_choice(chosen["id"])
        return chosen

    from PyQt6.QtWidgets import (
        QApplication,
        QDialog,
        QDialogButtonBox,
        QLabel,
        QListWidget,
        QListWidgetItem,
        QVBoxLayout,
    )

    app = QApplication.instance() or QApplication(sys.argv)
    dialog = QDialog()
    dialog.setWindowTitle("Spatha X 65K")
    dialog.resize(420, 360)
    layout = QVBoxLayout(dialog)
    prompt = i18n.translate("browser_prompt") if i18n is not None else "Welchen Browser soll die Einstellungsseite öffnen?"
    layout.addWidget(QLabel(prompt))
    listing = QListWidget()
    selected = 0
    current_id = current["id"] if current else ""
    for index, item in enumerate(options):
        row = QListWidgetItem(item["label"])
        row.setData(256, item["id"])
        listing.addItem(row)
        if item["id"] == current_id:
            selected = index
    listing.setCurrentRow(selected)
    layout.addWidget(listing)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
    )
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    listing.itemDoubleClicked.connect(lambda _item: dialog.accept())
    if dialog.exec() != QDialog.DialogCode.Accepted:
        return None
    item = listing.currentItem()
    if item is None:
        return None
    ident = str(item.data(256))
    chosen = find_choice(ident)
    if chosen is None:
        return None
    write_choice(chosen["id"])
    return chosen


def _profile(ident: str) -> Path:
    path = PROFILE_ROOT / ident
    path.mkdir(parents=True, exist_ok=True)
    return path


def launch(choice: dict) -> None:
    kind = choice["kind"]
    binary = choice["binary"]
    if kind == "pwa":
        os.execv(binary, [binary, "site", "launch", pwa_id()])
    if kind == "firefox":
        profile = str(_profile("firefox"))
        os.execv(binary, [binary, "--no-remote", "--profile", profile, "--new-window", APP_URL])
    if kind == "chromium":
        profile = str(_profile(choice["id"]))
        os.execv(
            binary,
            [
                binary,
                f"--user-data-dir={profile}",
                "--no-first-run",
                "--no-default-browser-check",
                "--class=SpathaX65K",
                f"--app={APP_URL}",
            ],
        )
    os.execv(binary, [binary, APP_URL])


def close_windows() -> None:
    ident = pwa_id()
    if ident:
        subprocess.run(
            ["pkill", "-f", "--", f"--pwa {ident}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    if PROFILE_ROOT.exists():
        subprocess.run(
            ["pkill", "-f", "--", str(PROFILE_ROOT)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
