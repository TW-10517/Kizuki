"""Phase 0 check 6: can Teams' text be read directly (UI Automation)?

Read-only: walks the Teams window's accessibility tree and writes what it
finds to output/uia_dump.txt. Never clicks, focuses or types.
The dump may contain message previews: delete it when Phase 0 is done.
"""
import json
import re
from pathlib import Path

from pywinauto import Desktop

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
LIMIT = 4000


def main():
    pattern = re.compile(CFG["teams_title_regex"])
    teams = next((w for w in Desktop(backend="uia").windows() if pattern.match(w.window_text())), None)
    if not teams:
        print("Teams window not found.")
        return
    named, rows, types = 0, [], {}
    for el in teams.descendants()[:LIMIT]:
        info = el.element_info
        ctype, name = info.control_type, (info.name or "").strip()
        types[ctype] = types.get(ctype, 0) + 1
        if name:
            named += 1
            rows.append(f"{ctype}\t{name[:200]}")
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (out / "uia_dump.txt").write_text("\n".join(rows), encoding="utf-8")
    listitems = types.get("ListItem", 0) + types.get("TreeItem", 0)
    print(json.dumps({"check": "6_uia", "elements_with_text": named, "list_or_tree_items": listitems,
                      "control_types": types,
                      "verdict": "LIKELY USABLE" if listitems > 5 and named > 50 else "LIKELY NOT USABLE (OCR only)"},
                     indent=2))
    print("Open output/uia_dump.txt: if you can see chat names and previews, direct reading works.")


if __name__ == "__main__":
    main()
