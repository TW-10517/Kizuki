"""Command line: `python -m kizuki brief` runs one read-only scan and prints the briefing.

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


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="kizuki")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("brief", help="read the Teams chat list once and print the briefing")
    b.add_argument("--db", default=str(default_db()))
    b.add_argument("--name", action="append", help="your name as colleagues write it (for @mentions)")
    b.add_argument("--counts-only", action="store_true", help="print numbers only, no names or text")
    args = p.parse_args(argv)
    return brief(args)


if __name__ == "__main__":
    sys.exit(main())
