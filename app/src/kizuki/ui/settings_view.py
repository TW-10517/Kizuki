"""Settings page (approved screen 6): hotkey, your names, pause, Teams check, your data."""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QKeySequenceEdit, QLineEdit, QMessageBox, QPushButton,
                               QScrollArea, QSpinBox, QVBoxLayout, QWidget)

from ..prefs import (add_to_list, get_list, is_paused, remove_from_list, retention_days, set_paused,
                     set_retention_days)
from .people_view import chip, clear
from .views import label


def row(title: str, sub: str, *widgets) -> QFrame:
    f = QFrame()
    h = QHBoxLayout(f)
    h.setContentsMargins(0, 10, 0, 10)
    h.setSpacing(8)
    col = QVBoxLayout()
    col.setSpacing(2)
    col.addWidget(label(title))
    if sub:
        col.addWidget(label(sub, "muted", wrap=True))
    h.addLayout(col, 1)
    for w in widgets:
        h.addWidget(w)
    return f


def group(title: str):
    f = QFrame(objectName="card")
    lay = QVBoxLayout(f)
    lay.setContentsMargins(20, 14, 20, 10)
    lay.setSpacing(0)
    lay.addWidget(label(title, "subtitle"))
    return f, lay


class SettingsPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win = win
        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 16)
        outer.addWidget(label("Settings", "title"))
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        inner = QWidget()
        v = QVBoxLayout(inner)
        v.setContentsMargins(0, 8, 8, 8)
        v.setSpacing(16)
        scroll.setWidget(inner)
        outer.addWidget(scroll, 1)

        g, lay = group("General")
        self.hk_label = QWidget()
        self.hk_keys = QHBoxLayout(self.hk_label)
        self.hk_keys.setContentsMargins(0, 0, 4, 0)
        self.hk_keys.setSpacing(4)
        self.hk_edit = QKeySequenceEdit()
        self.hk_edit.setMaximumSequenceLength(1)
        self.hk_edit.hide()
        self.hk_edit.editingFinished.connect(self._hotkey_set)
        self.hk_btn = QPushButton("Change", objectName="secondary")
        self.hk_btn.clicked.connect(self._hotkey_change)
        self.hk_note = label("", "muted", wrap=True)
        lay.addWidget(row("Brief me shortcut", "Works anywhere in Windows, even when Kizuki is hidden",
                          self.hk_label, self.hk_edit, self.hk_btn))
        lay.addWidget(self.hk_note)

        names = QWidget()
        self.names_box = QHBoxLayout(names)
        self.names_box.setContentsMargins(0, 0, 0, 0)
        self.name_in = QLineEdit(placeholderText="Add a name")
        self.name_in.setFixedWidth(160)
        self.name_in.returnPressed.connect(self._add_name)
        add = QPushButton("Add", objectName="secondary")
        add.clicked.connect(self._add_name)
        lay.addWidget(row("Your name in Teams", "Every way colleagues write it, so Kizuki can spot @mentions",
                          names, self.name_in, add))

        self.pause_btn = QPushButton("Pause", objectName="secondary")
        self.pause_btn.clicked.connect(self._toggle_pause)
        lay.addWidget(row("Pause Kizuki", "Stops scans and turns the shortcut off until you resume", self.pause_btn))
        v.addWidget(g)

        g, lay = group("Teams")
        self.teams_title = label("")
        self.teams_sub = label("", "muted", wrap=True)
        again = QPushButton("Check again", objectName="secondary")
        again.clicked.connect(self.win.brief)
        f = QFrame()
        h = QHBoxLayout(f)
        h.setContentsMargins(0, 10, 0, 10)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.addWidget(self.teams_title)
        col.addWidget(self.teams_sub)
        h.addLayout(col, 1)
        h.addWidget(again)
        lay.addWidget(f)
        v.addWidget(g)

        g, lay = group("Your data")
        self.keep = QSpinBox()
        self.keep.setRange(1, 365)
        self.keep.setSuffix(" days")
        self.keep.editingFinished.connect(self._keep_set)
        lay.addWidget(row("Keep items for", "Older items are deleted at the next scan", self.keep))
        open_b = QPushButton("Open folder", objectName="secondary")
        open_b.clicked.connect(self._open_folder)
        self.folder_row = row("Where it's stored", "On this PC only, encrypted for your Windows account", open_b)
        self.folder_sub = self.folder_row.findChildren(QLabel)[-1]
        lay.addWidget(self.folder_row)
        clear_b = QPushButton("Clear all data…", objectName="danger")
        clear_b.clicked.connect(self._clear_all)
        lay.addWidget(row("Clear all data", "Deletes every item, list and setting. Can't be undone.", clear_b))
        self.data_note = label("", "muted", wrap=True)
        lay.addWidget(self.data_note)
        v.addWidget(g)
        v.addWidget(label("Kizuki 1.0. Reads only the Teams chat list, never opens a chat, "
                          "and sends nothing off this PC.", "muted", wrap=True))
        v.addStretch(1)

    # ---- refresh
    def showEvent(self, e):
        super().showEvent(e)
        self.refresh()

    def refresh(self):
        st = self.win.store()
        hk = self.win.hotkey
        clear(self.hk_keys)
        for k in (hk.text.split("+") if hk else ["–"]):
            cap = QLabel(k, objectName="keycap")
            cap.setFixedHeight(26)
            self.hk_keys.addWidget(cap)
        if hk and not hk.registered and not is_paused(st):
            self.hk_note.setText(f"{hk.text} couldn't be registered: another app uses it. Choose another.")
        clear(self.names_box)
        for n in get_list(st, "display_names"):
            self.names_box.addWidget(chip(n, lambda _=False, n=n: self._remove_name(n)))
        paused = is_paused(st)
        self.pause_btn.setText("Resume" if paused else "Pause")
        self.keep.setValue(retention_days(st))
        folder = str(Path(self.win.db_path()).parent) if self.win.db_path() else ""
        self.folder_sub.setText("Demo data: a temporary folder, not encrypted" if self.win.demo
                                else "On this PC only, encrypted for your Windows account")
        self.folder_sub.setToolTip(folder)
        last = self.win.last
        if last:
            r = last[0]
            from ..scan import MESSAGES
            if r.state == "ok":
                self.teams_title.setText("Kizuki can read the chat list")
                self.teams_sub.setText(f"{r.chats_read} chats found at {self.win.last_time:%H:%M}")
            else:
                self.teams_title.setText(MESSAGES[r.state][0])
                self.teams_sub.setText(MESSAGES[r.state][1])
        else:
            self.teams_title.setText("Not checked yet")
            self.teams_sub.setText("Choose Check again to test it now.")

    # ---- actions
    def _hotkey_change(self):
        self.hk_label.hide()
        self.hk_btn.hide()
        self.hk_edit.clear()
        self.hk_edit.show()
        self.hk_edit.setFocus()
        self.hk_note.setText("Press the new keys, for example Ctrl+Alt+B. Use Ctrl, Alt or Win with a letter or number.")

    def _hotkey_set(self):
        combo = self.hk_edit.keySequence().toString()
        self.hk_edit.hide()
        self.hk_label.show()
        self.hk_btn.show()
        if not combo:
            self.hk_note.setText("")
            return
        ok, msg = self.win.change_hotkey(combo)
        self.hk_note.setText(msg)
        self.refresh()
        self.hk_note.setText(msg)

    def _add_name(self):
        n = self.name_in.text().strip()
        if n:
            add_to_list(self.win.store(), "display_names", n)
            self.name_in.clear()
            self.refresh()

    def _remove_name(self, n):
        remove_from_list(self.win.store(), "display_names", n)
        self.refresh()

    def _toggle_pause(self):
        on = not is_paused(self.win.store())
        set_paused(self.win.store(), on)
        self.win.apply_pause(on)
        self.refresh()

    def _keep_set(self):
        d = set_retention_days(self.win.store(), self.keep.value())
        self.data_note.setText(f"Saved: items older than {d} days are deleted at the next scan.")

    def _open_folder(self):
        p = self.win.db_path()
        if p and Path(p).parent.exists():
            os.startfile(str(Path(p).parent))

    def _clear_all(self):
        if self.win.busy:
            self.data_note.setText("Wait for the scan to finish, then try again.")
            return
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle("Clear all data")
        box.setText("Delete every item, list and setting Kizuki has stored on this PC?")
        box.setInformativeText("This can't be undone. Teams is not affected.")
        delete = box.addButton("Delete everything", QMessageBox.DestructiveRole)
        box.setDefaultButton(box.addButton("Cancel", QMessageBox.RejectRole))
        box.exec()
        if box.clickedButton() is not delete:
            return
        removed = self.win.clear_all_data()
        self.data_note.setText(f"Deleted ({len(removed)} file(s)). Kizuki starts fresh at the next scan.")
        self.refresh()
