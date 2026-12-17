"""Phase 0 check 6i: read the chat list while Teams is minimised. Read-only. Counts only.
Records minimised state and the foreground window before and after, by Teams' own handle."""
import ctypes, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.teams_reader import find_teams_window, parse_names  # noqa: E402

u = ctypes.windll.user32
win = find_teams_window()
h = win.handle
before = {"minimised": bool(u.IsIconic(h)), "teams_in_front": u.GetForegroundWindow() == h}
t0 = time.monotonic()
err, n_items, n_unread, n_trees, n_rows = None, 0, 0, 0, 0
try:
    trees = win.descendants(control_type="Tree")
    n_trees = len(trees)
    names = [i.element_info.name or "" for t in trees for i in t.descendants(control_type="TreeItem")]
    n_rows = len(names)
    items = parse_names(names)
    n_items, n_unread = len(items), sum(1 for i in items if i.unread_count)
except Exception as e:
    err = f"{type(e).__name__}: {e}"
after = {"minimised": bool(u.IsIconic(h)), "teams_in_front": u.GetForegroundWindow() == h}
out = {"check": "6i_minimised", "before": before, "after": after, "seconds": round(time.monotonic() - t0, 2),
       "trees": n_trees, "rows": n_rows, "items": n_items, "unread": n_unread, "error": err}
(HERE / "output" / "minimised_probe.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
