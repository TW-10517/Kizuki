"""Phase 0 check 6j (D-015): are the newest chats among the rows Teams has rendered? Read-only, counts only.
New messages move a chat to the top of its section, so coverage holds when each section's first
rows are rendered. Reports, per section header, whether it is rendered and how many chat rows follow."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.teams_reader import find_teams_window, parse_chat_item  # noqa: E402

win = find_teams_window()
rows = [i for t in win.descendants(control_type="Tree") for i in t.descendants(control_type="TreeItem")]
sections, cur = [], None
for i in rows:
    el = i.element_info.element
    lvl = el.GetCurrentPropertyValue(30154)
    it = parse_chat_item(i.element_info.name or "")
    if lvl == 1:
        cur = {"label": "チャット" if (i.element_info.name or "").strip() in ("チャット", "Chats") else
               ("お気に入り" if (i.element_info.name or "").strip() in ("お気に入り", "Favorites") else "other"),
               "expanded": el.GetCurrentPropertyValue(30070) == 1, "chat_rows": 0, "unread": 0, "unread_positions": []}
        sections.append(cur)
    elif cur is not None and it is not None:
        cur["chat_rows"] += 1
        if it.unread_count:
            cur["unread"] += 1; cur["unread_positions"].append(cur["chat_rows"])
out = {"rows": len(rows), "sections": [s for s in sections if s["chat_rows"] or s["label"] != "other"]}
(HERE / "output" / "coverage_probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
