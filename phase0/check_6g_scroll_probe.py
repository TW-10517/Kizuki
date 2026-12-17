"""Phase 0 check 6g: read the whole virtualised chat list by moving its scroll position (RISK-016).

Uses only UI Automation ScrollPattern.SetScrollPercent on the chat-list tree: no focus, no click,
no keys. Restores the original scroll position at the end. Prints counts only; chat names are
hashed for de-duplication and never printed or saved.
"""
import ctypes, hashlib, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.teams_reader import find_teams_window, parse_chat_item, parse_team_badge  # noqa: E402
import comtypes.client  # noqa: E402,F401

NO_SCROLL = -1.0
SETTLE = 0.35


def h(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def main():
    import comtypes.gen.UIAutomationClient as U
    win = find_teams_window()
    if win is None:
        print("Teams window not found."); return
    tree = win.descendants(control_type="Tree")[0]
    sp = tree.element_info.element.GetCurrentPattern(10004).QueryInterface(U.IUIAutomationScrollPattern)
    start_pct, view = sp.CurrentVerticalScrollPercent, sp.CurrentVerticalViewSize
    fg_before = ctypes.windll.user32.GetForegroundWindow()
    focus_before = win.is_active() if hasattr(win, "is_active") else None
    t0 = time.monotonic()

    seen, chats, unread, teams, per_step = set(), set(), set(), set(), []
    step = max(5.0, view * 0.8)
    pcts, p = [], 0.0
    while p < 100.0:
        pcts.append(round(p, 1)); p += step
    pcts.append(100.0)
    errors = []
    for pct in pcts:
        try:
            sp.SetScrollPercent(NO_SCROLL, pct)
        except Exception as e:
            errors.append(f"{pct}: {type(e).__name__}"); continue
        time.sleep(SETTLE)
        new = 0
        for i in tree.descendants(control_type="TreeItem"):
            name = i.element_info.name or ""
            k = h(name)
            if k in seen:
                continue
            seen.add(k); new += 1
            it = parse_chat_item(name)
            if it is not None:
                chats.add(h(it.chat))
                if it.unread_count:
                    unread.add(h(it.chat))
            elif parse_team_badge(name) is not None:
                teams.add(k)
        per_step.append((pct, new))
    try:
        sp.SetScrollPercent(NO_SCROLL, start_pct)
    except Exception as e:
        errors.append(f"restore: {type(e).__name__}")
    time.sleep(SETTLE)
    end_pct = sp.CurrentVerticalScrollPercent
    fg_after = ctypes.windll.user32.GetForegroundWindow()
    out = {"check": "6g_scroll_probe", "seconds": round(time.monotonic() - t0, 2),
           "view_pct": round(view, 1), "start_pct": round(start_pct, 1), "end_pct": round(end_pct, 1),
           "restored": abs(end_pct - start_pct) < 1.0, "steps": per_step,
           "unique_rows": len(seen), "unique_chats": len(chats), "unread_chats": len(unread), "teams": len(teams),
           "teams_was_front_before": fg_before == win.handle, "foreground_changed": fg_after != fg_before, "teams_brought_to_front": fg_after == win.handle and fg_before != win.handle,
           "errors": errors}
    (HERE / "output" / "scroll_probe.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
