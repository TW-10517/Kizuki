"""Item detail panel (approved screen 4): why it was ranked, how often, fix it, raw text."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                               QSizePolicy, QVBoxLayout, QWidget)

from ..rules import NOW_AT, TODAY_AT
from . import theme
from .views import Avatar, badge, label

KIND = {True: "Direct chat", False: "Group chat"}


def section(title: str) -> QLabel:
    return QLabel(title, objectName="sectionHead")


class DetailPanel(QFrame):
    mark_handled = Signal(object)          # entry
    correct = Signal(object, str)          # entry, priority
    toggle_vip = Signal(object, bool)      # entry, make VIP?
    ignore = Signal(object)                # entry
    closed = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        self.setFixedWidth(400)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.inner = QWidget()
        self.lay = QVBoxLayout(self.inner)
        self.lay.setContentsMargins(20, 16, 16, 20)
        self.lay.setSpacing(6)
        scroll.setWidget(self.inner)
        outer.addWidget(scroll)
        self.entry = None
        self.hide()

    def _clear(self):
        while self.lay.count():
            item = self.lay.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def _clear_layout(self, lay):
        while lay.count():
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def show_entry(self, entry, freq=None, is_vip: bool = False) -> None:
        self._clear()
        self.entry = entry
        it, r = entry.item, entry.ranking

        head = QHBoxLayout()
        head.setSpacing(12)
        head.addWidget(Avatar(it.sender if it.source == "chat" else it.chat, square=it.source != "chat", size=40),
                       0, Qt.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(label(it.sender or it.chat, "subtitle", wrap=True))
        kind = "Channel" if it.source == "channel" else KIND[it.is_direct]
        where = f" in {it.chat}" if it.chat and it.chat != it.sender else ""
        when = f", {it.raw_time_text}" if it.raw_time_text else ""
        col.addWidget(label(f"{kind}{where}{when}", "muted", wrap=True))
        tags = QHBoxLayout()
        tags.setSpacing(6)
        tags.addWidget(badge(theme.LABEL[r.priority], r.priority))
        if is_vip:
            tags.addWidget(QLabel("VIP", objectName="chip"))
        tags.addStretch(1)
        col.addSpacing(4)
        col.addLayout(tags)
        head.addLayout(col, 1)
        close = QPushButton(theme.GLYPH["close"], objectName="iconButton")
        close.setFixedSize(28, 28)
        close.setToolTip("Close")
        close.clicked.connect(self._close)
        head.addWidget(close, 0, Qt.AlignTop)
        self.lay.addLayout(head)

        self.lay.addWidget(section("Latest message"))
        self.lay.addWidget(label(it.preview, wrap=True))
        if it.unseen_count:
            more = "message" if it.unseen_count == 1 else "messages"
            self.lay.addWidget(label(f"{it.unseen_count} more unread {more} in this chat aren't in the preview. "
                                     "Open the chat in Teams to read them.", "noteWarn", wrap=True))

        self.lay.addWidget(section(f"Why it's in {theme.LABEL[r.priority]}"))
        for reason, pts in (r.parts or [(x, None) for x in r.reasons]):
            row = QHBoxLayout()
            row.addWidget(label(theme.nice_reason(reason), "body2"))
            row.addStretch(1)
            if pts is not None:
                p = label(f"{pts:+d}".replace("-", "\u2212"))
                p.setStyleSheet(f"color:{theme.GOOD if pts > 0 else theme.BAD};")
                row.addWidget(p)
            self.lay.addLayout(row)
        if not r.reasons:
            self.lay.addWidget(label("No rule matched, so it's FYI.", "muted"))
        total = QHBoxLayout()
        total.addWidget(label("Total", "strong"))
        total.addWidget(label(f"Now starts at {NOW_AT}, Today at {TODAY_AT}", "muted"))
        total.addStretch(1)
        total.addWidget(label(str(r.score), "strong"))
        self.lay.addSpacing(2)
        self.lay.addLayout(total)

        if it.source == "chat" and it.sender and it.sender != "You":
            self.lay.addWidget(section("How often they write"))
            week = freq.sender_7d.get(it.sender, 0) if freq else 0
            today = freq.sender_today.get(it.sender, 0) if freq else 0
            self.lay.addWidget(label(f"About {week} messages this week, {today} today" if week
                                     else "Not enough history yet. Kizuki counts from its own scans.", "muted"))

        self.lay.addWidget(section("Move to"))
        seg = QHBoxLayout()
        seg.setSpacing(0)
        group = QButtonGroup(self)
        for p in ("now", "today", "fyi"):
            b = QPushButton(theme.LABEL[p], objectName="segment", checkable=True)
            b.setChecked(p == r.priority)
            b.clicked.connect(lambda _=False, p=p: self._correct(p))
            group.addButton(b)
            seg.addWidget(b)
        seg.addStretch(1)
        self.lay.addLayout(seg)
        self.correct_note = label("Kizuki saves your choice. Its rules don't change on their own.", "muted", wrap=True)
        self.lay.addWidget(self.correct_note)

        self.lay.addSpacing(12)
        acts = QHBoxLayout()
        acts.setSpacing(8)
        done = QPushButton("Mark as handled", objectName="primary")
        done.clicked.connect(lambda: self.mark_handled.emit(self.entry))
        acts.addWidget(done)
        if it.source == "chat" and it.sender != "You":
            vip = QPushButton("Remove from VIP" if is_vip else "Add to VIP", objectName="secondary")
            vip.clicked.connect(lambda: self._vip(not is_vip))
            acts.addWidget(vip)
        ign = QPushButton("Ignore", objectName="secondary")
        ign.setToolTip("Add to the ignore list: their chats go to FYI")
        ign.clicked.connect(self._ignore)
        acts.addWidget(ign)
        acts.addStretch(1)
        self.lay.addLayout(acts)
        self.action_note = label("", "muted", wrap=True)
        self.lay.addWidget(self.action_note)

        if it.raw_text:
            head2 = QHBoxLayout()
            head2.addWidget(section("As read from Teams"))
            head2.addStretch(1)
            cp = QPushButton("Copy", objectName="subtle")
            cp.setToolTip("Copy the chat-list text Kizuki read")
            cp.clicked.connect(lambda: (QGuiApplication.clipboard().setText(it.raw_text), cp.setText("Copied")))
            head2.addWidget(cp, 0, Qt.AlignBottom)
            self.lay.addLayout(head2)
            raw = label(it.raw_text, "muted", wrap=True)
            raw.setStyleSheet(f"background:{theme.GROUND}; border-radius:4px; padding:8px;")
            self.lay.addWidget(raw)
        self.lay.addStretch(1)
        self.show()

    def _correct(self, p):
        self.correct.emit(self.entry, p)
        self.correct_note.setText(f"Saved: you'd put this in {theme.LABEL[p]}. Your rules stay as they are.")

    def _vip(self, make):
        self.toggle_vip.emit(self.entry, make)
        self.action_note.setText(("Added to VIP." if make else "Removed from VIP.") + " Takes effect at the next scan.")

    def _ignore(self):
        self.ignore.emit(self.entry)
        self.action_note.setText("Added to the ignore list. Takes effect at the next scan.")

    def _close(self):
        self.hide()
        self.entry = None
        self.closed.emit()
