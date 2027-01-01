"""Install locations for the user copy and for system packages."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _first_existing(paths: list[Path]) -> Path | None:
    seen: set[str] = set()
    for path in paths:
        key = str(path)
        if not key or key in seen:
            continue
        seen.add(key)
        if path.exists():
            return path
    return None


def share_dir() -> Path:
    env = os.environ.get("SPATHA_SHARE")
    if env:
        return Path(env)
    candidates: list[Path] = []
    if (HERE / "web").is_dir():
        candidates.append(HERE)
    elif (HERE.parent / "web").is_dir():
        candidates.append(HERE.parent)
    candidates.extend(
        [
            Path.home() / ".local/share/spatha-app",
            Path("/usr/share/spatha-app"),
            Path("/usr/local/share/spatha-app"),
        ]
    )
    found = _first_existing(candidates)
    return found or (Path.home() / ".local/share/spatha-app")


def bin_dir() -> Path:
    env = os.environ.get("SPATHA_BIN")
    if env:
        return Path(env)
    for path in (
        Path.home() / ".local/bin",
        Path("/usr/bin"),
        Path("/usr/local/bin"),
    ):
        if (path / "spatha-ctl").exists() or (path / "spatha-open").exists():
            return path
    which = shutil.which("spatha-ctl") or shutil.which("spatha-open")
    if which:
        return Path(which).resolve().parent
    return Path.home() / ".local/bin"


def ctl_path() -> Path:
    env = os.environ.get("SPATHA_CTL")
    if env:
        return Path(env)
    found = _first_existing(
        [
            share_dir() / "spatha-ctl",
            bin_dir() / "spatha-ctl",
            Path.home() / ".local/bin/spatha-ctl",
            Path("/usr/bin/spatha-ctl"),
            Path("/usr/local/bin/spatha-ctl"),
        ]
    )
    return found or (bin_dir() / "spatha-ctl")


def open_path() -> Path:
    found = _first_existing(
        [
            bin_dir() / "spatha-open",
            Path.home() / ".local/bin/spatha-open",
            Path("/usr/bin/spatha-open"),
            Path("/usr/local/bin/spatha-open"),
        ]
    )
    which = shutil.which("spatha-open")
    if found:
        return found
    if which:
        return Path(which)
    return Path.home() / ".local/bin/spatha-open"


def qml_path() -> Path:
    found = _first_existing(
        [
            share_dir() / "osd.qml",
            HERE / "osd.qml",
            HERE.parent / "src" / "osd.qml",
            Path.home() / ".local/share/spatha-dpi-osd/osd.qml",
            Path("/usr/share/spatha-app/osd.qml"),
            Path("/usr/local/share/spatha-app/osd.qml"),
        ]
    )
    return found or (Path.home() / ".local/share/spatha-dpi-osd/osd.qml")


def add_share_to_path() -> Path:
    share = share_dir()
    for path in (HERE, share):
        text = str(path)
        if text not in sys.path:
            sys.path.insert(0, text)
    return share


def bootstrap_share() -> None:
    here = Path(sys.argv[0]).resolve().parent if sys.argv and sys.argv[0] else HERE
    candidates = [
        here,
        HERE,
        here.parent / "src",
        here.parent / "share" / "spatha-app",
        Path("/usr/share/spatha-app"),
        Path("/usr/local/share/spatha-app"),
        Path.home() / ".local/share/spatha-app",
    ]
    for path in candidates:
        if (path / "paths.py").exists():
            text = str(path)
            if text not in sys.path:
                sys.path.insert(0, text)
            return
