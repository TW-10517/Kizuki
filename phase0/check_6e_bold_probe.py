"""Phase 0 check 6e: is an unread chat shown as bold text, or counted in a section badge? (RISK-014)
Read-only. Prints only numbers, font weights and known labels; never names or message text."""
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.teams_reader import find_teams_window  # noqa: E402
import comtypes.client  # noqa: E402

UIA_TextPatternId, FontWeight = 10014, 40007

def weight(el):
    try:
        import comtypes.gen.UIAutomationClient as U
        p = el.GetCurrentPattern(UIA_TextPatternId)
        if not p:
            return None
        tp = p.QueryInterface(U.IUIAutomationTextPattern)
        v = tp.DocumentRange.GetAttributeValue(FontWeight)
        return v if isinstance(v, int) else "mixed/none"
    except Exception as e:
        return f"err {type(e).__name__}"

def main():
    win = find_teams_window()
    rows = [i for t in win.descendants(control_type="Tree") for i in t.descendants(control_type="TreeItem")]
    badges, per_row = [], []
    for idx, r in enumerate(rows):
        name = r.element_info.name or ""
        if "バッジ付きチャット数" in name:
            nums = re.findall(r"(?<!\S)(\d+)(?=\s+バッジ付きチャット数)", name)
            badges.append({"row": idx, "badge_count": nums})
        texts = [d for d in r.descendants() if d.element_info.control_type == "Text"]
        ws = [weight(d.element_info.element) for d in texts]
        own = weight(r.element_info.element)
        per_row.append({"row": idx, "row_weight": own, "text_weights": ws})
    out = {"rows": len(rows), "section_badges": badges,
           "row_weight_counts": collections.Counter(str(p["row_weight"]) for p in per_row).most_common(),
           "text_weight_counts": collections.Counter(str(w) for p in per_row for w in p["text_weights"]).most_common(),
           "rows_with_bold": [p for p in per_row if any(isinstance(w, int) and w >= 600 for w in p["text_weights"] + [p["row_weight"]])]}
    (HERE / "output" / "bold_probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))

main()
