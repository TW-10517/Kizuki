"""Ask about Teams (approved Ask screen, part 1): a question box and the answer with its chats."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QPushButton, QVBoxLayout, QWidget

from ..ask import answer
from ..rules import rank
from . import theme
from .views import Avatar, label

TRY = ["What needs me?", "Anything urgent today?", "Unread?", "田中さんから何か来てる？"]


def ranked_pairs(items, cfg, freq=None):
    return [(it, rank(it, cfg, freq)) for it in items]


class AskBox(QLineEdit):
    def __init__(self):
        super().__init__(placeholderText="Ask about Teams…  e.g. What needs me?")
        self.setClearButtonEnabled(True)
        self.setMinimumWidth(320)
        self.setStyleSheet("QLineEdit { border:1px solid #D1D1D1; border-radius:6px; padding:5px 10px; "
                           "background:white; font-size:13px; }")


class AnswerPanel(QFrame):
    show_in_teams = Signal(object)    # Item
    open_in_kizuki = Signal(object)   # (Item, Ranking)
    ask = Signal(str)

    def __init__(self):
        super().__init__(objectName="card")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(16, 12, 16, 12)
        self.lay.setSpacing(8)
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
        q = label(f"“{question}”", "muted")
        top.addWidget(q, 1)
        close = QPushButton("✕")
        close.setFlat(True)
        close.setFixedSize(24, 24)
        close.setToolTip("Close the answer")
        close.clicked.connect(self.hide)
        top.addWidget(close)
        self.lay.addLayout(top)
        if items is None:
            self.lay.addWidget(label("Brief me first: Kizuki answers from the chat list it last read.", wrap=True))
            self.show()
            return
        a = answer(question, ranked_pairs(items, cfg, freq), now or datetime.now(), chats_read, coverage_ok, cfg)
        t = label(a.text, wrap=True)
        t.setStyleSheet("font-size:14px; font-weight:600;")
        self.lay.addWidget(t)
        for m in a.matches[:5]:
            self.lay.addWidget(self._match_row(m))
        if not a.matches:
            tries = QHBoxLayout()
            tries.addWidget(label("Try", "muted"))
            for s in TRY:
                b = QPushButton(s, objectName="secondary")
                b.clicked.connect(lambda _=False, s=s: self.ask.emit(s))
                tries.addWidget(b)
            tries.addStretch(1)
            self.lay.addLayout(tries)
        self.lay.addWidget(label("Answers come from the chat list Kizuki just read (names, latest message, "
                                 "time). No AI in v1.", "muted", wrap=True))
        self.show()

    def set_note(self, text: str) -> None:
        if getattr(self, "note", None) is None:
            self.note = label("", wrap=True)
            self.note.setStyleSheet("background:#EBF3FC; color:#0C3B5E; border-radius:6px; padding:6px 10px;")
            self.lay.addWidget(self.note)
        self.note.setText(text)
        self.note.show()

    def _match_row(self, m) -> QWidget:
        it, r = m.item, m.ranking
        w = QFrame()
        w.setStyleSheet("QFrame { background:#FAFAFA; border:1px solid #EDEDED; border-radius:6px; }")
        h = QHBoxLayout(w)
        h.setContentsMargins(10, 6, 10, 6)
        h.addWidget(Avatar(it.sender or it.chat, square=it.source != "chat", size=28))
        col = QVBoxLayout()
        col.setSpacing(0)
        name = label(it.sender or it.chat)
        name.setStyleSheet("font-weight:600; border:none;")
        col.addWidget(name)
        pv = label(it.preview[:90] + ("…" if len(it.preview) > 90 else ""), "muted")
        pv.setStyleSheet("border:none;")
        col.addWidget(pv)
        h.addLayout(col, 1)
        _, fg, bg = theme.PRIORITY[r.priority]
        chip = label(theme.LABEL[r.priority])
        chip.setStyleSheet(f"color:{fg}; background:{bg}; border:none; border-radius:9px; padding:1px 8px;")
        h.addWidget(chip, 0, Qt.AlignVCenter)
        if it.source == "chat":
            s = QPushButton("Show in Teams", objectName="primary")
            s.setToolTip("Highlights the chat in Teams. Kizuki doesn't click or open it.")
            s.clicked.connect(lambda: self.show_in_teams.emit(it))
            h.addWidget(s)
        o = QPushButton("Open in Kizuki", objectName="secondary")
        o.clicked.connect(lambda: self.open_in_kizuki.emit((it, r)))
        h.addWidget(o)
        return w
