#!/usr/bin/env python3
"""HID backend for the local Spatha X 65K settings app."""

from __future__ import annotations

import json
import math
import time
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import Any

spatha_ctl = SourceFileLoader("spatha_ctl", str(Path.home() / ".local/bin/spatha-ctl")).load_module()

DPI_MIN = 100
DPI_MAX = 65000
POLLING_HZ = (125, 250, 500, 1000)
DEBOUNCE_MS = (0, 4, 8, 12, 16, 20, 24, 28, 32)
POWER_OFF = {
    0: "1 Minute",
    1: "2 Minuten",
    2: "3 Minuten",
    3: "5 Minuten",
    4: "10 Minuten",
    255: "Nie",
}
DOCK_INDICATORS = {
    0: "Abfragerate",
    1: "DPI",
    2: "Profil",
    3: "Akku",
    4: "Intelligente Signalerkennung",
    255: "Aus",
}
SIGNAL_LEVELS = {
    0: "poor",
    1: "average",
    2: "good",
    3: "excellent",
}
CHARGE_LIGHTING = {
    0: "Aktuelle Beleuchtung beibehalten",
    1: "Batteriemodus",
    255: "Aus",
}
PAD_PRESETS = (
    (0, "ROG Whetstone", "/img/pads/whetstone.png", (28, 52, 22)),
    (1, "ROG Sheath", "/img/pads/sheath.png", (28, 52, 22)),
    (7, "ROG Scabbard", "/img/pads/scabbard.png", (28, 52, 22)),
    (8, "ROG Strix Edge", "/img/pads/strix.png", (28, 52, 22)),
    (10, "Balteus Qi", "/img/pads/balteus-qi.png", (26, 50, 32)),
    (11, "Balteus", "/img/pads/balteus.png", (26, 50, 32)),
    (12, "ROG Scabbard II", "/img/pads/scabbard2.png", (28, 52, 22)),
    (13, "Sheath Gundam", "/img/pads/sheath-gundam.png", (28, 52, 22)),
)
PAD_K = {value: k_low for value, _label, _image, k_low in PAD_PRESETS}
LIGHT_MODES = {
    0x00: "Statisch",
    0x01: "Pulsierend",
    0x02: "Farbwechsel",
    0x03: "Regenbogen",
    0x04: "Reagierend",
    0x05: "Komet",
    0x06: "Batteriemodus",
    0xF0: "Aus",
}
ZONES = (
    (0, "ROG Logo"),
    (1, "Scrollrad"),
    (2, "Seite"),
)
# Gear Link p728 endurance tables: remaining mAh by percent, then current by lighting.
_REMAINING_MAH = (
    0, 1.44, 4.28, 7.15, 10.01, 12.88, 15.73, 18.59, 21.39, 24.19,
    26.88, 29.67, 32.44, 35.33, 38.12, 41.34, 44.23, 47.02, 50.35, 52.74,
    55.63, 58.4, 61.29, 64.19, 66.91, 69.74, 72.56, 75.53, 78.36, 81.23,
    84.2, 87.07, 89.96, 92.8, 95.72, 98.55, 101.5, 104.35, 107.28, 110.06,
    113.02, 115.81, 118.69, 121.6, 124.44, 127.27, 130.18, 133.03, 135.9, 138.79,
    141.65, 144.49, 147.35, 150.22, 153.06, 155.97, 158.79, 161.68, 164.53, 167.36,
    170.22, 173.06, 175.94, 178.77, 181.66, 184.54, 187.4, 190.33, 193.21, 196.07,
    198.87, 201.77, 204.68, 207.58, 210.45, 213.31, 216.17, 219.01, 221.81, 224.63,
    227.51, 230.45, 233.3, 236.17, 239.03, 241.88, 244.75, 247.6, 250.47, 253.33,
    256.21, 259.06, 261.92, 264.8, 267.64, 270.52, 273.37, 276.24, 279.08, 281.95,
    285,
)
_CURRENT_OFF = {125: 2.61, 250: 2.73, 500: 3.0, 1000: 3.01}
_CURRENT_LIT = {
    "logo": {
        125: (3.03, 3.14, 3.29, 3.4, 3.51, 3.68, 3.85, 4.02, 4.19, 4.36),
        250: (3.15, 3.26, 3.41, 3.56, 3.71, 3.86, 4.02, 4.17, 4.31, 4.44),
        500: (3.31, 3.47, 3.59, 3.74, 3.89, 4.06, 4.23, 4.39, 4.53, 4.67),
        1000: (3.35, 3.49, 3.62, 3.78, 3.93, 4.1, 4.26, 4.41, 4.56, 4.71),
    },
    "scroll": {
        125: (3.11, 3.35, 3.67, 4, 4.32, 4.69, 5.06, 5.25, 5.51, 5.76),
        250: (3.25, 3.54, 3.82, 4.16, 4.49, 4.76, 5.04, 5.31, 5.61, 5.91),
        500: (3.34, 3.66, 3.98, 4.32, 4.65, 4.97, 5.3, 5.62, 5.86, 6.1),
        1000: (3.36, 3.69, 4.05, 4.37, 4.69, 5.03, 5.36, 5.7, 5.92, 6.14),
    },
    "side": {
        125: (4.02, 4.99, 5.98, 7.01, 8.03, 9.26, 10.48, 11.09, 12.07, 13.04),
        250: (4.12, 5.15, 6.17, 7.17, 8.17, 9.4, 10.64, 11.24, 12.24, 13.24),
        500: (4.3, 5.28, 6.31, 7.35, 8.39, 9.6, 10.82, 11.42, 12.42, 13.41),
        1000: (4.32, 5.33, 6.4, 7.41, 8.42, 9.66, 10.89, 11.51, 12.47, 13.43),
    },
    "logo+scroll": {
        125: (3.11, 3.63, 4.15, 4.67, 5.18, 5.75, 6.32, 6.61, 6.98, 7.34),
        250: (3.29, 3.75, 4.29, 4.78, 5.26, 5.76, 6.26, 6.75, 7.11, 7.46),
        500: (3.59, 4.01, 4.52, 4.97, 5.42, 6.02, 6.63, 6.93, 7.3, 7.66),
        1000: (3.63, 4.1, 4.57, 5.03, 5.49, 6.08, 6.66, 6.96, 7.33, 7.69),
    },
    "logo+side": {
        125: (4.03, 5.21, 6.48, 7.64, 8.79, 10.24, 11.69, 12.41, 13.55, 14.69),
        250: (4.27, 5.48, 6.61, 7.76, 8.91, 10.36, 11.81, 12.54, 13.68, 14.81),
        500: (4.49, 5.74, 6.89, 8.03, 9.17, 10.62, 12.06, 12.79, 13.93, 14.93),
        1000: (4.45, 5.71, 6.92, 8.06, 9.2, 10.65, 12.09, 12.82, 13.96, 14.99),
    },
    "scroll+side": {
        125: (4.33, 5.67, 6.92, 8.19, 9.46, 10.84, 12.22, 13.6, 14.52, 15.44),
        250: (4.65, 5.99, 7.14, 8.36, 9.58, 10.96, 12.35, 13.73, 14.66, 15.58),
        500: (4.75, 6.05, 7.35, 8.59, 9.82, 11.19, 12.55, 13.91, 14.93, 15.83),
        1000: (4.76, 6.02, 7.36, 8.61, 9.86, 11.22, 12.58, 13.94, 14.91, 15.88),
    },
    "all-unified": {
        125: (4.79, 7.05, 9.19, 11.37, 13.54, 16.11, 18.68, 19.96, 22.05, 24.13),
        250: (5.01, 7.17, 9.35, 11.51, 13.66, 16.21, 18.77, 20.04, 22.18, 24.32),
        500: (5.33, 7.55, 9.62, 11.75, 13.88, 16.44, 19, 20.28, 22.4, 24.52),
        1000: (5.29, 7.45, 9.65, 11.78, 13.91, 16.47, 19.04, 20.33, 22.44, 24.55),
    },
    "all-zoned": {
        125: (4.59, 6.02, 7.41, 8.85, 10.28, 11.88, 13.48, 14.78, 16.17, 17.55),
        250: (4.74, 6.11, 7.58, 9.03, 10.47, 12.07, 13.68, 14.98, 16.34, 17.7),
        500: (5.02, 6.49, 7.82, 9.27, 10.72, 12.31, 13.9, 15.2, 16.6, 17.91),
        1000: (5.06, 6.44, 7.85, 9.32, 10.79, 12.39, 13.99, 15.29, 16.64, 17.99),
    },
}
_ZONE_NAMES = {0: "logo", 1: "scroll", 2: "side"}

BUTTONS = (
    ("left", "Linke Taste", "MB1", 0x01F0, "top"),
    ("right", "Rechte Taste", "MB2", 0x01F1, "top"),
    ("middle", "Scrollrad-Klick", "MB3", 0x01F2, "top"),
    ("dpi-down", "DPI herunterschalten", "MB11", 0x01F4, "top"),
    ("dpi-up", "DPI hochschalten", "MB10", 0x01F3, "top"),
    ("dpi-cycle", "DPI-Schalter", "MB12", 0x01E6, "top"),
    ("scroll-up", "Nach oben scrollen", "WU", 0x01E8, "top"),
    ("scroll-down", "Nach unten scrollen", "WD", 0x01E9, "top"),
    ("back", "Zurück", "MB4", 0x01EA, "side"),
    ("forward", "Vor", "MB5", 0x01EB, "side"),
    ("sniper", "Zielfokus", "MB6", 0x01EC, "side"),
    ("mute", "MB7", "MB7", 0x01ED, "side"),
    ("mb8", "MB8", "MB8", 0x01EE, "side"),
    ("mb9", "MB9", "MB9", 0x01EF, "side"),
)

def _keyboard_actions() -> tuple[tuple[int, str], ...]:
    letters = tuple((0x04 + i, chr(ord("A") + i)) for i in range(26))
    digits = tuple((0x1E + i, str(i + 1)) for i in range(9)) + ((0x27, "0"),)
    fkeys = tuple((0x3A + i, f"F{i + 1}") for i in range(12)) + tuple((0x68 + i, f"F{i + 13}") for i in range(12))
    extras = (
        (0x2C, "Leertaste"),
        (0x28, "Enter"),
        (0x29, "Escape"),
        (0x2B, "Tab"),
        (0x2A, "Rücktaste"),
        (0x4C, "Entf"),
        (0x50, "Pfeil links"),
        (0x4F, "Pfeil rechts"),
        (0x52, "Pfeil hoch"),
        (0x51, "Pfeil runter"),
    )
    return letters + digits + fkeys + extras


ACTIONS = (
    ("Tastenfunktion", _keyboard_actions()),
    ("Mausfunktion", (
        (0x01F0, "Linksklick"),
        (0x01F1, "Rechtsklick"),
        (0x01F2, "Scrollrad-Klick"),
        (0x01E3, "Doppelklick"),
        (0x01E4, "Zurück"),
        (0x01E5, "Vor"),
        (0x01E6, "DPI-Schalter"),
        (0x01F3, "DPI hochschalten"),
        (0x01F4, "DPI herunterschalten"),
        (0x01E7, "Zielfokus"),
        (0x01E8, "Nach oben scrollen"),
        (0x01E9, "Nach unten scrollen"),
        (0x01C0, "Rapid Fire umschalten"),
        (0x01C1, "Rapid Fire halten"),
        (0x00FD, "SpeedShift"),
    )),
    ("Makro", ()),
    ("Multimedia", (
        (0x00F4, "Stumm"),
        (0x00F6, "Lauter"),
        (0x00F5, "Leiser"),
        (0x00F0, "Play/Pause"),
        (0x00F2, "Nächster Titel"),
        (0x00F3, "Vorheriger Titel"),
    )),
    ("Schnellzugriff", (
        (0x006F, "F20 DPI-Shift"),
        (0x0071, "F22 Discord-Mute"),
        (0x0073, "F24 Rapid-Click"),
    )),
)


def _open():
    return spatha_ctl.Spatha()


def _try_xfer(mouse, body: bytes) -> bytes | None:
    try:
        return _xfer(mouse, body, tries=3)
    except (OSError, TimeoutError, RuntimeError, IndexError):
        return None


def _xfer(mouse, body: bytes, tries: int = 6) -> bytes:
    last_error: Exception | None = None
    for _ in range(tries):
        try:
            data = mouse.xfer(body)
        except (OSError, TimeoutError, RuntimeError) as exc:
            last_error = exc
            time.sleep(0.05)
            continue
        if len(data) >= 3 and data[1] == body[0] and data[2] == body[1]:
            if len(body) < 3 or data[3] == body[2]:
                return data
        time.sleep(0.05)
    if last_error is not None:
        raise last_error
    raise TimeoutError(f"unerwartete Antwort für {body.hex()}")


_LAST_BATTERY: int | None = None
_LOW_STREAK = 0
_BATTERY_CACHE = Path.home() / ".cache/spatha-battery"
MACRO_PATH = Path.home() / ".config/spatha-app/macros.json"
MACRO_KEYS = (0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D)  # F13–F18
MACRO_LIMIT = len(MACRO_KEYS)


def _load_battery_cache() -> None:
    global _LAST_BATTERY
    try:
        value = int(_BATTERY_CACHE.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return
    if 1 <= value <= 100:
        _LAST_BATTERY = value


def _store_battery(percent: int) -> None:
    try:
        _BATTERY_CACHE.parent.mkdir(parents=True, exist_ok=True)
        _BATTERY_CACHE.write_text(str(percent), encoding="utf-8")
    except OSError:
        return


def _accept_battery(percent: int | None) -> int | None:
    """Keep the last plausible reading when a poll collapses to 0–2 %."""
    global _LAST_BATTERY, _LOW_STREAK
    if percent is None or percent < 1 or percent > 100:
        return _LAST_BATTERY
    sudden = (
        _LAST_BATTERY is not None
        and _LAST_BATTERY >= 20
        and percent <= 5
        and _LAST_BATTERY - percent >= 15
    )
    if sudden:
        _LOW_STREAK += 1
        if _LOW_STREAK < 3:
            return _LAST_BATTERY
    else:
        _LOW_STREAK = 0
    _LAST_BATTERY = percent
    _store_battery(percent)
    return percent


def load_macros() -> list[dict[str, Any]]:
    try:
        raw = json.loads(MACRO_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    items = raw.get("macros", raw) if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        return []
    macros: list[dict[str, Any]] = []
    for index, item in enumerate(items[:MACRO_LIMIT]):
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or f"Makro {index + 1}").strip() or f"Makro {index + 1}"
        lines = item.get("lines") or []
        if isinstance(lines, str):
            lines = lines.splitlines()
        clean = [str(line).strip() for line in lines if str(line).strip()]
        macros.append(
            {
                "id": index + 1,
                "name": name[:40],
                "lines": clean[:100],
                "code": MACRO_KEYS[index],
            }
        )
    return macros


def save_macros(payload: dict[str, Any]) -> list[dict[str, Any]]:
    items = payload.get("macros")
    if not isinstance(items, list):
        raise ValueError("Makroliste fehlt")
    if len(items) > MACRO_LIMIT:
        raise ValueError(f"Höchstens {MACRO_LIMIT} Makros")
    cleaned: list[dict[str, Any]] = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError("Ungültiges Makro")
        name = str(item.get("name") or f"Makro {index + 1}").strip() or f"Makro {index + 1}"
        lines = item.get("lines") or []
        if isinstance(lines, str):
            lines = lines.splitlines()
        clean_lines = []
        for line in lines:
            text = str(line).strip()
            if not text:
                continue
            parse_macro_line(text)
            clean_lines.append(text)
        if len(clean_lines) > 100:
            raise ValueError("Ein Makro darf höchstens 100 Schritte haben")
        cleaned.append({"name": name[:40], "lines": clean_lines})
    MACRO_PATH.parent.mkdir(parents=True, exist_ok=True)
    MACRO_PATH.write_text(json.dumps({"macros": cleaned}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return load_macros()


def parse_macro_line(line: str) -> dict[str, Any]:
    text = line.strip().lower()
    if text.startswith("wait ") or text.startswith("warte "):
        amount = text.split(None, 1)[1]
        delay = int(amount)
        if delay < 0 or delay > 5000:
            raise ValueError(f"Pause muss zwischen 0 und 5000 ms liegen: {line}")
        return {"delay_ms": delay}
    parts = [part for part in text.replace(" ", "").split("+") if part]
    if not parts:
        raise ValueError(f"Leerer Makroschritt: {line}")
    allowed_mods = {"ctrl", "shift", "alt", "super"}
    mods = parts[:-1]
    key = parts[-1]
    if any(mod not in allowed_mods for mod in mods):
        raise ValueError(f"Unbekannte Taste: {line}")
    if key not in MACRO_KEY_NAMES and key not in allowed_mods:
        raise ValueError(f"Unbekannte Taste: {line}")
    return {"mods": mods, "key": key}


MACRO_KEY_NAMES = {
    **{chr(ord("a") + i): True for i in range(26)},
    **{str(i): True for i in range(10)},
    **{f"f{i}": True for i in range(1, 13)},
    "enter": True,
    "esc": True,
    "tab": True,
    "space": True,
    "backspace": True,
    "delete": True,
    "left": True,
    "right": True,
    "up": True,
    "down": True,
}


def _macro_actions() -> tuple[tuple[int, str], ...]:
    return tuple((item["code"], item["name"]) for item in load_macros())


def _actions_payload() -> list[dict[str, Any]]:
    payload = []
    for group, items in ACTIONS:
        if group == "Makro":
            items = _macro_actions()
        payload.append({"group": group, "items": [{"code": code, "label": label} for code, label in items]})
    return payload


_load_battery_cache()


def _profile_dpi(profile: bytes) -> int | None:
    if len(profile) < 15 or profile[1] != 0x12 or profile[2] != 0x00:
        return None
    dpi = (profile[13] | (profile[14] << 8)) + 1
    if dpi < 100 or dpi > 65000:
        return None
    return dpi


def _firmware(profile: bytes) -> str:
    fw = profile[15:18]
    if len(fw) == 3 and all(((b >> 4) <= 9 and (b & 0x0F) <= 9) for b in fw):
        return f"{fw[2]:x}.{fw[1]:02x}.{fw[0]:02x}"
    return ""


def _action_label(code: int) -> str:
    preferred = ("Schnellzugriff", "Mausfunktion", "Multimedia", "Tastenfunktion", "Makro")
    groups = {name: items for name, items in ACTIONS}
    for name in preferred:
        items = _macro_actions() if name == "Makro" else groups.get(name, ())
        for value, label in items:
            if value == code:
                return label
    if code in (0, 0x01FF):
        return "Deaktivieren"
    return f"0x{code:04X}"


def light_status() -> dict[str, Any]:
    try:
        mouse = _open()
    except TimeoutError:
        if _LAST_BATTERY is not None:
            return {
                "connected": True,
                "battery": _LAST_BATTERY,
                "charging": False,
                "dpi": None,
                "profile": None,
            }
        return {
            "connected": False,
            "battery": None,
            "charging": False,
            "dpi": None,
            "profile": None,
        }
    except (OSError, FileNotFoundError):
        return {
            "connected": False,
            "battery": None,
            "charging": False,
            "dpi": None,
            "profile": None,
        }
    try:
        battery = _xfer(mouse, bytes([0x12, 0x07]))
        profile = _xfer(mouse, bytes([0x12, 0x00]))
        dpi = _profile_dpi(profile)
        if len(battery) < 11 or battery[1] != 0x12 or battery[2] != 0x07:
            raise RuntimeError("invalid battery reply")
        percent = _accept_battery(battery[5])
        return {
            "connected": True,
            "battery": percent,
            "charging": battery[10] > 0,
            "dpi": dpi,
            "profile": profile[4],
        }
    except (OSError, TimeoutError, RuntimeError, IndexError):
        return {
            "connected": True,
            "battery": _LAST_BATTERY,
            "charging": False,
            "dpi": None,
            "profile": None,
        }
    finally:
        mouse.close()


def remaining_range(
    battery: int | None,
    polling: int | None,
    lighting: list[dict[str, Any]] | None,
    zoned: bool,
) -> tuple[int, int] | None:
    """Gear Link remaining-time range for the Spatha X 65K."""
    if battery is None or polling is None or not lighting:
        return None
    percent = int(round(float(battery)))
    if percent < 0 or percent > 100 or len(_REMAINING_MAH) != 101:
        return None
    lit = [
        zone
        for zone in lighting
        if int(zone.get("mode", 0xF0)) != 0xF0 and int(zone.get("brightness", 0)) > 0
    ]
    if not lit:
        current = _CURRENT_OFF.get(int(polling))
    else:
        brightness = max(int(zone.get("brightness", 0)) for zone in lit)
        index = min(9, max(0, math.ceil(brightness / 10) - 1))
        if len(lit) >= 3:
            key = "all-zoned" if zoned else "all-unified"
        else:
            areas = {int(zone.get("zone", -1)) for zone in lit}
            key = "+".join(_ZONE_NAMES[area] for area in (0, 1, 2) if area in areas)
        row = _CURRENT_LIT.get(key, {}).get(int(polling))
        current = row[index] if row else None
    if not current:
        return None
    hours = 0.814 * _REMAINING_MAH[percent] * (float(current) ** -0.943)
    return round(hours * 0.85), round(hours * 1.15)


def _lighting(mouse, zone: int) -> dict[str, Any]:
    data = _xfer(mouse, bytes([0x12, 0x03, zone]))
    mode = data[5]
    if mode not in LIGHT_MODES:
        mode = 0xF0
    return {
        "zone": zone,
        "mode": mode,
        "brightness": data[6],
        "color": [data[7], data[8], data[9]],
        "speed": data[13] if len(data) > 13 else 1,
    }


def _active_stage(profile: bytes, dpi_x: list[int], current_dpi: int | None) -> int:
    raw = profile[12] if len(profile) > 12 else 0
    if current_dpi is not None:
        if 1 <= raw <= len(dpi_x) and dpi_x[raw - 1] == current_dpi:
            return raw - 1
        if 0 <= raw < len(dpi_x) and dpi_x[raw] == current_dpi:
            return raw
        if current_dpi in dpi_x:
            return dpi_x.index(current_dpi)
    return max(0, min(len(dpi_x) - 1, raw - 1 if raw else 0))


def _dpi_stages(mouse) -> tuple[list[int], list[int]]:
    data = _xfer(mouse, bytes([0x12, 0x04, 0x02]))
    xs: list[int] = []
    ys: list[int] = []
    for i in range(4):
        off = 5 + i * 4
        xs.append((data[off] | (data[off + 1] << 8)) + 1)
        ys.append((data[off + 2] | (data[off + 3] << 8)) + 1)
    return xs, ys


def full_status() -> dict[str, Any]:
    try:
        mouse = _open()
    except (OSError, TimeoutError, FileNotFoundError):
        return {"connected": False}
    try:
        profile = _xfer(mouse, bytes([0x12, 0x00]))
        settings = _xfer(mouse, bytes([0x12, 0x04, 0x00]))
        battery = _xfer(mouse, bytes([0x12, 0x07]))
        lift = _xfer(mouse, bytes([0x12, 0x06]))
        motion = _xfer(mouse, bytes([0x12, 0x04, 0x04]))
        dpi_x, dpi_y = _dpi_stages(mouse)
        colors = mouse.read_dpi_colors()
        group0 = _xfer(mouse, bytes([0x12, 0x05, 0x00]))
        group1 = _xfer(mouse, bytes([0x12, 0x05, 0x01]))
        bindings = []
        for data in (group0, group1):
            for i in range(8):
                bindings.append(data[5 + i * 2] | (data[6 + i * 2] << 8))
        lighting = [_lighting(mouse, zone) for zone, _name in ZONES]
        zoned = _try_xfer(mouse, bytes([0x12, 0x00, 0x0D]))
        motion_dim = _try_xfer(mouse, bytes([0x12, 0x00, 0x0F]))
        signal = _try_xfer(mouse, bytes([0x12, 0x00, 0x0E]))
        smart = _try_xfer(mouse, bytes([0x12, 0x15]))
        dock = _try_xfer(mouse, bytes([0x12, 0x17]))
        calib = _try_xfer(mouse, bytes([0x12, 0x06, 0x00]))
        lod = _try_xfer(mouse, bytes([0x12, 0x06, 0x01]))
        glass = _try_xfer(mouse, bytes([0x12, 0x06, 0x02]))
        rate_raw = settings[13] & 0x07
        polling = POLLING_HZ[rate_raw] if rate_raw < len(POLLING_HZ) else rate_raw
        if len(battery) < 11 or battery[1] != 0x12 or battery[2] != 0x07:
            percent = _accept_battery(None)
        else:
            percent = _accept_battery(battery[5])
        remaining = remaining_range(
            percent,
            polling,
            lighting,
            bool(zoned and len(zoned) > 5 and zoned[5] == 1),
        )
        ordered = [
            bindings[0],
            bindings[1],
            bindings[2],
            bindings[3],
            bindings[4],
            bindings[5],
            bindings[6],
            bindings[7],
            bindings[8],
            bindings[9],
            bindings[12],
            bindings[13],
            bindings[14],
            bindings[15],
        ]
        buttons = []
        for (key, label, short, source, view), code in zip(BUTTONS, ordered):
            buttons.append(
                {
                    "id": key,
                    "label": label,
                    "short": short,
                    "source": source,
                    "view": view,
                    "action": code,
                    "action_label": _action_label(code),
                }
            )
        extras = [
            {
                "id": "side-3",
                "label": "Seite 3",
                "short": "S3",
                "source": None,
                "view": "side",
                "action": bindings[10],
                "action_label": _action_label(bindings[10]),
                "readonly": True,
            },
            {
                "id": "side-4",
                "label": "Seite 4",
                "short": "S4",
                "source": None,
                "view": "side",
                "action": bindings[11],
                "action_label": _action_label(bindings[11]),
                "readonly": True,
            },
        ]
        debounce = settings[15]
        if debounce not in DEBOUNCE_MS:
            debounce = min(DEBOUNCE_MS, key=lambda value: abs(value - debounce))
        return {
            "connected": True,
            "battery": percent,
            "charging": battery[10] > 0,
            "power_off": battery[6],
            "low_battery": battery[7],
            "dpi": dpi_x,
            "dpi_x": dpi_x,
            "dpi_y": dpi_y,
            "dpi_colors": [list(c) for c in colors],
            "active_stage": _active_stage(profile, dpi_x, _profile_dpi(profile)),
            "current_dpi": _profile_dpi(profile),
            "polling": polling,
            "angle_snapping": settings[17] == 0x01,
            "angle": int.from_bytes(settings[19:21], "little", signed=True) if len(settings) > 20 else 0,
            "debounce": debounce,
            "motion_sync": motion[5] == 0x01,
            "lift_off": lift[8],
            "profile": profile[4],
            "firmware": _firmware(profile),
            "lighting": lighting,
            "lighting_zoned": bool(zoned and len(zoned) > 5 and zoned[5] == 1),
            "remaining_min": (remaining[0] if remaining else None),
            "remaining_max": (remaining[1] if remaining else None),
            "buttons": buttons,
            "extra_buttons": extras,
            "actions": _actions_payload(),
            "macros": load_macros(),
            "power_off_options": [{"value": key, "label": label} for key, label in POWER_OFF.items()],
            "light_modes": [{"value": key, "label": label} for key, label in LIGHT_MODES.items()],
            "zones": [{"value": zone, "label": name} for zone, name in ZONES],
            "debounce_options": list(DEBOUNCE_MS),
            "full_charge_effect": battery[12] == 1 if len(battery) > 12 else False,
            "wake_on_motion": battery[13] == 1 if len(battery) > 13 else False,
            "charging_lighting": battery[14] if len(battery) > 14 else 0,
            "charging_lighting_options": [
                {"value": key, "label": label} for key, label in CHARGE_LIGHTING.items()
            ],
            "motion_dim": {
                "enabled": bool(motion_dim and len(motion_dim) > 5 and motion_dim[5] == 1),
                "brightness": motion_dim[6] if motion_dim and len(motion_dim) > 6 else 50,
            },
            "smart_battery": {
                "enabled": bool(smart and len(smart) > 5 and smart[5] == 1),
                "polling_index": smart[6] if smart and len(smart) > 6 else 0,
            },
            "dock": {
                "persistent": dock[5] if dock and len(dock) > 5 else 2,
                "triggered": dock[6] if dock and len(dock) > 6 else 4,
                "options": [{"value": key, "label": label} for key, label in DOCK_INDICATORS.items()],
            },
            "signal": SIGNAL_LEVELS.get(signal[5], "good") if signal and len(signal) > 5 else "good",
            "calibration": {
                "mode": calib[5] if calib and len(calib) > 5 else 255,
                "type": calib[5] if calib and len(calib) > 5 else 255,
                "material": calib[6] if calib and len(calib) > 6 else 255,
                "k_value": [calib[7], calib[8], calib[9]] if calib and len(calib) > 9 else [0, 0, 0],
                "height": calib[8] if calib and len(calib) > 8 else 0,
                "glass": bool(glass and len(glass) > 5 and glass[5] == 1),
                "lod_mode": lod[5] if lod and len(lod) > 5 else 0,
                "normal_lod": lod[6] if lod and len(lod) > 6 else 1,
                "lift": lod[7] if lod and len(lod) > 7 else 1,
                "drop": lod[8] if lod and len(lod) > 8 else 1,
                "manual_lod": lod[10] if lod and len(lod) > 10 else 1,
                "pads": [
                    {"value": value, "label": label, "image": image, "k_low": list(k_low)}
                    for value, label, image, k_low in PAD_PRESETS
                ],
            },
        }
    finally:
        mouse.close()


def _clamp_dpi(value: int) -> int:
    return max(DPI_MIN, min(DPI_MAX, int(value)))


def apply_settings(payload: dict[str, Any]) -> dict[str, Any]:
    mouse = _open()
    changed = False
    try:
        profile_now = _xfer(mouse, bytes([0x12, 0x00]))
        settings = _xfer(mouse, bytes([0x12, 0x04, 0x00]))
        battery = _xfer(mouse, bytes([0x12, 0x07]))
        lift = _xfer(mouse, bytes([0x12, 0x06]))
        motion = _xfer(mouse, bytes([0x12, 0x04, 0x04]))
        dpi_x, dpi_y = _dpi_stages(mouse)
        stage_now = _active_stage(profile_now, dpi_x, _profile_dpi(profile_now))
        colors_now = mouse.read_dpi_colors()
        group0 = _xfer(mouse, bytes([0x12, 0x05, 0x00]))
        group1 = _xfer(mouse, bytes([0x12, 0x05, 0x01]))
        bindings_now = []
        for data in (group0, group1):
            for i in range(8):
                bindings_now.append(data[5 + i * 2] | (data[6 + i * 2] << 8))
        lighting_now = [_lighting(mouse, zone) for zone, _name in ZONES]
        motion_dim_now = _try_xfer(mouse, bytes([0x12, 0x00, 0x0F]))
        smart_now = _try_xfer(mouse, bytes([0x12, 0x15]))
        dock_now = _try_xfer(mouse, bytes([0x12, 0x17]))
        calib_now = _try_xfer(mouse, bytes([0x12, 0x06, 0x00]))
        lod_now = _try_xfer(mouse, bytes([0x12, 0x06, 0x01]))
        glass_now = _try_xfer(mouse, bytes([0x12, 0x06, 0x02]))
        ordered_now = [
            bindings_now[0], bindings_now[1], bindings_now[2], bindings_now[3],
            bindings_now[4], bindings_now[5], bindings_now[6], bindings_now[7],
            bindings_now[8], bindings_now[9], bindings_now[12], bindings_now[13],
            bindings_now[14], bindings_now[15],
        ]

        if "profile" in payload:
            profile = int(payload["profile"])
            if profile < 0 or profile > 4:
                raise ValueError("Profil muss zwischen 1 und 5 liegen")
            if profile != profile_now[4]:
                mouse.xfer(bytes([0x50, 0x02, profile]))
                changed = True
        if "dpi" in payload or "dpi_x" in payload:
            xs = payload.get("dpi_x") or payload.get("dpi") or dpi_x
            colors = payload.get("dpi_colors") or [None, None, None, None]
            for i, dpi in enumerate(xs[:4]):
                color = None
                if i < len(colors) and colors[i] is not None:
                    color = tuple(int(c) & 0xFF for c in colors[i][:3])
                dpi = _clamp_dpi(dpi)
                if dpi != dpi_x[i] or (color is not None and color != colors_now[i]):
                    mouse.set_dpi_stage(i, dpi, color)
                    changed = True
        if "active_stage" in payload:
            stage = int(payload["active_stage"])
            if stage < 0 or stage > 3:
                raise ValueError("DPI-Stufe muss zwischen 1 und 4 liegen")
            if stage != stage_now:
                mouse.set_active_stage(stage)
                changed = True
        if "polling" in payload:
            hz = int(payload["polling"])
            if hz not in POLLING_HZ:
                raise ValueError("Polling muss 125, 250, 500 oder 1000 Hz sein")
            rate_raw = settings[13] & 0x07
            current_hz = POLLING_HZ[rate_raw] if rate_raw < len(POLLING_HZ) else rate_raw
            if hz != current_hz:
                mouse.set_polling(hz)
                changed = True
        if "angle_snapping" in payload:
            wanted = bool(payload["angle_snapping"])
            if wanted != (settings[17] == 0x01):
                mouse.xfer(bytes([0x51, 0x31, 0x06, 0x00, 0x01 if wanted else 0x00]))
                changed = True
        if "angle" in payload:
            wanted = int(payload["angle"])
            if wanted < -30 or wanted > 30:
                raise ValueError("Winkel muss zwischen -30° und 30° liegen")
            current = int.from_bytes(settings[19:21], "little", signed=True) if len(settings) > 20 else 0
            if wanted != current:
                mouse.xfer(bytes([0x51, 0x31, 0x0B, 0x00]) + int(wanted).to_bytes(2, "little", signed=True))
                changed = True
        if "debounce" in payload:
            wanted = int(payload["debounce"])
            if wanted not in DEBOUNCE_MS:
                raise ValueError("Debounce muss 0 bis 32 ms in 4-ms-Schritten sein")
            if wanted != settings[15]:
                mouse.xfer(bytes([0x51, 0x31, 0x05, 0x00, wanted]))
                changed = True
        if "motion_sync" in payload:
            wanted = bool(payload["motion_sync"])
            if wanted != (motion[5] == 0x01):
                mouse.xfer(bytes([0x51, 0x31, 0x12, 0x00, 0x01 if wanted else 0x00]))
                changed = True
        if "bindings" in payload:
            current_map = {src: code for (_k, _l, _s, src, _v), code in zip(BUTTONS, ordered_now)}
            for item in payload["bindings"]:
                source = int(item["source"])
                action = int(item["action"])
                if current_map.get(source) != action:
                    mouse.set_binding(source, action)
                    changed = True
        if "lighting" in payload:
            light = payload["lighting"]
            zone = int(light.get("zone", 3))
            mode = int(light.get("mode", 0))
            brightness = max(0, min(100, int(light.get("brightness", 80))))
            color = [int(c) & 0xFF for c in (light.get("color") or [255, 0, 0])[:3]]
            speed = int(light.get("speed", 1))
            targets = [0, 1, 2] if zone == 3 else [zone]
            write_zone = 3 if zone == 3 else zone
            current = lighting_now[targets[0]]
            if (
                mode != current["mode"]
                or brightness != current["brightness"]
                or color != current["color"]
                or speed != current.get("speed", 1)
                or any(
                    mode != lighting_now[target]["mode"]
                    or brightness != lighting_now[target]["brightness"]
                    or color != lighting_now[target]["color"]
                    for target in targets
                )
            ):
                if zone == 3:
                    mouse.set_lighting(3, mode, brightness, (color[0], color[1], color[2]), speed=speed)
                else:
                    mouse.set_lighting(write_zone, mode, brightness, (color[0], color[1], color[2]), speed=speed)
                changed = True
        power_keys = (
            "power_off",
            "low_battery",
            "full_charge_effect",
            "wake_on_motion",
            "charging_lighting",
        )
        if any(key in payload for key in power_keys):
            power_off = int(payload.get("power_off", battery[6]))
            low_battery = int(payload.get("low_battery", battery[7]))
            full_charge = 1 if payload.get("full_charge_effect", battery[12] == 1 if len(battery) > 12 else False) else 0
            wake = 1 if payload.get("wake_on_motion", battery[13] == 1 if len(battery) > 13 else False) else 0
            charging_lighting = int(payload.get("charging_lighting", battery[14] if len(battery) > 14 else 0))
            if power_off not in POWER_OFF:
                raise ValueError("Ungültige Abschaltzeit")
            if charging_lighting not in CHARGE_LIGHTING:
                raise ValueError("Ungültige Ladebeleuchtung")
            low_battery = max(0, min(50, low_battery))
            current_full = battery[12] if len(battery) > 12 else 0
            current_wake = battery[13] if len(battery) > 13 else 0
            current_charge = battery[14] if len(battery) > 14 else 0
            if (
                power_off != battery[6]
                or low_battery != battery[7]
                or full_charge != current_full
                or wake != current_wake
                or charging_lighting != current_charge
            ):
                mouse.xfer(
                    bytes(
                        [
                            0x51,
                            0x37,
                            0x00,
                            0x00,
                            power_off,
                            0x00,
                            low_battery,
                            0x00,
                            full_charge,
                            wake,
                            charging_lighting,
                        ]
                    )
                )
                changed = True
        if "motion_dim" in payload:
            dim = payload["motion_dim"]
            enabled = 1 if dim.get("enabled") else 0
            brightness = max(0, min(100, int(dim.get("brightness", 50))))
            current_enabled = 1 if motion_dim_now and len(motion_dim_now) > 5 and motion_dim_now[5] == 1 else 0
            current_brightness = motion_dim_now[6] if motion_dim_now and len(motion_dim_now) > 6 else 50
            if enabled != current_enabled or (enabled and brightness != current_brightness):
                mouse.xfer(bytes([0x51, 0x39, 0x00, 0x00, enabled, brightness, brightness, brightness]))
                changed = True
        if "smart_battery" in payload:
            smart = payload["smart_battery"]
            enabled = bool(smart.get("enabled"))
            polling_index = int(smart.get("polling_index", 0))
            if polling_index < 0 or polling_index > 3:
                raise ValueError("Ungültige Energiespar-Abfragerate")
            current_enabled = bool(smart_now and len(smart_now) > 5 and smart_now[5] == 1)
            current_index = smart_now[6] if smart_now and len(smart_now) > 6 else 0
            if enabled != current_enabled or (enabled and polling_index != current_index):
                low = int(payload.get("low_battery", battery[7]))
                mouse.xfer(bytes([0x51, 0x43, 0x00, 0x00, low if enabled else 0, polling_index if enabled else 0]))
                changed = True
        if "dock" in payload:
            dock = payload["dock"]
            persistent = int(dock.get("persistent", dock_now[5] if dock_now and len(dock_now) > 5 else 2))
            triggered = int(dock.get("triggered", dock_now[6] if dock_now and len(dock_now) > 6 else 4))
            if persistent not in DOCK_INDICATORS or triggered not in DOCK_INDICATORS:
                raise ValueError("Ungültige Dock-Anzeige")
            current_persistent = dock_now[5] if dock_now and len(dock_now) > 5 else None
            current_triggered = dock_now[6] if dock_now and len(dock_now) > 6 else None
            if persistent != current_persistent or triggered != current_triggered:
                mouse.xfer(bytes([0x51, 0x38, 0x00, 0x00, persistent, triggered]))
                changed = True
        if "calibration" in payload:
            calib = payload["calibration"]
            if "glass" in calib:
                wanted = 1 if calib["glass"] else 0
                current = 1 if glass_now and len(glass_now) > 5 and glass_now[5] == 1 else 0
                if wanted != current:
                    mouse.xfer(bytes([0x51, 0x35, 0x02, 0x00, wanted]))
                    changed = True
            if "material" in calib or "mode" in calib:
                mode = int(calib.get("mode", 0 if "material" in calib else (calib_now[5] if calib_now and len(calib_now) > 5 else 255)))
                material = int(calib.get("material", calib_now[6] if calib_now and len(calib_now) > 6 else 255))
                raw_k = calib.get("k_value")
                if isinstance(raw_k, (list, tuple)) and len(raw_k) >= 3:
                    k_value = [int(raw_k[0]) & 0xFF, int(raw_k[1]) & 0xFF, int(raw_k[2]) & 0xFF]
                elif material in PAD_K:
                    k_value = list(PAD_K[material])
                elif calib_now and len(calib_now) > 9:
                    k_value = [calib_now[7], calib_now[8], calib_now[9]]
                else:
                    k_value = [0, 0, 0]
                current_mode = calib_now[5] if calib_now and len(calib_now) > 5 else None
                current_material = calib_now[6] if calib_now and len(calib_now) > 6 else None
                current_k = [calib_now[7], calib_now[8], calib_now[9]] if calib_now and len(calib_now) > 9 else None
                if mode != current_mode or material != current_material or k_value != current_k:
                    mouse.xfer(bytes([0x51, 0x35, 0x00, 0x00, mode, material, k_value[0], k_value[1], k_value[2]]))
                    changed = True
            lod_keys = ("lod_mode", "lift", "drop", "normal_lod", "manual_lod")
            if any(key in calib for key in lod_keys) and lod_now:
                lod_mode = int(calib.get("lod_mode", lod_now[5]))
                normal_lod = int(calib.get("normal_lod", lod_now[6]))
                lift_v = int(calib.get("lift", lod_now[7]))
                drop_v = int(calib.get("drop", lod_now[8]))
                manual_lod = int(calib.get("manual_lod", lod_now[10] if len(lod_now) > 10 else 1))
                if (
                    lod_mode != lod_now[5]
                    or normal_lod != lod_now[6]
                    or lift_v != lod_now[7]
                    or drop_v != lod_now[8]
                    or manual_lod != (lod_now[10] if len(lod_now) > 10 else 1)
                ):
                    mouse.xfer(bytes([0x51, 0x35, 0x01, 0x00, lod_mode, normal_lod, lift_v, drop_v, 0, manual_lod]))
                    changed = True
        if "manual_calibration" in payload and payload["manual_calibration"]:
            mouse.xfer(bytes([0x51, 0x35, 0x01, 0x00, 0x02, 0x01, 0x01, 0x01, 0x00, 0x01]))
            changed = True
        if changed:
            mouse.save()
    finally:
        mouse.close()
    return full_status()
