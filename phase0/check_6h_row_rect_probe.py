"""Phase 0 check 6h (T-031): can Kizuki find where a Teams chat row is on screen? Read-only.
Reads BoundingRectangle and IsOffscreen of chat-list rows. Prints numbers only, never names."""
import ctypes, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.teams_reader import find_teams_window, parse_chat_item  # noqa: E402

def main():
    u = ctypes.windll.user32
    win = find_teams_window()
    fg = u.GetForegroundWindow()
    w = win.rectangle()
    rows = [i for t in win.descendants(control_type="Tree") for i in t.descendants(control_type="TreeItem")]
    on, off, inside, sizes, unread_on = 0, 0, 0, [], None
    for i in rows:
        it = parse_chat_item(i.element_info.name or "")
        if it is None:
            continue
        r = i.rectangle()
        if i.element_info.element.CurrentIsOffscreen or r.width() == 0:
            off += 1; continue
        on += 1
        sizes.append((r.width(), r.height()))
        if w.left <= r.left and r.right <= w.right and w.top <= r.top and r.bottom <= w.bottom:
            inside += 1
        if it.unread_count:
            unread_on = {"x": r.left - w.left, "y": r.top - w.top, "w": r.width(), "h": r.height()}
    out = {"teams_window": [w.width(), w.height()], "chat_rows_onscreen": on, "chat_rows_offscreen": off,
           "onscreen_inside_window": inside, "row_sizes": sorted(set(sizes))[:5], "unread_row_rect_in_window": unread_on,
           "teams_brought_to_front": u.GetForegroundWindow() != fg and u.GetForegroundWindow() == win.handle,
           "teams_minimised": bool(u.IsIconic(win.handle))}
    (HERE / "output" / "row_rect_probe.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))

main()
