"""Phase 0 check 6d: CSS class tokens and control types on chat-list rows (RISK-014).
Read-only. Prints only class-name tokens, control types and counts: no names, no message text."""
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))
from kizuki.teams_reader import find_teams_window  # noqa: E402

def toks(s):
    return [t for t in re.split(r"\s+", s or "") if t and re.fullmatch(r"[A-Za-z_][\w-]{0,60}", t)]

def main():
    win = find_teams_window()
    rows = [i for t in win.descendants(control_type="Tree") for i in t.descendants(control_type="TreeItem")]
    row_tok, desc_tok, ctypes_ = collections.Counter(), collections.Counter(), collections.Counter()
    per_row = []
    for r in rows:
        rt = set(toks(r.element_info.class_name))
        ds = r.descendants()
        dt = set()
        for d in ds:
            dt |= set(toks(d.element_info.class_name))
            ctypes_[d.element_info.control_type] += 1
        row_tok.update(rt); desc_tok.update(dt)
        per_row.append({"row_classes": sorted(rt), "n_desc": len(ds), "desc_types": sorted({d.element_info.control_type for d in ds})})
    n = len(rows)
    rare = lambda c: [(k, v) for k, v in c.most_common() if 0 < v < n][:40]
    out = {"rows": n, "row_class_tokens_all": row_tok.most_common(25), "row_class_tokens_some_rows": rare(row_tok),
           "desc_class_tokens_some_rows": rare(desc_tok), "desc_control_types": ctypes_.most_common(),
           "desc_counts": collections.Counter(p["n_desc"] for p in per_row).most_common()}
    (HERE / "output" / "class_probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))

main()
