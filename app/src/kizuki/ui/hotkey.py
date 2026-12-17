"""Global hotkey through the Windows RegisterHotKey API (no extra library).
Default Ctrl+Alt+B (D-019; Ctrl+Alt+K is taken on the work PC, RISK-019). Changeable in Settings."""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import sys

from PySide6.QtCore import QAbstractNativeEventFilter, QObject, Signal

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x8, 0x4000
WM_HOTKEY = 0x0312
HOTKEY_ID = 0x4B5A  # "KZ"
DEFAULT = "Ctrl+Alt+B"
MODS = {"ctrl": MOD_CONTROL, "alt": MOD_ALT, "shift": MOD_SHIFT, "win": MOD_WIN, "meta": MOD_WIN}
NAMES = {MOD_CONTROL: "Ctrl", MOD_ALT: "Alt", MOD_SHIFT: "Shift", MOD_WIN: "Win"}


def parse(text: str):
    """'Ctrl+Alt+B' -> (mods, virtual key, normalised text). None if not a usable hotkey.
    Needs at least one of Ctrl / Alt / Win, and one letter, digit, Space or F1-F12."""
    parts = [p.strip() for p in (text or "").replace(" ", "").split("+") if p.strip()]
    if len(parts) < 2:
        return None
    mods = 0
    for p in parts[:-1]:
        m = MODS.get(p.lower())
        if m is None:
            return None
        mods |= m
    key = parts[-1].upper()
    if len(key) == 1 and (key.isascii() and key.isalnum()):
        vk = ord(key)
    elif key == "SPACE":
        vk, key = 0x20, "Space"
    elif key.startswith("F") and key[1:].isdigit() and 1 <= int(key[1:]) <= 12:
        vk = 0x70 + int(key[1:]) - 1
    else:
        return None
    if not mods & (MOD_CONTROL | MOD_ALT | MOD_WIN):
        return None
    order = [MOD_CONTROL, MOD_ALT, MOD_SHIFT, MOD_WIN]
    norm = "+".join([NAMES[m] for m in order if mods & m] + [key])
    return mods, vk, norm


class _Filter(QAbstractNativeEventFilter):
    def __init__(self, cb):
        super().__init__()
        self._cb = cb

    def nativeEventFilter(self, event_type, message):
        if event_type == b"windows_generic_MSG":
            msg = wt.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                self._cb()
                return True, 0
        return False, 0


class GlobalHotkey(QObject):
    pressed = Signal()

    def __init__(self, app, combo: str = DEFAULT):
        super().__init__()
        self.registered = False
        self.text = combo
        self._filter = None
        if sys.platform == "win32":
            self._filter = _Filter(self.pressed.emit)
            app.installNativeEventFilter(self._filter)
        self.set_combo(combo)

    def set_combo(self, combo: str) -> bool:
        """Register combo instead of the current one. On failure the old one is registered again."""
        parsed = parse(combo)
        if parsed is None:
            return False
        old = self.text if self.registered else None
        self.unregister()
        mods, vk, norm = parsed
        ok = sys.platform == "win32" and bool(
            ctypes.windll.user32.RegisterHotKey(None, HOTKEY_ID, mods | MOD_NOREPEAT, vk))
        if ok:
            self.registered, self.text = True, norm
            return True
        if old:
            self.set_combo(old)
        return False

    def unregister(self) -> None:
        if self.registered:
            ctypes.windll.user32.UnregisterHotKey(None, HOTKEY_ID)
            self.registered = False
