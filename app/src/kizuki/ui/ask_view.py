"""Ask about Teams (approved Ask screen, part 1): a question box and the answer with its chats."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget

from ..ask import answer
from ..rules import rank
from . import theme
from .views import Avatar, badge, label

TRY = ["What needs me?", "Anything urgent today?", "Unread?", "田中さんから何か来てる？"]


def ranked_pairs(items, cfg, freq=None):
    return [(it, rank(it, cfg, freq)) for it in items]


class AskBox(QLineEdit):
    def __init__(self):
        super().__init__(placeholderText="Ask, for example: What needs me today?", objectName="askBox")
        self.setClearButtonEnabled(True)
        self.setMinimumWidth(360)
        self.addAction(theme.glyph_icon("search", 16, theme.TEXT2), QLineEdit.LeadingPosition)


class AnswerPanel(QFrame):
    show_in_teams = Signal(object)    # Item
    open_in_kizuki = Signal(object)   # (Item, Ranking)
    ask = Signal(str)

    def __init__(self):
        super().__init__(objectName="card")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(20, 14, 12, 12)
        self.lay.setSpacing(6)
        self.hide()

    def _clear(self):
        self.note = None
        while self.lay.count():
            it = self.lay.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
            elif it.layout():
                while it.layout().count():
                    w = it.layout().takeAt(0).widget()
                    if w:
                        w.deleteLater()

    def show_answer(self, question: str, items, cfg, freq, chats_read, coverage_ok, now=None):
        self._clear()
        top = QHBoxLayout()
        q = label(f"You asked “{question}”", "muted")
        top.addWidget(q, 1)
        close = QPushButton(theme.GLYPH["close"], objectName="iconButton")
        close.setFixedSize(28, 28)
        close.setToolTip("Close the answer")
        close.clicked.connect(self.hide)
        top.addWidget(close)
        self.lay.addLayout(top)
        if items is None:
            self.lay.addWidget(label("Brief me first: Kizuki answers from the chat list it last read.", wrap=True))
            self.show()
            return
        a = answer(question, ranked_pairs(items, cfg, freq), now or datetime.now(), chats_read, coverage_ok, cfg)
        self.lay.addWidget(label(a.text, "subtitle", wrap=True))
        if a.matches:
            self.lay.addSpacing(4)
        for m in a.matches[:5]:
            self.lay.addWidget(self._match_row(m))
        if len(a.matches) > 5:
            self.lay.addWidget(label(f"And {len(a.matches) - 5} more in the briefing below.", "muted"))
        if not a.matches:
            tries = QHBoxLayout()
            tries.addWidget(label("Try:", "muted"))
            for s in TRY:
                b = QPushButton(s, objectName="secondary")
                b.clicked.connect(lambda _=False, s=s: self.ask.emit(s))
                tries.addWidget(b)
            tries.addStretch(1)
            self.lay.addLayout(tries)
        self.lay.addSpacing(4)
        self.lay.addWidget(label("Answered from the chat list Kizuki last read: names, latest message and time.",
                                 "muted", wrap=True))
        self.show()

    def set_note(self, text: str) -> None:
        if getattr(self, "note", None) is None:
            self.note = label("", "noteInfo", wrap=True)
            self.lay.addWidget(self.note)
        self.note.setText(text)
        self.note.show()

    def _match_row(self, m) -> QWidget:
        it, r = m.item, m.ranking
        w = QFrame(objectName="matchRow")
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 8, 0, 8)
        h.setSpacing(10)
        h.addWidget(Avatar(it.sender or it.chat, square=it.source != "chat", size=28), 0, Qt.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(0)
        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(label(it.sender or it.chat, "strong"))
        if it.chat and it.chat != it.sender:
            top.addWidget(label(f"in {it.chat}", "muted"))
        top.addWidget(badge(theme.LABEL[r.priority], r.priority))
        if it.raw_time_text:
            top.addWidget(label(it.raw_time_text, "muted"))
        top.addStretch(1)
        col.addLayout(top)
        pv = label(it.preview[:90] + ("…" if len(it.preview) > 90 else ""), "body2")
        col.addWidget(pv)
        h.addLayout(col, 1)
        if it.source == "chat":
            s = QPushButton("Show in Teams", objectName="secondary")
            s.setToolTip("Draws a box around this chat in Teams. Kizuki doesn't click or open it.")
            s.clicked.connect(lambda: self.show_in_teams.emit(it))
            h.addWidget(s, 0, Qt.AlignVCenter)
        o = QPushButton("Details", objectName="subtle")
        o.setToolTip("Open this chat's details in Kizuki")
        o.clicked.connect(lambda: self.open_in_kizuki.emit((it, r)))
        h.addWidget(o, 0, Qt.AlignVCenter)
        return w
