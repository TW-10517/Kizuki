"""Phase 0 check 6f: chat-list structure (sections, collapsed/expanded, offscreen, scroll). Read-only.
Never expands, scrolls or clicks. Prints only labels, numbers and states; names become "x"."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
sys.path.insert(0, str(HERE))
from kizuki.teams_reader import find_teams_window, parse_chat_item  # noqa: E402
from check_6c_unread_probe import shape  # noqa: E402

def scroll_info(el):
    try:
        import comtypes.gen.UIAutomationClient as U
        p = el.GetCurrentPattern(10004)
        if not p:
            return None
        s = p.QueryInterface(U.IUIAutomationScrollPattern)
        return {"v_pct": round(s.CurrentVerticalScrollPercent, 1), "v_view_pct": round(s.CurrentVerticalViewSize, 1),
                "v_scrollable": bool(s.CurrentVerticallyScrollable)}
    except Exception as e:
        return f"err {type(e).__name__}"

def main():
    win = find_teams_window()
    trees = win.descendants(control_type="Tree")
    out = {"trees": []}
    for t in trees:
        node = {"scroll_tree": scroll_info(t.element_info.element), "scroll_ancestors": [], "rows": []}
        p = t.element_info.element
        try:
            walker = __import__("pywinauto").uia_defines.IUIA().iuia.RawViewWalker
            a = walker.GetParentElement(p)
            for _ in range(6):
                if not a:
                    break
                si = scroll_info(a)
                if si:
                    node["scroll_ancestors"].append(si)
                a = walker.GetParentElement(a)
        except Exception as e:
            node["scroll_ancestors"].append(f"err {type(e).__name__}")
        for i in t.descendants(control_type="TreeItem"):
            el = i.element_info.element
            try:
                lvl = el.GetCurrentPropertyValue(30154)  # Level (aria-level)
            except Exception:
                lvl = None
            try:
                ec = el.GetCurrentPropertyValue(30070)  # ExpandCollapseState
            except Exception:
                ec = None
            off = bool(el.CurrentIsOffscreen)
            name = i.element_info.name or ""
            node["rows"].append({"lvl": lvl, "expand": ec, "off": off, "is_chat": parse_chat_item(name) is not None,
                                 "kids": len(i.children()), "shape": shape(name)[:60] if parse_chat_item(name) is None else "chat"})
        out["trees"].append(node)
    (HERE / "output" / "structure_probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    for n in out["trees"]:
        print("tree scroll", n["scroll_tree"], "ancestors", n["scroll_ancestors"])
        for r in n["rows"]:
            print(r)

main()
