"""Phase 0 check 1 (stop/go): a scan never marks anything as read.

What it does, in order:
  1. Waits until you have not touched keyboard or mouse for 3 s
  2. Brings Teams forward and switches to Activity FIRST
  3. Screenshots Activity, then Chat (Unread filter), then Teams/Channels
  4. Switches Teams back to Activity, restores your window (and minimises
     Teams again if it was minimised)

It never clicks inside Teams and never types text: it only sends the
navigation shortcuts in config.json. Any real input from you stops it.

Usage:
  python check_1_capture.py            full scan
  python check_1_capture.py --focus-only   only brings Teams forward, screenshots, restores
                                            (tests whether focus alone marks a chat read)

Screenshots go to phase0/captures/ for the OCR check. Delete that folder when
Phase 0 is finished.
"""
import argparse
import ctypes
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import mss
import mss.tools
from pywinauto import Desktop
from pywinauto.keyboard import send_keys

from kizuki_input import InputWatcher

HERE = Path(__file__).parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
user32 = ctypes.WinDLL("user32")
SW_RESTORE, SW_MINIMIZE = 9, 6


class Aborted(Exception):
    pass


def find_teams():
    pattern = re.compile(CFG["teams_title_regex"])
    for w in Desktop(backend="uia").windows():
        try:
            if pattern.match(w.window_text()):
                return w
        except Exception:
            continue
    return None


def grab(win, name, folder):
    r = win.rectangle()
    box = {"left": r.left, "top": r.top, "width": r.width(), "height": r.height()}
    with mss.mss() as sct:
        img = sct.grab(box)
        path = folder / f"{name}.png"
        mss.tools.to_png(img.rgb, img.size, output=str(path))
    blank = max(img.rgb) < 16  # almost all black = locked screen or protected
    return str(path), blank


def guard(watcher, start_real):
    if watcher.real_count != start_real:
        raise Aborted("You used the keyboard or mouse, so the scan stopped.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--focus-only", action="store_true")
    args = ap.parse_args()

    teams = find_teams()
    if not teams:
        print("FAIL: Teams window not found. Is the new Teams app open and signed in?")
        sys.exit(1)

    folder = HERE / "captures" / datetime.now().strftime("%Y%m%d_%H%M%S")
    folder.mkdir(parents=True, exist_ok=True)
    watcher = InputWatcher().start()
    print(f"Waiting for {CFG['idle_required_s']} s with no keyboard or mouse input...")
    if not watcher.wait_for_idle(CFG["idle_required_s"], timeout=60):
        print("Stopped: no idle period within 60 s.")
        return

    prev = user32.GetForegroundWindow()
    hwnd = teams.handle
    was_min = bool(user32.IsIconic(hwnd))
    start_real = watcher.real_count
    shots, pause = [], CFG["pause_after_key_s"]
    t0 = time.monotonic()
    status = "done"
    try:
        if was_min:
            user32.ShowWindow(hwnd, SW_RESTORE)
        teams.set_focus()
        if not args.focus_only:
            send_keys(CFG["shortcuts"]["activity"])  # Activity first: no chat on screen
        time.sleep(pause)
        guard(watcher, start_real)
        shots.append(grab(teams, "1_activity", folder))
        if not args.focus_only:
            send_keys(CFG["shortcuts"]["chat"]); time.sleep(pause)
            send_keys(CFG["shortcuts"]["unread_filter"]); time.sleep(pause)
            guard(watcher, start_real)
            shots.append(grab(teams, "2_chat_unread", folder))
            send_keys(CFG["shortcuts"]["teams_and_channels"]); time.sleep(pause)
            guard(watcher, start_real)
            shots.append(grab(teams, "3_channels", folder))
            send_keys(CFG["shortcuts"]["activity"]); time.sleep(0.5)  # leave Teams on Activity
    except Aborted as e:
        status = f"aborted: {e}"
    finally:
        front_s = round(time.monotonic() - t0, 1)
        if was_min:
            user32.ShowWindow(hwnd, SW_MINIMIZE)
        if prev:
            user32.SetForegroundWindow(prev)
        watcher.stop()

    result = {
        "check": "1_capture" + ("_focus_only" if args.focus_only else ""),
        "status": status,
        "teams_in_front_s": front_s,
        "teams_was_minimised": was_min,
        "screenshots": [p for p, _ in shots],
        "blank_captures": [p for p, b in shots if b],
        "injected_keys_ignored": watcher.injected_count,
        "verdict": "MANUAL: compare unread counts before/after (see README)",
    }
    (folder / "result.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
