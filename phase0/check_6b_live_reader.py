"""Phase 0 check 6b: live direct reading (D-010) + a real rules-only briefing.

Read-only. Never focuses, clicks or types into Teams. Leave Teams where it is
(background or minimised) and keep it on the Chat view.

Writes, on this PC only:
  output/briefing_live.txt   the briefing, for YOU to read (contains your chat previews)
  output/reader_report.json  counts and label shapes only, no message text (for Claude)
"""
import collections
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "app" / "src"))

from kizuki.briefing import build_briefing  # noqa: E402
from kizuki.parser import detect_new  # noqa: E402
from kizuki.rules import RuleConfig, rank  # noqa: E402
from kizuki.teams_reader import find_teams_window, parse_names, read_chat_list_names  # noqa: E402

LABELS = ["チャット", "グループ", "会議チャット", "ミュート", "最後のメッセージ", "あなた", "連絡可能",
          "バッジ付きチャット数", "コンテキスト", "メニューあり", "未読", "新着", "件", "下書き"]


def shape(n):
    out = []
    for t in re.split(r"(\s+)", n):
        if t.isspace():
            out.append(t)
        elif t in LABELS:
            out.append(f"[{t}]")
        elif re.fullmatch(r"\d+", t):
            out.append("N")
        elif re.fullmatch(r"\d{1,2}:\d{2}|\d{1,2}/\d{1,2}", t):
            out.append("<time>")
        else:
            out.append("x")
    return re.sub(r"(x\s*)+", "x ", "".join(out)).strip()


def main():
    t0 = time.monotonic()
    win = find_teams_window()
    if win is None:
        print("Teams window not found.")
        return
    import ctypes
    was_min = bool(ctypes.windll.user32.IsIconic(win.handle))
    fg_before = ctypes.windll.user32.GetForegroundWindow()
    names = read_chat_list_names(win)
    fg_after = ctypes.windll.user32.GetForegroundWindow()
    read_s = round(time.monotonic() - t0, 2)

    now = datetime.now()
    items = detect_new(parse_names(names), {}, now)
    cfg = RuleConfig(display_names=[])
    pairs = [(it, rank(it, cfg)) for it in items]
    briefing = build_briefing(pairs, {}, now, ai_error="AI not used in this test")
    (HERE / "output").mkdir(exist_ok=True)
    (HERE / "output" / "briefing_live.txt").write_text(briefing.to_text(), encoding="utf-8")

    chats = [i for i in items if i.source == "chat"]
    shapes = collections.Counter(shape(n) for n in names)
    report = {
        "check": "6b_live_reader",
        "teams_was_minimised": was_min,
        "teams_brought_to_front": fg_before != fg_after,
        "read_seconds": read_s,
        "tree_items": len(names),
        "chats": len(chats),
        "teams_with_badges": sum(1 for i in items if i.source == "channel"),
        "chats_with_preview": sum(1 for i in chats if i.preview),
        "chats_with_time": sum(1 for i in chats if i.raw_time_text),
        "muted": sum(1 for i in chats if i.is_muted),
        "from_me": sum(1 for i in chats if i.from_me),
        "unread_detected": sum(1 for i in chats if i.unread_count),
        "briefing_counts": briefing.counts,
        "label_shapes": shapes.most_common(25),
    }
    (HERE / "output" / "reader_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "label_shapes"}, indent=2, ensure_ascii=False))
    print("Your briefing is in output\\briefing_live.txt")


if __name__ == "__main__":
    main()
