"""Kizuki desktop app (B2): main window, tray menu, global hotkey, Brief me flow.

Run: `python -m kizuki app` (live) or `python -m kizuki app --demo` (made-up data, no Teams).
Reading Teams is the same read-only scan() as the command line (D-010): nothing is clicked,
typed, focused or scrolled in Teams.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QThread, Signal
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (QApplication, QButtonGroup, QHBoxLayout, QLabel, QMainWindow, QMenu,
                               QPushButton, QStackedWidget, QSystemTrayIcon, QToolButton, QVBoxLayout,
                               QWidget)

from ..rules import RuleConfig
from . import theme
from .hotkey import DEFAULT as DEFAULT_HOTKEY, GlobalHotkey
from .detail import DetailPanel
from .people_view import PeoplePage
from .settings_view import SettingsPage
from .ask_view import AnswerPanel, AskBox
from .highlight import Highlight
from .views import BriefingView, ScanOverlay, label
from .worker import ScanWorker


def logo_icon(size: int = 64, dot: bool = False) -> QIcon:
    """The approved bubble-and-eye logo, drawn in code (no image files)."""
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    s = size / 32
    bubble = QPainterPath()
    bubble.addRoundedRect(QRectF(3 * s, 4 * s, 26 * s, 18 * s), 3 * s, 3 * s)
    tail = QPainterPath()
    tail.moveTo(8 * s, 21 * s); tail.lineTo(8 * s, 27 * s); tail.lineTo(14 * s, 21 * s); tail.closeSubpath()
    p.fillPath(bubble.united(tail), QColor(theme.ACCENT))
    eye = QPainterPath()
    eye.moveTo(8.5 * s, 13 * s)
    eye.cubicTo(QPointF(10.8 * s, 9.8 * s), QPointF(13.3 * s, 8.4 * s), QPointF(16 * s, 8.4 * s))
    eye.cubicTo(QPointF(18.7 * s, 8.4 * s), QPointF(21.2 * s, 9.8 * s), QPointF(23.5 * s, 13 * s))
    eye.cubicTo(QPointF(21.2 * s, 16.2 * s), QPointF(18.7 * s, 17.6 * s), QPointF(16 * s, 17.6 * s))
    eye.cubicTo(QPointF(13.3 * s, 17.6 * s), QPointF(10.8 * s, 16.2 * s), QPointF(8.5 * s, 13 * s))
    p.fillPath(eye, QColor("white"))
    p.setBrush(QColor(theme.ACCENT)); p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(16 * s, 13 * s), 2.4 * s, 2.4 * s)
    if dot:
        p.setBrush(QColor("#C4314B"))
        p.drawEllipse(QPointF(26 * s, 6 * s), 5 * s, 5 * s)
    p.end()
    return QIcon(pm)


class MainWindow(QMainWindow):
    scan_requested = Signal()
    locate_requested = Signal(object)    # Item: find its Teams row on the scan thread
    scan_done = Signal(object, object)   # ScanResult, Briefing or None

    def __init__(self, store_factory, cfg: RuleConfig, demo=None):
        super().__init__()
        self.store_factory, self.cfg, self.demo = store_factory, cfg, demo
        self.thread = None
        self.worker = None
        self.busy = False
        self.last = None
        self.last_time = None
        self.hotkey = None      # GlobalHotkey, set by run()
        self.tray = None
        self.db_file = None
        self.setWindowTitle("Kizuki")
        self.setWindowIcon(logo_icon())
        self.resize(1100, 760)
        root = QWidget(objectName="ground")
        v = QVBoxLayout(root)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)

        bar = QWidget(objectName="commandBar")
        bar.setFixedHeight(52)
        b = QHBoxLayout(bar)
        b.setContentsMargins(16, 6, 16, 6)
        logo = QLabel()
        logo.setPixmap(logo_icon(22).pixmap(22, 22))
        b.addWidget(logo)
        b.addSpacing(4)
        b.addWidget(QLabel("Kizuki", objectName="appName"))
        b.addSpacing(12)
        self.status = label("No scan yet", "muted")
        b.addWidget(self.status)
        b.addStretch(1)
        self.ask_box = AskBox()
        self.ask_box.returnPressed.connect(lambda: self.ask(self.ask_box.text()))
        b.addWidget(self.ask_box)
        b.addSpacing(12)
        self.brief_btn = QPushButton("Brief me")
        self.brief_btn.setObjectName("primary")
        self.brief_btn.setToolTip("Read the Teams chat list now")
        self.brief_btn.clicked.connect(self.brief)
        b.addWidget(self.brief_btn)
        v.addWidget(bar)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        rail = QWidget(objectName="rail")
        rail.setFixedWidth(68)
        r = QVBoxLayout(rail)
        r.setContentsMargins(0, 8, 0, 8)
        r.setSpacing(2)
        self.pages = QStackedWidget()
        self.briefing = BriefingView()
        self.briefing.retry.connect(self.brief)
        self.detail = DetailPanel()
        self.briefing.row.addWidget(self.detail)
        self.briefing.open_item.connect(self.open_item)
        self.detail.closed.connect(lambda: self.briefing.select(None))
        self.detail.mark_handled.connect(self._handled)
        self.detail.correct.connect(self._correct)
        self.detail.toggle_vip.connect(self._toggle_vip)
        self.detail.ignore.connect(self._ignore)
        self._store = None
        self.answer = AnswerPanel()
        bl = self.briefing.layout()
        bl.insertWidget(bl.indexOf(self.briefing.row), self.answer)
        self.answer.ask.connect(self.ask)
        self.answer.show_in_teams.connect(self.show_in_teams)
        self.answer.open_in_kizuki.connect(self._open_pair)
        self.highlight = Highlight()
        from PySide6.QtGui import QKeySequence, QShortcut
        QShortcut(QKeySequence("Esc"), self, activated=self.highlight.hide)
        self.people = PeoplePage(self.store)
        self.settings = SettingsPage(self)
        self.pages.addWidget(self.briefing)
        group = QButtonGroup(self)
        self.rail_buttons = {}
        for i, (text, page) in enumerate([("Briefing", self.briefing),
                                          ("People", self.people),
                                          ("Settings", self.settings)]):
            if i:
                self.pages.addWidget(page)
            btn = QToolButton(objectName="railButton", text=text, checkable=True)
            btn.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            btn.setIcon(theme.glyph_icon(text.lower(), 20, theme.TEXT2, theme.ACCENT))
            btn.setIconSize(QSize(20, 20))
            btn.setFixedSize(68, 56)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, w=page: self.pages.setCurrentWidget(w))
            self.rail_buttons[text] = btn
            group.addButton(btn)
            r.addWidget(btn)
            if i == 0:
                btn.setChecked(True)
        r.addStretch(1)
        body.addWidget(rail)
        body.addWidget(self.pages, 1)
        v.addLayout(body, 1)
        self.setCentralWidget(root)
        self.overlay = ScanOverlay(root)
        self.overlay.cancel.connect(self.cancel_scan)

    def _placeholder(self, title, note):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.addWidget(label(title, "title"))
        lay.addWidget(label(note, "muted"))
        lay.addStretch(1)
        return w

    # ---- Item detail actions (main-thread store; the scan thread has its own connection)
    def store(self):
        if self._store is None:
            self._store = self.store_factory()
        return self._store

    def _vips(self) -> set:
        from ..prefs import get_list
        return set(get_list(self.store(), "vips"))

    # ---- Settings actions
    def db_path(self):
        return self.db_file

    def change_hotkey(self, combo: str):
        from .hotkey import parse
        parsed = parse(combo)
        if parsed is None:
            return False, f"{combo} can't be used. Use Ctrl, Alt or Win with a letter, digit, Space or F1–F12."
        if self.hotkey is None:
            return False, "Hotkeys aren't available here."
        if not self.hotkey.set_combo(parsed[2]):
            return False, f"{parsed[2]} is used by another app. {self.hotkey.text} is still on."
        self.store().set_setting("hotkey", self.hotkey.text)
        if self.tray:
            self.tray.set_hotkey_text(self.hotkey.text)
        return True, f"Saved. Press {self.hotkey.text} to Brief me."

    def apply_pause(self, on: bool):
        if self.hotkey:
            if on:
                self.hotkey.unregister()
            else:
                self.hotkey.set_combo(self.store().get_setting("hotkey") or self.hotkey.text)
        self.status.setText("Paused" if on else "Resumed")

    def clear_all_data(self) -> list:
        removed = self.store().clear_all()
        self._store = None
        self.last = None
        self.detail.hide()
        self.briefing._clear()
        self.status.setText("All data cleared")
        return removed

    # ---- Ask and point (B3, D-016)
    def ask(self, question: str):
        import copy
        from ..prefs import load_rule_config
        question = (question or "").strip()
        if not question:
            return
        self.ask_box.setText(question)
        self.show_window()
        self.rail_buttons["Briefing"].click()
        r = self.last[0] if self.last else None
        items = r.items if r is not None and r.state == "ok" else None
        cfg = load_rule_config(self.store(), base=copy.deepcopy(self.cfg))
        freq = self.last[1].freq if self.last and self.last[1] else None
        self.answer.show_answer(question, items, cfg, freq, r.chats_read if r else None,
                                r.coverage_ok if r else True)

    def show_in_teams(self, item):
        self._ensure_worker()
        self.answer.set_note("Looking for it in Teams…")
        self.locate_requested.emit(item)

    def _located(self, item, loc):
        if loc.state == "visible":
            if loc.kizuki_on_top:   # Kizuki's own window is in the way: move it, never Teams
                self.showMinimized()
            self.highlight.point_at(loc.rect, loc.message)
            self.answer.set_note("Highlighted in Teams for 6 seconds. Kizuki doesn't click it for you.")
        else:
            self.answer.set_note(loc.message)

    def _open_pair(self, pair):
        from types import SimpleNamespace
        it, r = pair
        entry = next((c.entry for c in self.briefing.cards if c.entry.item is it), None) or \
            SimpleNamespace(item=it, ranking=r)
        self.open_item(entry)

    def open_item(self, entry):
        self.briefing.select(entry)
        freq = self.last[1].freq if self.last and self.last[1] else None
        self.detail.show_entry(entry, freq=freq, is_vip=entry.item.sender in self._vips() or "VIP" in entry.ranking.reasons)

    def _handled(self, entry):
        if entry.item.id is not None:
            self.store().mark_handled(entry.item.id, datetime.now())
        self.briefing.remove(entry)
        self.detail.hide()

    def _correct(self, entry, priority):
        if entry.item.id is not None:
            self.store().correct_priority(entry.item.id, priority)

    def _toggle_vip(self, entry, make):
        from ..prefs import add_to_list, remove_from_list
        (add_to_list if make else remove_from_list)(self.store(), "vips", entry.item.sender)

    def _ignore(self, entry):
        from ..prefs import add_to_list
        add_to_list(self.store(), "ignore", entry.item.sender or entry.item.chat)

    def resizeEvent(self, e):
        self.overlay.setGeometry(self.centralWidget().rect())
        super().resizeEvent(e)

    # ---- Brief me flow
    # UI Automation is COM: every call must come from the same thread that first used it.
    # So one scan thread lives as long as the window, and the main thread never touches Teams.
    def _ensure_worker(self):
        if self.worker is not None:
            return
        self.thread = QThread(self)
        self.worker = ScanWorker(self.store_factory, self.cfg, demo=self.demo)
        self.worker.moveToThread(self.thread)
        self.scan_requested.connect(self.worker.run)
        self.worker.stage.connect(self.overlay.set_stage)
        self.worker.finished.connect(self._done)
        self.worker.failed.connect(self._failed)
        self.locate_requested.connect(self.worker.locate)
        self.worker.located.connect(self._located)
        self.thread.start()

    def brief(self) -> None:
        if self.busy:
            return
        from ..prefs import is_paused
        if is_paused(self.store()):
            self.show_window()
            self.status.setText("Paused. Resume in Settings.")
            return
        self.busy = True
        self.show_window()
        self.pages.setCurrentWidget(self.briefing)
        self.brief_btn.setEnabled(False)
        self.overlay.setGeometry(self.centralWidget().rect())
        self.overlay.set_stage(1, 0)
        self.overlay.show()
        self.overlay.raise_()
        self._ensure_worker()
        self.worker.reset()
        self.scan_requested.emit()

    def _idle(self):
        self.busy = False
        self.overlay.hide()
        self.brief_btn.setEnabled(True)

    def _done(self, result, briefing):
        if not self.busy:   # cancelled: drop the late result
            return
        self._idle()
        self.last = (result, briefing)
        self.last_time = datetime.now()
        self.detail.hide()
        self.briefing.show_result(result, briefing)
        if self.pages.currentWidget() is self.people:
            self.people.refresh()
        if self.pages.currentWidget() is self.settings:
            self.settings.refresh()
        if result.state == "ok":
            self.status.setText(f"Updated {datetime.now():%H:%M}, {result.chats_read} chats read")
        else:
            self.status.setText(f"Couldn't read Teams at {datetime.now():%H:%M}")
        self.scan_done.emit(result, briefing)

    def _failed(self, err: str):
        self._idle()
        self.status.setText("Scan failed")
        from ..scan import ScanResult
        failed = ScanResult("chat_list_not_showing", detail=err)
        self.last, self.last_time = (failed, None), datetime.now()
        self.briefing.show_result(failed, None)
        self.scan_done.emit(failed, None)

    def cancel_scan(self):
        if self.worker:
            self.worker.cancel()
        self._idle()

    def shutdown(self):
        if self.thread is not None:
            self.thread.quit()
            self.thread.wait(10000)
        if self._store is not None:
            self._store.close()
            self._store = None

    def show_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, e):  # closing the window keeps Kizuki in the tray
        if QSystemTrayIcon.isSystemTrayAvailable() and not getattr(self, "_quitting", False):
            e.ignore()
            self.hide()
        else:
            super().closeEvent(e)


class Tray(QSystemTrayIcon):
    def __init__(self, win: MainWindow, hotkey_text: str):
        super().__init__(logo_icon(32))
        self.win = win
        self.setToolTip("Kizuki")
        m = QMenu()
        self.header = QAction("No scan yet", m)
        self.header.setEnabled(False)
        m.addAction(self.header)
        m.addSeparator()
        self.brief_action = m.addAction(f"Brief me\t{hotkey_text}", win.brief)
        m.addAction("Open Kizuki", win.show_window)
        m.addSeparator()
        m.addAction("Quit", self.quit)
        self.setContextMenu(m)
        self.menu = m
        self.activated.connect(lambda reason: win.show_window()
                               if reason == QSystemTrayIcon.Trigger else None)

    def set_hotkey_text(self, text: str):
        self.brief_action.setText(f"Brief me\t{text}")

    def update_from(self, result, briefing):
        now = briefing.counts["now"] if briefing else 0
        self.setIcon(logo_icon(32, dot=now > 0))
        when = f"{datetime.now():%H:%M}"
        if result.state != "ok":
            self.header.setText(f"Couldn't read Teams at {when}")
        elif now:
            self.header.setText(f"{now} need you now (updated {when})")
        else:
            self.header.setText(f"Nothing urgent (updated {when})")
        self.setToolTip(f"Kizuki: {self.header.text()}")

    def quit(self):
        self.win._quitting = True
        QApplication.instance().quit()


def demo_history(store, days: int = 6):
    """Made-up scans over the past days so People & channels has counts in --demo."""
    from datetime import timedelta
    from ..models import Item
    from ..pipeline import process_scan
    people = [("田中 花子", 2, True), ("Sato Ryo", 1, False), ("Watanabe Ken", 1, False),
              ("伊藤 さくら", 1, True), ("鈴木 一郎", 0, True), ("Bot Notifier", 6, True)]
    now = datetime.now()
    for d in range(days, -1, -1):
        items = [Item(source="chat", sender=n, chat="General" if not direct else n,
                      preview=f"(demo message {d})", unread_count=k + (d % 2), is_direct=direct)
                 for n, k, direct in people if k + (d % 2)]
        process_scan(items, store, RuleConfig(), now - timedelta(days=d, hours=1))


def demo_data():
    """Made-up names only (design mock data), so screens can be checked without Teams."""
    from ..briefing import build_briefing
    from ..models import Item
    from ..rules import rank
    from ..scan import ScanResult
    now = datetime.now()
    rows = [
        ("田中 花子", "田中 花子", "至急：出荷数の確認お願いします。今日中に返事ください", "10:14", 1, True),
        ("Watanabe Ken", "Project-X 定例", "@Gokul can you check the PR before lunch?", "9:50", 2, False),
        ("鈴木 一郎", "鈴木 一郎", "今すぐ電話できますか？", "9:41", 1, True),
        ("伊藤 さくら", "伊藤 さくら", "資料を共有しました。確認お願いします", "9:12", 1, True),
        ("Sato Ryo", "General", "忘年会の出欠を金曜までに", "昨日", 3, False),
        ("Kato Takeshi", "Kato Takeshi", "了解です、ありがとうございます", "8:40", 0, True),
    ]
    cfg = RuleConfig(display_names=["Gokul"], vips={"田中 花子"})
    items = []
    for sender, chat, pv, t, unread, direct in rows:
        it = Item(source="chat", sender=sender, chat=chat, preview=pv, raw_time_text=t,
                  unread_count=unread, is_direct=direct)
        it.is_new = True
        kind = "チャット" if direct else "グループ チャット"
        it.raw_text = f"{kind} {chat} 最後のメッセージ {'' if direct else sender + ': '}{pv} {t}"
        if sender == "田中 花子":
            it.unseen_count = 2
        items.append(it)
    b = build_briefing([(i, rank(i, cfg)) for i in items], {}, now)
    return ScanResult("ok", items=items, rows_read=40, chats_read=74, teams=4, unread=5, coverage_ok=True), b


def run(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="kizuki app")
    ap.add_argument("--demo", action="store_true", help="made-up data, no Teams")
    ap.add_argument("--name", action="append")
    ap.add_argument("--screenshot", help="demo only: save the window to this PNG and exit")
    ap.add_argument("--ask", help="demo screenshot: ask this question")
    ap.add_argument("--first-run", action="store_true", help="show First-run setup even if it was done")
    ap.add_argument("--page", default="briefing", choices=["briefing", "people", "settings"], help="demo screenshot page")
    args = ap.parse_args(argv)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(theme.QSS)
    from ..__main__ import default_db, open_store
    if args.demo:
        import tempfile
        from ..prefs import add_to_list
        from ..store import Store
        demo_db = Path(tempfile.mkdtemp(prefix="kizuki-demo-")) / "demo.db"   # never your real data
        seed = Store(demo_db)
        add_to_list(seed, "vips", "田中 花子")
        add_to_list(seed, "ignore", "Bot Notifier")
        add_to_list(seed, "display_names", "Gokul")
        demo_history(seed)
        seed.close()
        factory = lambda: Store(demo_db)
    else:
        factory = lambda: open_store(Path(default_db()))
    win = MainWindow(factory, RuleConfig(display_names=args.name or []), demo=demo_data if args.demo else None)
    win.db_file = str(demo_db) if args.demo else str(default_db())
    from ..prefs import is_paused
    hotkey = GlobalHotkey(app, win.store().get_setting("hotkey") or DEFAULT_HOTKEY)
    if not hotkey.registered and hotkey.text != DEFAULT_HOTKEY:
        hotkey.set_combo(DEFAULT_HOTKEY)        # saved one is now taken: fall back
    if is_paused(win.store()):
        hotkey.unregister()
    hotkey.pressed.connect(win.brief)
    win.hotkey = hotkey
    if QSystemTrayIcon.isSystemTrayAvailable():
        app.tray = Tray(win, hotkey.text)
        win.tray = app.tray
        win.scan_done.connect(app.tray.update_from)
        app.tray.show()
    win.show()
    first = None
    if args.first_run or (not args.demo and win.store().get_setting("setup_done") != "1"):
        from .first_run import FirstRun
        first = FirstRun(win)
        first.show()
        first.check()
    if args.screenshot:
        if not args.demo:
            raise SystemExit("--screenshot is for --demo only (never capture real chats)")
        from PySide6.QtCore import QTimer

        def snap():
            (first or win).grab().save(args.screenshot)
            app.quit()

        def open_first():
            if args.ask:
                win.ask(args.ask)
            elif args.page != "briefing":
                win.rail_buttons[args.page.capitalize()].click()
            elif win.briefing.cards:
                win.open_item(win.briefing.cards[0].entry)

        def show_first():
            if args.ask and win.answer.isVisible():
                btns = [b for b in win.answer.findChildren(QPushButton) if b.text() == "Show in Teams"]
                if btns:
                    btns[0].click()
        if first is None:
            win.brief()
        QTimer.singleShot(1600, show_first)
        QTimer.singleShot(1200, open_first)
        QTimer.singleShot(2200, snap)
    code = app.exec()
    from ..exitguard import arm
    app._exit_log = arm(Path(win.db_file).parent)     # RISK-020: never hang on Quit
    hotkey.unregister()
    win.shutdown()
    return code
