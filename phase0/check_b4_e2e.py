"""B4 live end-to-end check, counts only (never names or text).

Real window + real scan thread + temp database (not your real data): Brief me, ask standard
questions, Show in Teams on the first match that is visible. Read-only: Teams is never clicked,
focused, scrolled or raised; the highlight is Kizuki's own click-through window.
"""
import ctypes
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "src"))
from PySide6.QtCore import QObject, QTimer, Slot  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from kizuki.ask import answer  # noqa: E402
from kizuki.prefs import load_rule_config  # noqa: E402
from kizuki.rules import RuleConfig  # noqa: E402
from kizuki.store import Store  # noqa: E402
from kizuki.teams_reader import teams_window_handles  # noqa: E402
from kizuki.ui.app import MainWindow  # noqa: E402
from kizuki.ui.ask_view import ranked_pairs  # noqa: E402

QS = ["What needs me?", "Anything urgent today?", "Unread?", "今日の未読は？", "確認について", "至急"]
u = ctypes.windll.user32
teams = (teams_window_handles() or [0])[0]
state = lambda: {"front": u.GetForegroundWindow() == teams, "min": bool(u.IsIconic(teams))}
app = QApplication([])
db = Path(tempfile.mkdtemp(prefix="kizuki-e2e-")) / "e2e.db"
win = MainWindow(lambda: Store(db), RuleConfig())
win.db_file = str(db)
out = {"teams_before": state()}


def after_scan(result, briefing):
    win.scan_done.disconnect(after_scan)
    out["scan"] = {"state": result.state, "chats": result.chats_read, "coverage_ok": result.coverage_ok,
                   "counts": briefing.counts if briefing else None}
    cfg = load_rule_config(win.store(), base=RuleConfig())
    pairs = ranked_pairs(result.items, cfg, briefing.freq if briefing else None)
    out["questions"] = {}
    for q in QS:
        a = answer(q, pairs, __import__("datetime").datetime.now(), result.chats_read, result.coverage_ok, cfg)
        out["questions"][q] = len(a.matches)
        for m in a.matches:
            if m.item.source == "chat" and m.item not in candidates:
                candidates.append(m.item)
    del candidates[8:]
    out["point_states"] = []
    win.worker.located.connect(recv.located)   # QObject slot on the main thread: queued, never on the scan thread
    next_candidate()


candidates = []


def next_candidate():
    if not candidates:
        QTimer.singleShot(500, finish)
        return
    win.show_in_teams(candidates.pop(0))


class Receiver(QObject):
    @Slot(object, object)
    def located(self, item, loc):
        out["point_states"].append(loc.state + ("+kizuki_moved" if loc.kizuki_on_top else ""))
        if loc.state == "visible":
            out["highlight_shown"] = win.highlight.isVisible()
            QTimer.singleShot(2500, finish)
        else:
            next_candidate()


recv = Receiver()
done = []


def finish():
    if done:
        return
    done.append(1)
    out["teams_after"] = state()
    out["teams_state_unchanged"] = out["teams_before"] == out["teams_after"]
    print(json.dumps(out, ensure_ascii=False))
    win.shutdown()
    app.quit()


win.scan_done.connect(after_scan)
win.show()
QTimer.singleShot(300, win.brief)
QTimer.singleShot(60000, finish)
app.exec()
