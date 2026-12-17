"""Phase 0 check 2 (stop/go): idle detection ignores Kizuki's own keys.

Run it, then DON'T touch the keyboard or mouse until it asks you to.
It injects harmless Shift presses and zero-distance mouse moves,
exactly like Kizuki's navigation would, and checks they are ignored.
"""
import ctypes
import json
import time
from pathlib import Path

from kizuki_input import InputWatcher

user32 = ctypes.WinDLL("user32")
VK_SHIFT = 0x10
KEYEVENTF_KEYUP = 0x0002
MOUSEEVENTF_MOVE = 0x0001


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def last_input_tick():
    info = LASTINPUTINFO(ctypes.sizeof(LASTINPUTINFO), 0)
    user32.GetLastInputInfo(ctypes.byref(info))
    return info.dwTime


def main():
    w = InputWatcher().start()
    if not getattr(w, "hooks_ok", False):
        print("FAIL: could not install input hooks (security software may block them).")
        return
    print("Part A: do NOT touch the keyboard or mouse for 10 seconds...")
    time.sleep(3)
    real_before, inj_before = w.real_count, w.injected_count
    tick_before = last_input_tick()
    for _ in range(20):
        user32.keybd_event(VK_SHIFT, 0, 0, 0)
        user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
        user32.mouse_event(MOUSEEVENTF_MOVE, 0, 0, 0, 0)
        time.sleep(0.2)
    time.sleep(1)
    injected_seen = w.injected_count - inj_before
    real_seen = w.real_count - real_before
    getlastinput_changed = last_input_tick() != tick_before
    part_a = injected_seen >= 40 and real_seen == 0

    print("Part B: now move the mouse or press a key within 5 seconds...")
    real_b = w.real_count
    end = time.monotonic() + 5
    while time.monotonic() < end and w.real_count == real_b:
        time.sleep(0.1)
    part_b = w.real_count > real_b
    w.stop()

    result = {
        "check": "2_idle_hook",
        "injected_events_seen": injected_seen,
        "real_events_during_part_a": real_seen,
        "GetLastInputInfo_fooled_by_injection": getlastinput_changed,
        "part_a_ignores_injected": part_a,
        "part_b_detects_real_input": part_b,
        "verdict": "PASS" if (part_a and part_b) else "FAIL",
    }
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    (out / "check_2_idle_hook.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))
    if real_seen:
        print("Note: real input happened during Part A. If you touched nothing, rerun.")


if __name__ == "__main__":
    main()
