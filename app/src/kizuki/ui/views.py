"""Briefing view, scan overlay and error/empty states (approved screens 3 and 7, D-014)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy,
                               QVBoxLayout, QWidget)

from ..scan import MESSAGES, ScanResult
from . import theme


def initials(name: str) -> str:
    n = (name or "?").strip()
    if not n:
        return "?"
    if any(ord(c) > 0x2E80 for c in n[:2]):      # Japanese: first two characters
        return n.replace(" ", "")[:2]
    parts = [p for p in n.replace("-", " ").split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or n[:2].upper()


def label(text: str, obj: str = "", wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    if obj:
        lb.setObjectName(obj)
    lb.setWordWrap(wrap)
    lb.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return lb


class Avatar(QLabel):
    def __init__(self, name: str, square: bool = False, size: int = 36):
        super().__init__(initials(name))
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        radius = 6 if square else size // 2
        self.setStyleSheet(f"background:#E8EEF6; color:#0C5598; border-radius:{radius}px; "
                           f"font-size:12px; font-weight:600;")


class EntryCard(QFrame):
    """One briefing item: who, where, when, the preview, and why Kizuki ranked it."""
    open_requested = Signal(object)

    def __init__(self, entry):
        super().__init__()
        self.entry = entry
        it, r = entry.item, entry.ranking
        dot, fg, bg = theme.PRIORITY[r.priority]
        self.setObjectName("card")
        self.setCursor(Qt.PointingHandCursor)
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 12, 14, 12)
        row.setSpacing(12)
        row.addWidget(Avatar(it.sender if it.source == "chat" else it.chat, square=it.source != "chat"),
                      0, Qt.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(3)
        top = QHBoxLayout()
        top.setSpacing(8)
        who = label(it.sender or it.chat)
        who.setStyleSheet("font-weight:600; font-size:14px;")
        top.addWidget(who)
        if it.chat and it.chat != it.sender:
            top.addWidget(label(f"in {it.chat}", "muted"))
        top.addStretch(1)
        if it.unread_count:
            u = QLabel(f"{it.unread_count} unread")
            u.setStyleSheet(f"color:{fg}; background:{bg}; border-radius:9px; padding:1px 8px; font-size:11px;")
            top.addWidget(u)
        top.addWidget(label(it.raw_time_text, "muted"))
        col.addLayout(top)
        pv = label(entry.summary or it.preview, wrap=True)
        pv.setStyleSheet("font-size:13px; color:#424242;")
        col.addWidget(pv)
        if r.reasons:
            why = QHBoxLayout()
            why.setSpacing(6)
            for reason in r.reasons[:4]:
                chip = QLabel(reason)
                chip.setStyleSheet("background:#F0F0F0; border-radius:9px; padding:1px 8px; font-size:11px; color:#424242;")
                why.addWidget(chip)
            why.addStretch(1)
            col.addLayout(why)
        if it.unseen_count:
            col.addWidget(label(f"+{it.unseen_count} more unread not shown in the preview", "muted"))
        row.addLayout(col, 1)

    def mouseReleaseEvent(self, e):
        self.open_requested.emit(self.entry)
        super().mouseReleaseEvent(e)


class BriefingView(QWidget):
    open_item = Signal(object)
    retry = Signal()

    def __init__(self):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 12)
        outer.setSpacing(10)
        head = QHBoxLayout()
        self.title = label("Briefing", "h1")
        head.addWidget(self.title)
        head.addStretch(1)
        self.counts = label("", "muted")
        head.addWidget(self.counts)
        outer.addLayout(head)
        self.note = label("", wrap=True)
        self.note.setStyleSheet("background:#FFF4CE; color:#6B4500; border-radius:6px; padding:8px 12px; font-size:13px;")
        self.note.hide()
        outer.addWidget(self.note)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.body = QWidget()
        self.list = QVBoxLayout(self.body)
        self.list.setContentsMargins(0, 0, 4, 0)
        self.list.setSpacing(8)
        self.scroll.setWidget(self.body)
        self.row = QHBoxLayout()          # list on the left, Item detail on the right
        self.row.setSpacing(12)
        self.row.addWidget(self.scroll, 1)
        outer.addLayout(self.row, 1)
        self.cards = []

    def select(self, entry) -> None:
        for c in self.cards:
            on = c.entry is entry
            c.setStyleSheet("#card { border: 2px solid #0F6CBD; }" if on else "")

    def remove(self, entry) -> None:
        for c in list(self.cards):
            if c.entry is entry:
                self.cards.remove(c)
                c.deleteLater()

    def _clear(self):
        self.cards = []
        while self.list.count():
            w = self.list.takeAt(0).widget()
            if w:
                w.deleteLater()

    def show_result(self, result: ScanResult, briefing) -> None:
        self._clear()
        self.note.setVisible(not result.coverage_ok and result.state == "ok")
        self.note.setText("Only part of the list was read. " + result.coverage_note)
        if result.state != "ok":
            self.counts.setText("")
            card = StateCard(result.state)
            card.retry.connect(self.retry.emit)
            self.list.addWidget(card)
            self.list.addStretch(1)
            return
        groups = briefing.groups if briefing else {"now": [], "today": [], "fyi": []}
        c = {p: len(v) for p, v in groups.items()}
        self.counts.setText(f"{c['now']} now · {c['today']} today · {c['fyi']} FYI · "
                            f"{result.chats_read} chats read")
        if not any(groups.values()):
            self.list.addWidget(NothingNewCard(result, briefing))
        for p in ("now", "today", "fyi"):
            if not groups[p]:
                continue
            dot, fg, _ = theme.PRIORITY[p]
            h = QLabel(f"<span style='color:{dot}'>●</span>&nbsp; {theme.LABEL[p]} ({len(groups[p])})")
            h.setObjectName("h2")
            h.setStyleSheet(f"color:{fg}; padding-top:8px;")
            self.list.addWidget(h)
            for e in groups[p]:
                card = EntryCard(e)
                card.open_requested.connect(self.open_item.emit)
                self.cards.append(card)
                self.list.addWidget(card)
        self.list.addStretch(1)


class StateCard(QFrame):
    """Error states from the approved screen: what happened and what to do."""
    retry = Signal()

    def __init__(self, state: str):
        super().__init__()
        self.setObjectName("card")
        title, what = MESSAGES[state]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(8)
        t = label(title, "h2")
        lay.addWidget(t)
        lay.addWidget(label(what, wrap=True))
        b = QPushButton("Try again")
        b.setObjectName("primary")
        b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        b.clicked.connect(self.retry.emit)
        self.button = b
        lay.addWidget(b)
        if state in ("layout_changed", "blocked"):
            self.setStyleSheet("#card { border-color: #F3E2B5; }")


class NothingNewCard(QFrame):
    def __init__(self, result: ScanResult, briefing):
        super().__init__()
        self.setObjectName("card")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        mark = QLabel("✓")
        mark.setStyleSheet("color:#107C10; font-size:22px; font-weight:700;")
        lay.addWidget(mark)
        col = QVBoxLayout()
        when = f" at {briefing.scanned_at:%H:%M}" if briefing else ""
        if result.coverage_ok:
            col.addWidget(label("Nothing new", "h2"))
            col.addWidget(label(f"Read all {result.chats_read} chats{when}.", "muted"))
        else:
            col.addWidget(label("No new messages in what Kizuki could see", "h2"))
            col.addWidget(label(f"Read {result.chats_read} chats{when}. {result.coverage_note}", "muted", wrap=True))
        lay.addLayout(col, 1)


class ScanOverlay(QWidget):
    """Shown over the window while a scan runs (approved screen 7)."""
    cancel = Signal()
    STEPS = ("Found the Teams window", "Reading the chat list", "Sorting into Now, Today, FYI")

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: rgba(243,243,243,200);")
        box = QFrame(self)
        box.setObjectName("card")
        box.setStyleSheet("#card { background:white; border:1px solid #E0E0E0; border-radius:8px; }")
        box.setFixedWidth(360)
        self.box = box
        lay = QVBoxLayout(box)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(12)
        lay.addWidget(label("Reading Teams…", "h2"))
        self.rows = []
        for s in self.STEPS:
            lb = QLabel("○  " + s)
            lb.setStyleSheet("font-size:14px; color:#616161;")
            lay.addWidget(lb)
            self.rows.append(lb)
        lay.addWidget(label("Teams stays where it is. Nothing is clicked or typed, and no chat is opened.",
                            "muted", wrap=True))
        b = QPushButton("Cancel")
        b.setObjectName("secondary")
        b.clicked.connect(self.cancel.emit)
        lay.addWidget(b, 0, Qt.AlignRight)
        self.hide()

    def set_stage(self, step: int, chats: int) -> None:
        for i, lb in enumerate(self.rows, start=1):
            text = self.STEPS[i - 1]
            if i < step:
                lb.setText("✓  " + text)
                lb.setStyleSheet("font-size:14px; color:#107C10;")
            elif i == step:
                extra = f"   {chats} chats" if i == 2 and chats else ""
                lb.setText("●  " + text + extra)
                lb.setStyleSheet(f"font-size:14px; color:{theme.TEXT}; font-weight:600;")
            else:
                lb.setText("○  " + text)
                lb.setStyleSheet("font-size:14px; color:#616161;")

    def resizeEvent(self, e):
        self.box.adjustSize()
        self.box.move((self.width() - self.box.width()) // 2, (self.height() - self.box.height()) // 2)
        super().resizeEvent(e)
