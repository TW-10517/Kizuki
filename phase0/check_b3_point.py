"""B3 live check: can Kizuki locate chat-list rows to point at? Prints counts and states only, never names.

Read-only (D-010/D-015): scans, then for each chat reads row rectangles. No highlight is drawn,
Teams is not clicked, focused, scrolled or raised. Checks Teams' foreground/minimised state is unchanged.
"""
import ctypes
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app" / "src"))
import pythoncom  # noqa: E402

from kizuki.point import find_in_teams  # noqa: E402
from kizuki.scan import scan  # noqa: E402
from kizuki.teams_reader import find_teams_window  # noqa: E402

pythoncom.CoInitialize()
u = ctypes.windll.user32
win = find_teams_window()
h = win.element_info.handle if win else 0
before = {"front": u.GetForegroundWindow() == h, "min": bool(u.IsIconic(h))} if h else {}
r = scan(win)
chats = [i for i in r.items if i.source == "chat"][:25]
states = Counter()
unread_states = Counter()
for it in chats:
    st = find_in_teams(it, win).state
    states[st] += 1
    if it.unread_count:
        unread_states[st] += 1
after = {"front": u.GetForegroundWindow() == h, "min": bool(u.IsIconic(h))} if h else {}
print(json.dumps({"scan": r.state, "chats_checked": len(chats), "states": states, "unread_states": unread_states,
                  "teams_before": before, "teams_after": after, "teams_state_unchanged": before == after}))
