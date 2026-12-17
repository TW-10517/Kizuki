"""B1 gate: 10 live scans through kizuki.scan + pipeline. Counts only; never names or text.
Records per scan whether Teams' own window became the foreground or changed minimised state."""
import ctypes, json, sys, time
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.__main__ import open_store  # noqa: E402
from kizuki.pipeline import process_scan  # noqa: E402
from kizuki.rules import RuleConfig  # noqa: E402
from kizuki.scan import scan  # noqa: E402
from kizuki.teams_reader import find_teams_window  # noqa: E402

u = ctypes.windll.user32
win = find_teams_window()
h = win.handle
store = open_store(HERE / "output" / "b1_gate.db")
runs = []
for n in range(1, 11):
    fg0, min0 = u.GetForegroundWindow(), bool(u.IsIconic(h))
    t0 = time.monotonic()
    r = scan(win)
    b = process_scan(r.items, store, RuleConfig(), datetime.now()) if r.state == "ok" else None
    dt = round(time.monotonic() - t0, 2)
    fg1, min1 = u.GetForegroundWindow(), bool(u.IsIconic(h))
    runs.append({"n": n, "state": r.state, "chats": r.chats_read, "unread": r.unread, "coverage_ok": r.coverage_ok,
                 "new": sum(b.counts.values()) if b else None, "s": dt,
                 "teams_activated": fg1 == h and fg0 != h, "minimised_changed": min0 != min1, "teams_was_front": fg0 == h})
    time.sleep(3)
out = {"runs": runs, "max_s": max(x["s"] for x in runs),
       "any_teams_activated": any(x["teams_activated"] for x in runs),
       "any_minimised_changed": any(x["minimised_changed"] for x in runs),
       "unread_values": sorted({x["unread"] for x in runs})}
(HERE / "output" / "b1_gate.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for x in runs: print(x)
print({k: v for k, v in out.items() if k != "runs"})
