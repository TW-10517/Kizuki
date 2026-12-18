"""People & channels page (approved screen 5): who messages you, your lists, rule points, rule test."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                               QScrollArea, QSpinBox, QVBoxLayout, QWidget)

from ..people import test_rules, who_messages_you
from ..prefs import add_to_list, get_list, get_points, load_rule_config, remove_from_list, set_points
from ..rules import NOW_AT, TODAY_AT
from . import theme
from .views import Avatar, label

LIST_INFO = [("vips", "VIP", "vip"), ("ignore", "Ignore", "ignore"),
             ("urgent_keywords", "Urgent keywords", "urgent"), ("request_keywords", "Request keywords", "request")]
POINT_NAMES = [("mention", "Mentions you"), ("direct", "Direct chat"), ("vip", "VIP"), ("urgent", "Urgent keyword"),
               ("request", "Request keyword"), ("frequent_direct", "Writes often"),
               ("question_direct", "Question in a direct chat"), ("busy_channel", "Busy channel"),
               ("reaction", "Reaction only"), ("ignore", "Ignore list")]


def card(title: str):
    f = QFrame(objectName="card")
    lay = QVBoxLayout(f)
    lay.setContentsMargins(20, 16, 20, 16)
    lay.setSpacing(8)
    lay.addWidget(label(title, "subtitle"))
    return f, lay


def chip(text: str, on_remove=None) -> QWidget:
    w = QFrame(objectName="tag")
    w.setFixedHeight(26)
    h = QHBoxLayout(w)
    h.setContentsMargins(8, 2, 2 if on_remove else 8, 2)
    h.setSpacing(2)
    h.addWidget(QLabel(text))
    if on_remove:
        x = QPushButton(theme.GLYPH["close"], objectName="iconButton")
        x.setStyleSheet("font-size:8px;")
        x.setFixedSize(20, 20)
        x.setToolTip(f"Remove {text}")
        x.clicked.connect(on_remove)
        h.addWidget(x)
    return w


def clear(lay):
    while lay.count():
        it = lay.takeAt(0)
        if it.widget():
            it.widget().deleteLater()
        elif it.layout():
            clear(it.layout())


class PeoplePage(QWidget):
    def __init__(self, store_getter):
        super().__init__()
        self.store = store_getter
        self.kind = "people"
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 16)
        outer.setSpacing(2)
        outer.addWidget(label("People & channels", "title"))
        outer.addWidget(label("Who writes to you, and the lists and points Kizuki ranks with.", "muted"))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        grid = QGridLayout(inner)
        grid.setContentsMargins(0, 12, 8, 8)
        grid.setSpacing(16)
        scroll.setWidget(inner)
        outer.addWidget(scroll, 1)

        who, self.who_lay = card("Who messages you")
        tabs = QHBoxLayout()
        self.tab_buttons = {}
        for k, t in (("people", "People"), ("chats", "Chats && channels")):
            b = QPushButton(t, objectName="tab", checkable=True)
            b.clicked.connect(lambda _=False, k=k: self._tab(k))
            tabs.addWidget(b)
            self.tab_buttons[k] = b
        tabs.addStretch(1)
        self.who_lay.addLayout(tabs)
        self.rows = QGridLayout()
        self.rows.setHorizontalSpacing(16)
        self.rows.setVerticalSpacing(6)
        self.who_lay.addLayout(self.rows)
        self.who_lay.addWidget(label("Counts are estimates: Kizuki sees only the latest message of each chat "
                                     "when it scans.", "muted", wrap=True))
        self.who_lay.addStretch(1)
        grid.addWidget(who, 0, 0, 2, 1)

        lists, self.lists_lay = card("Lists")
        self.list_box = QVBoxLayout()
        self.lists_lay.addLayout(self.list_box)
        add = QHBoxLayout()
        self.add_text = QLineEdit(placeholderText="Add a name or word")
        self.add_kind = QComboBox()
        for key, title, _ in LIST_INFO:
            self.add_kind.addItem(title, key)
        b = QPushButton("Add", objectName="secondary")
        b.clicked.connect(self._add)
        self.add_text.returnPressed.connect(self._add)
        add.addWidget(self.add_text, 1)
        add.addWidget(self.add_kind)
        add.addWidget(b)
        self.lists_lay.addLayout(add)
        grid.addWidget(lists, 0, 1)

        pts, pl = card("Rule points")
        self.point_grid = QGridLayout()
        self.point_grid.setHorizontalSpacing(16)
        pl.addLayout(self.point_grid)
        pl.addWidget(label(f"A chat goes to Now at {NOW_AT} points, Today at {TODAY_AT}, and FYI below that.",
                           "muted", wrap=True))
        row = QHBoxLayout()
        self.edit_btn = QPushButton("Edit points", objectName="secondary", checkable=True)
        self.edit_btn.toggled.connect(self._edit_points)
        test = QPushButton("Test on recent items", objectName="secondary")
        test.clicked.connect(self._test)
        row.addWidget(self.edit_btn)
        row.addWidget(test)
        row.addStretch(1)
        pl.addLayout(row)
        self.test_note = label("", "muted", wrap=True)
        pl.addWidget(self.test_note)
        grid.addWidget(pts, 1, 1)
        grid.setColumnStretch(0, 3)
        grid.setColumnStretch(1, 2)
        self._last_test = None
        self.tab_buttons["people"].setChecked(True)

    # ---- refresh
    def refresh(self):
        self._fill_who()
        self._fill_lists()
        self._fill_points()

    def showEvent(self, e):
        super().showEvent(e)
        self.refresh()

    def _tab(self, k):
        self.kind = k
        for kk, b in self.tab_buttons.items():
            b.setChecked(kk == k)
        self._fill_who()

    def _fill_who(self):
        clear(self.rows)
        for c, h in enumerate(("", "Name", "This week", "Today", "")):
            lb = label(h, "muted")
            if c in (2, 3):
                lb.setAlignment(Qt.AlignRight)
            self.rows.addWidget(lb, 0, c)
        data = who_messages_you(self.store(), datetime.now(), kind=self.kind)
        if not data:
            self.rows.addWidget(label("No history yet. Counts build up as Kizuki scans.", "muted"), 1, 0, 1, 5)
        for i, p in enumerate(data, start=1):
            self.rows.addWidget(Avatar(p.name, square=self.kind != "people", size=28), i, 0)
            self.rows.addWidget(label(p.name), i, 1)
            for c, v in ((2, str(p.week)), (3, str(p.today) if self.kind == "people" else "–")):
                n = label(v, "body2")
                n.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.rows.addWidget(n, i, c)
            if p.status == "vip":
                self.rows.addWidget(QLabel("VIP", objectName="chip"), i, 4, Qt.AlignLeft | Qt.AlignVCenter)
            elif p.status == "ignored":
                self.rows.addWidget(label("Ignored", "muted"), i, 4)
            elif self.kind == "people":
                b = QPushButton("Add to VIP", objectName="subtle")
                b.clicked.connect(lambda _=False, n=p.name: self._change("vips", n, True))
                self.rows.addWidget(b, i, 4)
        self.rows.setColumnStretch(1, 1)

    def _fill_lists(self):
        clear(self.list_box)
        pts = get_points(self.store())
        for key, title, pk in LIST_INFO:
            head = QHBoxLayout()
            head.addWidget(label(title, "strong"))
            head.addStretch(1)
            head.addWidget(label(f"{pts[pk]:+d} points".replace("-", "−"), "muted"))
            self.list_box.addLayout(head)
            flow = QHBoxLayout()
            flow.setSpacing(6)
            vals = get_list(self.store(), key)
            for v in vals:
                flow.addWidget(chip(v, lambda _=False, k=key, v=v: self._change(k, v, False)))
            if not vals:
                flow.addWidget(label("None yet", "muted"))
            flow.addStretch(1)
            self.list_box.addLayout(flow)

    def _fill_points(self, editing: bool = False):
        clear(self.point_grid)
        pts = get_points(self.store())
        self.spins = {}
        for i, (k, name) in enumerate(POINT_NAMES):
            r, c = divmod(i, 2)
            self.point_grid.addWidget(label(name), r, c * 2)
            if editing:
                s = QSpinBox()
                s.setRange(-200, 200)
                s.setValue(pts[k])
                self.spins[k] = s
                self.point_grid.addWidget(s, r, c * 2 + 1)
            else:
                v = label(f"{pts[k]:+d}".replace("-", "−"), "strong")
                v.setAlignment(Qt.AlignRight)
                self.point_grid.addWidget(v, r, c * 2 + 1)

    # ---- actions
    def _change(self, key, value, add):
        (add_to_list if add else remove_from_list)(self.store(), key, value)
        self.test_note.setText("Saved. Takes effect at the next scan.")
        self.refresh()

    def _add(self):
        text = self.add_text.text().strip()
        if text:
            self._change(self.add_kind.currentData(), text, True)
            self.add_text.clear()

    def _edit_points(self, on):
        if on:
            self.edit_btn.setText("Save points")
            self._fill_points(editing=True)
        else:
            set_points(self.store(), {k: s.value() for k, s in self.spins.items()})
            self.edit_btn.setText("Edit points")
            self._fill_points()
            self._fill_lists()
            self.test_note.setText("Points saved. Takes effect at the next scan.")

    def _test(self):
        res = test_rules(self.store(), load_rule_config(self.store()))
        if not res.total:
            self.test_note.setText("No recent items yet. Run Brief me first.")
            return
        c = res.counts
        self.test_note.setText(f"With these rules, your last {res.total} items would be {c['now']} Now, "
                               f"{c['today']} Today and {c['fyi']} FYI; {res.moved} would move. "
                               "The test changes nothing.")
