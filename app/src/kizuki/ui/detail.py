"""Item detail panel (approved screen 4): why it was ranked, how often, fix it, raw text."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                               QSizePolicy, QVBoxLayout, QWidget)

from ..rules import NOW_AT, TODAY_AT
from . import theme
from .views import Avatar, label

KIND = {True: "1:1 chat", False: "group chat"}


def section(title: str) -> QLabel:
    lb = QLabel(title)
    lb.setStyleSheet("font-size:12px; font-weight:600; color:#616161; padding-top:10px;")
    return lb


class DetailPanel(QFrame):
    mark_handled = Signal(object)          # entry
    correct = Signal(object, str)          # entry, priority
    toggle_vip = Signal(object, bool)      # entry, make VIP?
    ignore = Signal(object)                # entry
    closed = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        self.setFixedWidth(440)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.inner = QWidget()
        self.lay = QVBoxLayout(self.inner)
        self.lay.setContentsMargins(20, 18, 20, 18)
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
        dot, fg, bg = theme.PRIORITY[r.priority]

        head = QHBoxLayout()
        head.setSpacing(12)
        head.addWidget(Avatar(it.sender if it.source == "chat" else it.chat, square=it.source != "chat", size=40))
        col = QVBoxLayout()
        col.setSpacing(2)
        name = label(it.sender or it.chat)
        name.setStyleSheet("font-size:17px; font-weight:600;")
        col.addWidget(name)
        kind = "channel" if it.source == "channel" else KIND[it.is_direct]
        bits = [kind] + ([it.raw_time_text] if it.raw_time_text else []) + (["VIP"] if is_vip else [])
        if it.chat and it.chat != it.sender:
            bits.insert(1, it.chat)
        col.addWidget(label(" · ".join(bits), "muted"))
        head.addLayout(col, 1)
        chip = QLabel(theme.LABEL[r.priority])
        chip.setStyleSheet(f"color:{fg}; background:{bg}; border-radius:10px; padding:2px 10px; font-weight:600;")
        head.addWidget(chip, 0, Qt.AlignTop)
        close = QPushButton("✕")
        close.setFlat(True)
        close.setFixedSize(28, 28)
        close.setToolTip("Close")
        close.clicked.connect(self._close)
        head.addWidget(close, 0, Qt.AlignTop)
        self.lay.addLayout(head)

        self.lay.addWidget(section("Latest message"))
        pv = label(it.preview, wrap=True)
        pv.setStyleSheet("font-size:14px; line-height:150%;")
        self.lay.addWidget(pv)
        if it.unseen_count:
            n = label(f"+{it.unseen_count} more unread in this chat that Kizuki can't see. "
                      "Open the chat in Teams yourself to read them.", wrap=True)
            n.setStyleSheet("background:#FFF4CE; color:#6B4500; border-radius:6px; padding:6px 10px; font-size:12px;")
            self.lay.addWidget(n)

        self.lay.addWidget(section(f"Why {theme.LABEL[r.priority]}"))
        for reason, pts in (r.parts or [(x, None) for x in r.reasons]):
            row = QHBoxLayout()
            row.addWidget(label(reason))
            row.addStretch(1)
            if pts is not None:
                p = label(f"{pts:+d}")
                p.setStyleSheet(f"color:{'#107C10' if pts > 0 else '#A4262C'}; font-weight:600;")
                row.addWidget(p)
            self.lay.addLayout(row)
        if not r.reasons:
            self.lay.addWidget(label("No rule matched, so it's FYI.", "muted"))
        total = QHBoxLayout()
        total.addWidget(label(f"Score · Now at {NOW_AT}+, Today at {TODAY_AT}+", "muted"))
        total.addStretch(1)
        sc = label(str(r.score))
        sc.setStyleSheet("font-weight:700; font-size:15px;")
        total.addWidget(sc)
        self.lay.addLayout(total)

        if it.source == "chat" and it.sender and it.sender != "You":
            self.lay.addWidget(section(f"How often {it.sender} messages you"))
            week = freq.sender_7d.get(it.sender, 0) if freq else 0
            today = freq.sender_today.get(it.sender, 0) if freq else 0
            self.lay.addWidget(label(f"About {week} messages in 7 days · {today} today (approx.)" if week
                                     else "Not enough history yet. Kizuki counts from its own scans.", "muted"))

        self.lay.addWidget(section("Wrong priority?"))
        seg = QHBoxLayout()
        seg.setSpacing(0)
        group = QButtonGroup(self)
        for p in ("now", "today", "fyi"):
            b = QPushButton(theme.LABEL[p])
            b.setCheckable(True)
            b.setChecked(p == r.priority)
            b.setStyleSheet("QPushButton { border:1px solid #D1D1D1; padding:5px 14px; background:white; }"
                            "QPushButton:checked { background:#EBF3FC; color:#0F6CBD; font-weight:600; }")
            b.clicked.connect(lambda _=False, p=p: self._correct(p))
            group.addButton(b)
            seg.addWidget(b)
        seg.addStretch(1)
        self.lay.addLayout(seg)
        self.correct_note = label("Pick where it should go. Your choice is saved; Kizuki never changes its rules on its own.",
                                  "muted", wrap=True)
        self.lay.addWidget(self.correct_note)

        acts = QHBoxLayout()
        acts.setSpacing(8)
        if it.source == "chat" and it.sender != "You":
            vip = QPushButton("Remove from VIP" if is_vip else "Add to VIP")
            vip.setObjectName("secondary")
            vip.clicked.connect(lambda: self._vip(not is_vip))
            acts.addWidget(vip)
        ign = QPushButton("Add to ignore list")
        ign.setObjectName("secondary")
        ign.clicked.connect(self._ignore)
        acts.addWidget(ign)
        acts.addStretch(1)
        self.lay.addSpacing(8)
        self.lay.addLayout(acts)
        done = QPushButton("Mark as handled")
        done.setObjectName("primary")
        done.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        done.clicked.connect(lambda: self.mark_handled.emit(self.entry))
        self.lay.addWidget(done)
        self.action_note = label("", "muted", wrap=True)
        self.lay.addWidget(self.action_note)

        if it.raw_text:
            self.lay.addWidget(section("Raw chat-list text"))
            raw = label(it.raw_text, wrap=True)
            raw.setStyleSheet("font-family:'JetBrains Mono','Cascadia Mono',Consolas,monospace; font-size:12px;"
                              "background:#F7F7F7; border:1px solid #EDEDED; border-radius:6px; padding:8px;")
            self.lay.addWidget(raw)
            cp = QPushButton("Copy raw text")
            cp.setObjectName("secondary")
            cp.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            cp.clicked.connect(lambda: (QGuiApplication.clipboard().setText(it.raw_text),
                                        cp.setText("Copied")))
            self.lay.addWidget(cp)
        self.lay.addStretch(1)
        self.show()

    def _correct(self, p):
        self.correct.emit(self.entry, p)
        self.correct_note.setText(f"Saved: you'd put this in {theme.LABEL[p]}. "
                                  "Your rules stay as they are.")

    def _vip(self, make):
        self.toggle_vip.emit(self.entry, make)
        self.action_note.setText(("Added to VIP." if make else "Removed from VIP.") + " Applies from the next scan.")

    def _ignore(self):
        self.ignore.emit(self.entry)
        self.action_note.setText("Added to the ignore list. Applies from the next scan.")

    def _close(self):
        self.hide()
        self.entry = None
        self.closed.emit()
