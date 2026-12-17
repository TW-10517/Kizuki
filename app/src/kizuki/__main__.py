"""Command line: `python -m kizuki brief` runs one read-only scan and prints the briefing;
`python -m kizuki ask "田中さんから何か来てる？"` answers a question from the chat list (REQ-012).

`--counts-only` prints numbers and the state only, never names or message text
(used when someone other than the user runs it, e.g. during testing).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from .pipeline import process_scan
from .rules import RuleConfig
from .scan import describe, scan


def default_db() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home())
    return Path(base) / "Kizuki" / "kizuki.db"


def open_store(path: Path):
    from .store import Store
    cipher = None
    if sys.platform == "win32":
        from .store import DpapiCipher
        cipher = DpapiCipher()
    return Store(path, cipher=cipher)


def brief(args) -> int:
    t0 = time.monotonic()
    result = scan()
    read_s = time.monotonic() - t0
    briefing = None
    if result.state == "ok":
        store = open_store(Path(args.db))
        cfg = RuleConfig(display_names=args.name or [])
        briefing = process_scan(result.items, store, cfg, datetime.now())
    total_s = time.monotonic() - t0
    if args.counts_only:
        out = {"state": result.state, "rows": result.rows_read, "chats": result.chats_read,
               "teams": result.teams, "unread": result.unread, "coverage_ok": result.coverage_ok,
               "counts": briefing.counts if briefing else None,
               "read_s": round(read_s, 2), "total_s": round(total_s, 2)}
        print(json.dumps(out))
    else:
        print(describe(result, briefing))
    return 0 if result.state == "ok" else 2


def ask(args) -> int:
    from .ask import answer
    from .rules import rank
    from .scan import MESSAGES
    t0 = time.monotonic()
    result = scan()
    if result.state != "ok":
        title, what = MESSAGES[result.state]
        print(json.dumps({"state": result.state}) if args.counts_only else f"{title}\n{what}")
        return 2
    cfg = RuleConfig(display_names=args.name or [])
    now = datetime.now()
    from .parser import detect_new
    items = detect_new(result.items, {}, now)
    pairs = [(i, rank(i, cfg)) for i in items]
    a = answer(args.question, pairs, now, chats_read=result.chats_read,
               coverage_ok=result.coverage_ok, cfg=cfg)
    if args.counts_only:
        print(json.dumps({"state": "ok", "intent": a.query.intent, "has_who": bool(a.query.who),
                          "has_about": bool(a.query.about), "matches": len(a.matches),
                          "chats": result.chats_read, "s": round(time.monotonic() - t0, 2)}))
    else:
        print(a.text)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="kizuki")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief", help="read the Teams chat list once and print the briefing")
    b.add_argument("--db", default=str(default_db()))
    b.add_argument("--name", action="append", help="your name as colleagues write it (for @mentions)")
    b.add_argument("--counts-only", action="store_true", help="print numbers only, no names or text")
    a = sub.add_parser("ask", help="answer a question about Teams from the chat list")
    a.add_argument("question")
    a.add_argument("--name", action="append", help="your name as colleagues write it (for @mentions)")
    a.add_argument("--counts-only", action="store_true", help="print numbers only, no names or text")
    sub.add_parser("app", help="open the Kizuki window (add --demo for made-up data)", add_help=False)
    if argv is None:
        argv = sys.argv[1:]
    if argv[:1] == ["app"]:
        from .ui.app import run
        return run(argv[1:])
    args = p.parse_args(argv)
    return brief(args) if args.cmd == "brief" else ask(args)


if __name__ == "__main__":
    sys.exit(main())
