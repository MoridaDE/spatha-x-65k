"""Language choice and string lookup for the Spatha app, tray, and dialogs."""

from __future__ import annotations

import json
import os
from pathlib import Path

CONFIG_DIR = Path.home() / ".config/spatha-app"
LANGUAGE_FILE = CONFIG_DIR / "language"

_CACHE: dict | None = None


def locales_path() -> Path:
    here = Path(__file__).resolve().parent
    share = here
    try:
        import paths

        share = paths.share_dir()
    except ImportError:
        pass
    for path in (
        here / "web" / "locales.json",
        share / "web" / "locales.json",
        here.parent / "web" / "locales.json",
        Path.home() / ".local/share/spatha-app/web/locales.json",
        Path("/usr/share/spatha-app/web/locales.json"),
        Path("/usr/local/share/spatha-app/web/locales.json"),
    ):
        if path.exists():
            return path
    return share / "web" / "locales.json"


def load_catalog() -> dict:
    global _CACHE
    if _CACHE is None:
        _CACHE = json.loads(locales_path().read_text(encoding="utf-8"))
    return _CACHE


def languages() -> list[dict]:
    return list(load_catalog().get("languages") or [])


def known_ids() -> set[str]:
    return {item["id"] for item in languages()}


def normalize(code: str) -> str:
    raw = (code or "").strip().replace("_", "-")
    if not raw:
        return ""
    lower = raw.lower()
    if lower in ("c", "posix"):
        return ""
    if lower.startswith("zh"):
        if any(part in lower for part in ("tw", "hk", "mo", "hant")):
            return "zh-Hant"
        return "zh-Hans"
    if lower.startswith("pt"):
        return "pt"
    if lower in ("nb", "nn", "no") or lower.startswith("nb-") or lower.startswith("nn-"):
        return "nb"
    if lower.startswith("he") or lower.startswith("iw"):
        return "he"
    if lower.startswith("in") and (lower == "in" or lower.startswith("in-")):
        return "id"
    base = lower.split("-", 1)[0]
    aliases = {"cz": "cs", "ua": "uk", "jp": "ja", "kr": "ko", "cn": "zh-Hans"}
    mapped = aliases.get(base, base)
    if mapped in known_ids():
        return mapped
    return ""


def system_language() -> str:
    for key in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = os.environ.get(key) or ""
        for part in value.split(":"):
            mapped = normalize(part.split(".", 1)[0])
            if mapped:
                return mapped
    try:
        from PyQt6.QtCore import QLocale

        mapped = normalize(QLocale.system().name())
        if mapped:
            return mapped
    except Exception:
        pass
    return "en"


def read_choice() -> str:
    try:
        value = LANGUAGE_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return "system"
    if value == "system" or value in known_ids():
        return value
    mapped = normalize(value)
    return mapped or "system"


def write_choice(choice: str) -> str:
    value = "system" if choice == "system" else (choice if choice in known_ids() else normalize(choice))
    if value != "system" and value not in known_ids():
        value = "system"
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    LANGUAGE_FILE.write_text(value + "\n", encoding="utf-8")
    return value


def resolved(choice: str | None = None) -> str:
    current = read_choice() if choice is None else choice
    if current == "system" or not current:
        return system_language()
    return current if current in known_ids() else system_language()


def translate(key: str, lang: str | None = None, **kwargs) -> str:
    catalog = load_catalog().get("strings") or {}
    code = resolved() if lang is None else lang
    text = (catalog.get(code) or {}).get(key)
    if text is None:
        text = (catalog.get("en") or {}).get(key)
    if text is None:
        text = (catalog.get("de") or {}).get(key, key)
    if kwargs:
        try:
            return str(text).format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return str(text)
    return str(text)


def status_payload() -> dict:
    choice = read_choice()
    return {
        "choice": choice,
        "resolved": resolved(choice),
        "system": system_language(),
        "languages": languages(),
    }
