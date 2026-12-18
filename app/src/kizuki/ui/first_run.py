"""First-run setup (approved screen 1): what Kizuki does, checks from one read-only scan, your names."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from ..prefs import add_to_list, get_list, remove_from_list
from ..scan import setup_checks
from .people_view import chip, clear
from . import theme
from .views import label


def mark(ok: bool) -> QLabel:
    m = QLabel(theme.GLYPH["check" if ok else "cross"])
    m.setFixedWidth(18)
    m.setStyleSheet(f"font-family:'{theme.ICON_FONT}','{theme.ICON_FONT_OLD}'; font-size:14px; padding-top:3px; "
                    f"color:{theme.GOOD if ok else theme.BAD};")
    return m

PROMISES = [("Reads the chat list only", "Names, latest message and time, as shown on the left of Teams."),
            ("Never opens a chat", "Nothing is clicked or typed, so nothing is marked as read."),
            ("Stays on this PC", "Encrypted here, deleted after 30 days. Nothing is sent anywhere.")]


class FirstRun(QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win = win
        self.passed = False
        self.setWindowTitle("Set up Kizuki")
        self.setMinimumWidth(620)
        v = QVBoxLayout(self)
        v.setContentsMargins(28, 24, 28, 20)
        v.setSpacing(8)
        v.addWidget(label("Set up Kizuki", "title"))
        v.addWidget(label("A few checks so your first briefing is right. It takes about a minute.", "muted"))
        v.addSpacing(8)
        for t, d in PROMISES:
            row = QHBoxLayout()
            row.setSpacing(10)
            row.addWidget(mark(True), 0, Qt.AlignTop)
            col = QVBoxLayout()
            col.setSpacing(0)
            col.addWidget(label(t, "strong"))
            col.addWidget(label(d, "muted"))
            row.addLayout(col, 1)
            v.addLayout(row)
        v.addSpacing(8)

        box = QFrame(objectName="card")
        self.checks = QVBoxLayout(box)
        self.checks.setContentsMargins(20, 14, 20, 14)
        self.checks.setSpacing(8)
        v.addWidget(box)

        v.addSpacing(8)
        v.addWidget(label("Your name in Teams", "strong"))
        v.addWidget(label("Add every way colleagues write it, so Kizuki can spot @mentions.", "muted"))
        nrow = QHBoxLayout()
        holder = QWidget()
        self.names = QHBoxLayout(holder)
        self.names.setContentsMargins(0, 0, 0, 0)
        nrow.addWidget(holder)
        self.name_in = QLineEdit(placeholderText="Add another name")
        self.name_in.returnPressed.connect(self._add)
        add = QPushButton("Add", objectName="secondary")
        add.clicked.connect(self._add)
        nrow.addWidget(self.name_in, 1)
        nrow.addWidget(add)
        v.addLayout(nrow)

        v.addSpacing(8)
        foot = QHBoxLayout()
        self.foot_note = label("", "muted")
        foot.addWidget(self.foot_note, 1)
        self.again = QPushButton("Check again", objectName="secondary")
        self.again.clicked.connect(self.check)
        self.finish = QPushButton("Finish", objectName="primary")
        self.finish.clicked.connect(self._finish)
        foot.addWidget(self.again)
        foot.addWidget(self.finish)
        v.addLayout(foot)
        win.scan_done.connect(self._result)
        self._names()
        self._pending()

    def _pending(self):
        clear(self.checks)
        self.checks.addWidget(label("Checking Teams", "subtitle"))
        self.checks.addWidget(label("Reading the Teams chat list…", "muted"))
        self.finish.setEnabled(False)

    def check(self):
        self._pending()
        self.win.brief()

    def _result(self, result, _briefing):
        clear(self.checks)
        items = setup_checks(result)
        ok_n = sum(1 for _, ok, _ in items if ok)
        all_ok = ok_n == len(items)
        self.checks.addWidget(label(f"All {ok_n} checks passed" if all_ok
                                    else f"{len(items) - ok_n} of {len(items)} checks need attention", "subtitle"))
        for title, ok, detail in items:
            row = QHBoxLayout()
            row.setSpacing(10)
            row.addWidget(mark(ok), 0, Qt.AlignTop)
            col = QVBoxLayout()
            col.setSpacing(0)
            col.addWidget(label(title))
            if detail:
                col.addWidget(label(detail, "muted", wrap=True))
            row.addLayout(col, 1)
            self.checks.addLayout(row)
        self.passed = ok_n == len(items)
        self.finish.setEnabled(self.passed)
        self.foot_note.setText("" if self.passed else "Fix the checks marked with a cross, then choose Check again.")
        self.raise_()

    def _names(self):
        clear(self.names)
        for n in get_list(self.win.store(), "display_names"):
            self.names.addWidget(chip(n, lambda _=False, n=n: (remove_from_list(self.win.store(), "display_names", n),
                                                              self._names())))

    def _add(self):
        n = self.name_in.text().strip()
        if n:
            add_to_list(self.win.store(), "display_names", n)
            self.name_in.clear()
            self._names()

    def _finish(self):
        self.win.store().set_setting("setup_done", "1")
        self.accept()
