#!/usr/bin/env python3
"""Spatha X 65K tray: percent on the icon, DPI in the tooltip, click opens the app."""

from __future__ import annotations

import fcntl
import json
import os
import signal
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QAction, QColor, QFont, QIcon, QPainter, QPixmap
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon, QWidget

APP_URL = "http://127.0.0.1:8765/api/status?light=1"
PWA_ID_PATH = Path.home() / ".config/spatha-app/pwa-id"
LOCK_PATH = Path.home() / ".cache/spatha-tray.lock"
NOTIFY_LEVEL = 20
_LOCK_FH = None


def read_status() -> dict:
    try:
        with urllib.request.urlopen(APP_URL, timeout=1.5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        sys.path.insert(0, str(Path.home() / ".local/share/spatha-app"))
        import backend

        return backend.light_status()


def percent_icon(pct: int | None, connected: bool, charging: bool) -> QIcon:
    pm = QPixmap(64, 64)
    pm.fill(QColor(0, 0, 0, 0))
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    if not connected:
        fill = QColor("#6b6b6b")
    elif pct is None:
        fill = QColor("#c9a227")
    elif pct <= 20:
        fill = QColor("#c44536")
    elif charging:
        fill = QColor("#2f9e6b")
    else:
        fill = QColor("#3d8f5a")
    painter.setBrush(fill)
    painter.setPen(QColor("#f2f2f2"))
    painter.drawRoundedRect(3, 14, 48, 36, 7, 7)
    painter.drawRoundedRect(51, 24, 8, 16, 2, 2)
    font = QFont()
    font.setBold(True)
    font.setPixelSize(22 if pct is None or pct < 100 else 18)
    painter.setFont(font)
    painter.setPen(QColor("#ffffff"))
    label = "—" if (not connected or pct is None) else str(pct)
    painter.drawText(pm.rect().adjusted(0, 0, -8, 0), int(Qt.AlignmentFlag.AlignCenter), label)
    painter.end()
    return QIcon(pm)


def launch_app() -> None:
    subprocess.Popen(
        [str(Path.home() / ".local/bin/spatha-open")],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def close_settings() -> None:
    share = Path.home() / ".local/share/spatha-app"
    if str(share) not in sys.path:
        sys.path.insert(0, str(share))
    try:
        import browser
    except ImportError:
        browser = None
    if browser is not None:
        browser.close_windows()
        return
    try:
        pwa_id = PWA_ID_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        pwa_id = ""
    if not pwa_id:
        return
    subprocess.run(
        ["pkill", "-f", "--", f"--pwa {pwa_id}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )


def choose_browser() -> None:
    subprocess.Popen(
        [str(Path.home() / ".local/bin/spatha-open"), "--choose-browser"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def acquire_lock() -> bool:
    global _LOCK_FH
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    handle = open(LOCK_PATH, "a+", encoding="utf-8")
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        handle.close()
        return False
    handle.seek(0)
    handle.truncate()
    handle.write(str(os.getpid()))
    handle.flush()
    _LOCK_FH = handle
    return True


class TrayApp(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._warned = False
        self._low_reads = 0
        self._shown_percent: int | None = None
        self.tray = QSystemTrayIcon(self)
        self.tray.setObjectName("spatha-battery-tray")
        self.menu = QMenu()
        self.menu.setTitle("Spatha X 65K")
        # Keep every action alive. Local QAction objects are otherwise
        # collected and Plasma then shows an empty right-click menu.
        self.status = QAction("Spatha: …", self.menu)
        self.status.setEnabled(False)
        self.open_action = QAction("Einstellungen öffnen", self.menu)
        self.open_action.triggered.connect(launch_app)
        self.refresh_action = QAction("Jetzt aktualisieren", self.menu)
        self.refresh_action.triggered.connect(self.refresh)
        self.close_action = QAction("Fenster schließen", self.menu)
        self.close_action.triggered.connect(close_settings)
        self.browser_action = QAction("Browser wählen", self.menu)
        self.browser_action.triggered.connect(choose_browser)
        self.quit_action = QAction("Beenden", self.menu)
        # triggered passes a bool. quit_app must keep its default and close the window.
        self.quit_action.triggered.connect(lambda _checked=False: self.quit_app())
        self.menu.addAction(self.status)
        self.menu.addSeparator()
        self.menu.addAction(self.open_action)
        self.menu.addAction(self.refresh_action)
        self.menu.addAction(self.close_action)
        self.menu.addAction(self.browser_action)
        self.menu.addSeparator()
        self.menu.addAction(self.quit_action)
        # Plasma draws this menu itself. A second dialog made the first
        # right-click open a large window and the next click only the tray menu.
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self._activated)
        self.tray.setToolTip("Spatha X 65K")
        self.tray.setIcon(percent_icon(None, False, False))
        self.tray.show()
        self.timer = QTimer(self)
        self.timer.setInterval(4000)
        self.timer.timeout.connect(self.refresh)
        self.timer.start()
        QTimer.singleShot(0, self.refresh)

    def _activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            launch_app()

    def quit_app(self, close_window: bool = True) -> None:
        if close_window:
            close_settings()
        self.timer.stop()
        self.tray.hide()
        app = QApplication.instance()
        if app is not None:
            app.quit()

    def refresh(self) -> None:
        data = read_status()
        connected = bool(data.get("connected"))
        percent = data.get("battery")
        charging = bool(data.get("charging"))
        dpi = data.get("dpi")
        if isinstance(percent, int) and 1 <= percent <= 100:
            if (
                self._shown_percent is not None
                and self._shown_percent >= 20
                and percent <= 5
                and self._shown_percent - percent >= 15
            ):
                self._low_reads += 1
                if self._low_reads < 3:
                    percent = self._shown_percent
                else:
                    self._shown_percent = percent
            else:
                self._low_reads = 0
                self._shown_percent = percent
        elif self._shown_percent is not None:
            percent = self._shown_percent
        if not connected:
            text = "Spatha: nicht verbunden"
        else:
            parts = ["Spatha: verbunden"]
            if percent is not None:
                parts.append(f"{percent} %")
            if charging:
                parts.append("lädt")
            if dpi:
                parts.append(f"{dpi} DPI")
            text = " · ".join(parts)
        self.status.setText(text)
        self.tray.setToolTip(text)
        self.tray.setIcon(percent_icon(percent if isinstance(percent, int) else None, connected, charging))
        if connected and isinstance(percent, int) and not charging and percent <= NOTIFY_LEVEL and not self._warned:
            self.tray.showMessage("Spatha X 65K", f"Akku bei {percent} %", QSystemTrayIcon.MessageIcon.Warning, 8000)
            self._warned = True
        if charging or (isinstance(percent, int) and percent > NOTIFY_LEVEL):
            self._warned = False


def main() -> int:
    if not acquire_lock():
        return 0
    os.environ.setdefault("QT_QPA_PLATFORM", "wayland")
    QApplication.setDesktopFileName("spatha-battery-tray")
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("Spatha X 65K")
    app.setApplicationDisplayName("Spatha X 65K")
    tray_app = TrayApp()
    signal.signal(signal.SIGTERM, lambda *_: tray_app.quit_app(close_window=False))
    signal.signal(signal.SIGINT, lambda *_: tray_app.quit_app(close_window=False))
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
