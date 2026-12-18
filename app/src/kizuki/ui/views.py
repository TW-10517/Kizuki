"""Briefing view, scan overlay and error/empty states (approved screens 3 and 7, D-014)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy,
                               QVBoxLayout, QWidget)

from ..scan import MESSAGES, ScanResult
from . import theme

# Soft avatar colours (background, text), picked by name so a person keeps the same colour.
AVATAR_COLOURS = [("#E8EEF6", "#0C5598"), ("#E9F3E6", "#2E6B22"), ("#F6ECF8", "#7A2E86"),
                  ("#FCEFE3", "#8A4600"), ("#E6F4F4", "#0E6466"), ("#F1EEFB", "#4F4396")]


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


def chip(text: str) -> QLabel:
    c = QLabel(text, objectName="chip")
    return c


class Avatar(QLabel):
    def __init__(self, name: str, square: bool = False, size: int = 32):
        super().__init__(initials(name))
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignCenter)
        bg, fg = AVATAR_COLOURS[sum(map(ord, name or "?")) % len(AVATAR_COLOURS)]
        radius = 4 if square else size // 2
        font = 11 if size <= 28 else 12
        self.setStyleSheet(f"background:{bg}; color:{fg}; border-radius:{radius}px; "
                           f"font-size:{font}px; font-weight:600;")


def badge(text: str, priority: str) -> QLabel:
    _, fg, bg = theme.PRIORITY[priority]
    b = QLabel(text)
    b.setStyleSheet(f"color:{fg}; background:{bg}; border-radius:4px; padding:1px 6px; "
                    f"font-size:12px; font-weight:600;")
    return b


class EntryCard(QFrame):
    """One briefing item: who, where, when, the preview, and why Kizuki ranked it."""
    open_requested = Signal(object)

    def __init__(self, entry):
        super().__init__()
        self.entry = entry
        it, r = entry.item, entry.ranking
        self.setObjectName("entry")
        self.setCursor(Qt.PointingHandCursor)
        self.set_selected(False)
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 12, 16, 12)
        row.setSpacing(12)
        row.addWidget(Avatar(it.sender if it.source == "chat" else it.chat, square=it.source != "chat"),
                      0, Qt.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(4)
        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(label(it.sender or it.chat, "strong"))
        if it.chat and it.chat != it.sender:
            top.addWidget(label(f"in {it.chat}", "muted"))
        top.addStretch(1)
        if it.unread_count:
            top.addWidget(badge(f"{it.unread_count} unread", r.priority))
        top.addWidget(label(it.raw_time_text, "muted"))
        col.addLayout(top)
        col.addWidget(label(entry.summary or it.preview, "body2", wrap=True))
        why = QHBoxLayout()
        why.setSpacing(6)
        for reason in r.reasons[:4]:
            why.addWidget(chip(theme.nice_reason(reason)))
        if it.unseen_count:
            more = "message" if it.unseen_count == 1 else "messages"
            why.addWidget(label(f"{it.unseen_count} more {more} not shown", "muted"))
        why.addStretch(1)
        if why.count() > 1:
            col.addLayout(why)
        row.addLayout(col, 1)

    def set_selected(self, on: bool) -> None:
        edge = theme.PRIORITY[self.entry.ranking.priority][0]
        bg, border = (theme.ACCENT_SOFT, theme.ACCENT) if on else (theme.PANEL, theme.BORDER)
        self.setStyleSheet(f"#entry {{ background:{bg}; border:1px solid {border}; "
                           f"border-left:3px solid {edge}; border-radius:6px; }}")

    def mouseReleaseEvent(self, e):
        self.open_requested.emit(self.entry)
        super().mouseReleaseEvent(e)


class BriefingView(QWidget):
    open_item = Signal(object)
    retry = Signal()

    def __init__(self):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 16)
        outer.setSpacing(12)
        head = QVBoxLayout()
        head.setSpacing(2)
        self.title = label("Briefing", "title")
        head.addWidget(self.title)
        self.counts = label("Press Brief me to read the Teams chat list.", "muted")
        head.addWidget(self.counts)
        outer.addLayout(head)
        self.note = label("", "noteWarn", wrap=True)
        self.note.hide()
        outer.addWidget(self.note)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.body = QWidget()
        self.list = QVBoxLayout(self.body)
        self.list.setContentsMargins(0, 0, 8, 0)
        self.list.setSpacing(6)
        self.scroll.setWidget(self.body)
        self.row = QHBoxLayout()          # list on the left, Item detail on the right
        self.row.setSpacing(16)
        self.row.addWidget(self.scroll, 1)
        outer.addLayout(self.row, 1)
        self.cards = []

    def select(self, entry) -> None:
        for c in self.cards:
            c.set_selected(c.entry is entry)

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
        self.note.setText("Only part of the chat list was read. " + result.coverage_note)
        if result.state != "ok":
            self.counts.setText("Teams couldn't be read this time.")
            card = StateCard(result.state)
            card.retry.connect(self.retry.emit)
            self.list.addWidget(card)
            self.list.addStretch(1)
            return
        groups = briefing.groups if briefing else {"now": [], "today": [], "fyi": []}
        total = sum(len(v) for v in groups.values())
        when = f" at {briefing.scanned_at:%H:%M}" if briefing else ""
        self.counts.setText(f"{total} {'chat' if total == 1 else 'chats'} to look at, "
                            f"from {result.chats_read} read{when}")
        if not any(groups.values()):
            self.list.addWidget(NothingNewCard(result, briefing))
        for p in ("now", "today", "fyi"):
            if not groups[p]:
                continue
            _, fg, _ = theme.PRIORITY[p]
            h = QLabel(f"{theme.LABEL[p]}&nbsp;&nbsp;<span style='color:{theme.TEXT3}; font-weight:400'>"
                       f"{len(groups[p])}</span>", objectName="sectionHead")
            h.setStyleSheet(f"color:{fg};")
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
        lay.addWidget(label(title, "subtitle"))
        lay.addWidget(label(what, "body2", wrap=True))
        b = QPushButton("Try again", objectName="primary")
        b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        b.clicked.connect(self.retry.emit)
        self.button = b
        lay.addSpacing(4)
        lay.addWidget(b)
        if state in ("layout_changed", "blocked"):
            self.setStyleSheet(f"#card {{ border-left: 3px solid {theme.PRIORITY['today'][0]}; }}")


class NothingNewCard(QFrame):
    def __init__(self, result: ScanResult, briefing):
        super().__init__()
        self.setObjectName("card")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(14)
        mark = QLabel(theme.GLYPH["check"])
        mark.setStyleSheet(f"font-family:'{theme.ICON_FONT}','{theme.ICON_FONT_OLD}'; color:{theme.GOOD}; "
                           "font-size:20px;")
        lay.addWidget(mark, 0, Qt.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(2)
        when = f" at {briefing.scanned_at:%H:%M}" if briefing else ""
        if result.coverage_ok:
            col.addWidget(label("You're all caught up", "subtitle"))
            col.addWidget(label(f"Nothing new in the {result.chats_read} chats read{when}.", "muted"))
        else:
            col.addWidget(label("Nothing new in the chats Kizuki could see", "subtitle"))
            col.addWidget(label(f"Read {result.chats_read} chats{when}. {result.coverage_note}", "muted", wrap=True))
        lay.addLayout(col, 1)


class ScanOverlay(QWidget):
    """Shown over the window while a scan runs (approved screen 7)."""
    cancel = Signal()
    STEPS = ("Find the Teams window", "Read the chat list", "Sort into Now, Today and FYI")

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background: rgba(245,245,245,210);")
        box = QFrame(self)
        box.setObjectName("card")
        box.setStyleSheet(f"#card {{ background:{theme.PANEL}; border:1px solid {theme.BORDER}; border-radius:8px; }}")
        box.setFixedWidth(380)
        self.box = box
        lay = QVBoxLayout(box)
        lay.setContentsMargins(24, 22, 24, 20)
        lay.setSpacing(10)
        lay.addWidget(label("Reading Teams", "subtitle"))
        self.rows = []
        for s in self.STEPS:
            lb = QLabel()
            lay.addWidget(lb)
            self.rows.append(lb)
        lay.addSpacing(4)
        lay.addWidget(label("Teams stays as it is: nothing is clicked or typed, and no chat is opened.",
                            "muted", wrap=True))
        b = QPushButton("Cancel", objectName="secondary")
        b.clicked.connect(self.cancel.emit)
        lay.addWidget(b, 0, Qt.AlignRight)
        self.set_stage(1, 0)
        self.hide()

    def set_stage(self, step: int, chats: int) -> None:
        icon = f"font-family:'{theme.ICON_FONT}','{theme.ICON_FONT_OLD}'; font-size:12px;"
        for i, lb in enumerate(self.rows, start=1):
            text = self.STEPS[i - 1]
            if i < step:
                lb.setText(f"<span style=\"{icon} color:{theme.GOOD}\">{theme.GLYPH['check']}</span>"
                           f"&nbsp;&nbsp;<span style='color:{theme.TEXT2}'>{text}</span>")
            elif i == step:
                extra = f" <span style='color:{theme.TEXT2}'>({chats} chats so far)</span>" if i == 2 and chats else ""
                lb.setText(f"<span style='color:{theme.ACCENT}'>●</span>&nbsp;&nbsp;<b>{text}</b>{extra}")
            else:
                lb.setText(f"<span style='color:#C7C7C7'>○</span>&nbsp;&nbsp;"
                           f"<span style='color:{theme.TEXT3}'>{text}</span>")

    def resizeEvent(self, e):
        self.box.adjustSize()
        self.box.move((self.width() - self.box.width()) // 2, (self.height() - self.box.height()) // 2)
        super().resizeEvent(e)
