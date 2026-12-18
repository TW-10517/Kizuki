"""Exit watchdog (RISK-020): if Kizuki hasn't exited within a few seconds of Quit, write where each
thread is stuck to exit-hang.log and end the process, so the user never needs Task Manager.

The countdown stays armed until the process ends (a hang can happen in teardown, after any code of
ours has run). On a normal exit the log stays empty; a non-empty log means the last exit hung.
The log holds only file names, line numbers and function names: no chat text, names or settings.
"""
from __future__ import annotations

import faulthandler
from pathlib import Path

LOG_NAME = "exit-hang.log"


def last_exit_hung(folder: Path) -> bool:
    p = folder / LOG_NAME
    return p.exists() and p.stat().st_size > 0


def arm(folder: Path, seconds: float = 20.0):
    """Start the countdown. A previous hang log is kept as exit-hang-previous.log.
    Returns the open log file; keep a reference so it stays open until the process ends."""
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / LOG_NAME
    if last_exit_hung(folder):
        p.replace(folder / "exit-hang-previous.log")
    f = open(p, "w", encoding="utf-8")
    faulthandler.dump_traceback_later(seconds, exit=True, file=f)
    return f
