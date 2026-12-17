"""B2 live check: open the real window, run Brief me twice, record counts only (no screenshot,
no names). Checks Teams was never activated, and the hotkey and tray work.
The main thread never uses UI Automation (the app's scan thread does)."""
import ctypes, ctypes.wintypes as W, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from kizuki.__main__ import open_store  # noqa: E402
from kizuki.rules import RuleConfig  # noqa: E402
from kizuki.ui import theme  # noqa: E402
from kizuki.ui.app import MainWindow, Tray  # noqa: E402
from kizuki.ui.hotkey import GlobalHotkey  # noqa: E402

u = ctypes.windll.user32
def teams_handle():
    found = []
    def cb(h, _):
        c = ctypes.create_unicode_buffer(64); u.GetClassNameW(h, c, 64)
        if c.value == "TeamsWebView" and u.IsWindowVisible(h):
            found.append(h)
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, W.HWND, W.LPARAM)(cb), 0)
    return found[0] if found else None

teams = teams_handle()
app = QApplication(sys.argv[:1]); app.setQuitOnLastWindowClosed(False); app.setStyleSheet(theme.QSS)
win = MainWindow(lambda: open_store(HERE / "output" / "b2_live.db"), RuleConfig())
hk = GlobalHotkey(app)
app.tray = Tray(win, hk.text); win.scan_done.connect(app.tray.update_from); app.tray.show()
runs = []

def record(result, briefing):
    runs.append({"state": result.state, "chats": result.chats_read, "coverage_ok": result.coverage_ok,
                 "counts": briefing.counts if briefing else None,
                 "teams_in_front": u.GetForegroundWindow() == teams,
                 "teams_minimised": bool(u.IsIconic(teams)) if teams else None,
                 "widgets_in_list": win.briefing.list.count()})
    QTimer.singleShot(1500, start) if len(runs) == 1 else QTimer.singleShot(500, finish)

def finish():
    print(json.dumps({"hotkey_registered": hk.registered, "tray_visible": app.tray.isVisible(),
                      "tray_header_set": bool(app.tray.header.text()), "before": before, "runs": runs}))
    hk.unregister(); win._quitting = True; win.shutdown(); app.quit()

win.scan_done.connect(record)
win.show()
before = []
def start():
    before.append({"teams_in_front": u.GetForegroundWindow() == teams, "teams_minimised": bool(u.IsIconic(teams))})
    win.brief()
QTimer.singleShot(300, start)
QTimer.singleShot(120000, finish)
app.exec()
