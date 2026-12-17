"""Global hotkey through the Windows RegisterHotKey API (no extra library). Default Ctrl+Alt+B (Ctrl+Alt+K is taken on the work PC, RISK-019)."""
from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import sys

from PySide6.QtCore import QAbstractNativeEventFilter, QObject, Signal

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x4000
WM_HOTKEY = 0x0312
HOTKEY_ID = 0x4B5A  # "KZ"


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

    def __init__(self, app, key: str = "B", mods: int = MOD_CONTROL | MOD_ALT):
        super().__init__()
        self.registered = False
        self.text = "Ctrl+Alt+" + key.upper()
        if sys.platform != "win32":
            return
        self._filter = _Filter(self.pressed.emit)
        app.installNativeEventFilter(self._filter)
        self.registered = bool(ctypes.windll.user32.RegisterHotKey(None, HOTKEY_ID, mods | MOD_NOREPEAT,
                                                                   ord(key.upper())))

    def unregister(self) -> None:
        if self.registered:
            ctypes.windll.user32.UnregisterHotKey(None, HOTKEY_ID)
            self.registered = False
