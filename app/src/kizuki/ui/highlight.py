"""See-through highlight over a Teams chat-list row (approved Ask screen, part 2).

A Kizuki-owned, topmost, click-through window: clicks pass straight to Teams, it never takes focus,
and it fades after 6 seconds. Teams itself is not touched.
"""
from __future__ import annotations

import ctypes
import sys

from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

PAD, TIP_H = 4, 30
HWND_TOPMOST, SWP_NOACTIVATE, SWP_SHOWWINDOW = -1, 0x0010, 0x0040


class Highlight(QWidget):
    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                         Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.text = ""
        self._timer = QTimer(self, singleShot=True, timeout=self.hide)

    def point_at(self, rect, text: str = "Click it in Teams when you're ready", seconds: int = 6) -> None:
        """rect: (left, top, right, bottom) in physical screen pixels, from UI Automation."""
        self.text = text
        l, t, r, b = rect
        x, y, w, h = l - PAD, t - PAD, (r - l) + 2 * PAD, (b - t) + 2 * PAD + TIP_H
        self.show()
        if sys.platform == "win32":   # physical pixels, so DPI scaling can't shift the box
            ctypes.windll.user32.SetWindowPos(int(self.winId()), HWND_TOPMOST, x, y, w, h,
                                              SWP_NOACTIVATE | SWP_SHOWWINDOW)
        else:
            self.setGeometry(x, y, w, h)
        self.update()
        self._timer.start(seconds * 1000)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        box = QRectF(2, 2, self.width() - 4, self.height() - TIP_H - 4)
        p.setPen(QPen(QColor("#0F6CBD"), 3))
        p.setBrush(QColor(15, 108, 189, 28))
        p.drawRoundedRect(box, 8, 8)
        font = QFont("Segoe UI", 9)
        font.setBold(True)
        p.setFont(font)
        tw = p.fontMetrics().horizontalAdvance(self.text) + 20
        tip = QRectF(2, self.height() - TIP_H + 2, min(tw, self.width() - 4), TIP_H - 6)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#0F6CBD"))
        p.drawRoundedRect(tip, 6, 6)
        p.setPen(QColor("white"))
        p.drawText(tip, Qt.AlignCenter, self.text)
