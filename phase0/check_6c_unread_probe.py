"""Phase 0 check 6c: where does Teams put the unread state of a chat-list row? (RISK-014)

Read-only, like 6b: reads ONLY the chat-list tree's TreeItems and their own child
elements. Never focuses, clicks or types into Teams.

Prints NO message text or names: every value goes through shape(), which keeps only
known Teams labels, numbers and times and turns everything else into "x".
Output: output/unread_probe.json (for Claude) and the same summary on screen.
"""
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))

from kizuki.teams_reader import find_teams_window  # noqa: E402

LABELS = ["チャット", "グループ", "会議チャット", "ミュート", "最後のメッセージ", "あなた", "連絡可能",
          "バッジ付きチャット数", "コンテキスト", "メニューあり", "未読", "新着", "件", "下書き",
          "既読", "未読メッセージ", "メッセージ", "Unread", "unread", "New", "new", "message", "messages",
          "選択済み", "展開", "折りたたみ", "固定", "お気に入り"]


def shape(n):
    if not n:
        return ""
    out = []
    for t in re.split(r"(\s+)", str(n)):
        if t.isspace():
            out.append(" ")
        elif t in LABELS:
            out.append(f"[{t}]")
        elif re.fullmatch(r"\d+", t):
            out.append("N")
        elif re.fullmatch(r"\d{1,2}:\d{2}|\d{1,2}/\d{1,2}", t):
            out.append("<time>")
        else:
            out.append("x")
    return re.sub(r"(x\s*)+", "x ", "".join(out)).strip()


def safe(f):
    try:
        return f()
    except Exception as e:  # property not supported
        return f"<err {type(e).__name__}>"


def row_facts(item):
    el = item.element_info.element  # IUIAutomationElement
    facts = {
        "name": shape(item.element_info.name),
        "item_status": shape(safe(lambda: el.CurrentItemStatus)),
        "help_text": shape(safe(lambda: el.CurrentHelpText)),
        "aria_properties": shape(safe(lambda: el.CurrentAriaProperties)),
        "localized_type": shape(safe(lambda: el.CurrentLocalizedControlType)),
    }
    leg = safe(item.legacy_properties)
    if isinstance(leg, dict):
        facts["legacy_state"] = leg.get("State")
        facts["legacy_description"] = shape(leg.get("Description"))
        facts["legacy_value"] = shape(leg.get("Value"))
    kids = safe(item.children)
    if isinstance(kids, list):
        facts["children"] = [f"{shape(k.element_info.control_type)}:{shape(k.element_info.name)}" for k in kids][:12]
    return facts


def main():
    win = find_teams_window()
    if win is None:
        print("Teams window not found.")
        return
    import ctypes
    fg_before = ctypes.windll.user32.GetForegroundWindow()
    trees = win.descendants(control_type="Tree")
    rows = []
    for t in trees:
        for i in t.descendants(control_type="TreeItem"):
            rows.append(row_facts(i))
    fg_after = ctypes.windll.user32.GetForegroundWindow()

    summary = {"check": "6c_unread_probe", "trees": len(trees), "rows": len(rows),
               "teams_brought_to_front": fg_after != fg_before and fg_after == win.handle}
    for key in ["item_status", "help_text", "aria_properties", "legacy_state", "legacy_description", "legacy_value"]:
        summary[key] = collections.Counter(str(r.get(key)) for r in rows).most_common(12)
    summary["children_shapes"] = collections.Counter(" | ".join(r.get("children", [])) for r in rows).most_common(15)
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (out / "unread_probe.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
