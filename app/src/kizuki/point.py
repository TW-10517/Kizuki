"""Point at a chat in Teams (B3, D-016): find its chat-list row and say where it is.

Read-only: row names and BoundingRectangle are UI Automation property reads; whether Teams is
minimised or covered is asked of Windows. Kizuki never clicks, focuses, scrolls or raises Teams.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .models import Item
from .teams_reader import LAST, parse_chat_item, parse_team_badge

Rect = tuple[int, int, int, int]   # left, top, right, bottom, physical screen pixels


@dataclass
class Located:
    state: str                     # visible, above, below, not_found, minimised, covered, teams_not_open
    rect: Optional[Rect] = None
    rows_away: int = 0
    name: str = ""
    kizuki_on_top: bool = False    # only Kizuki's own window covers the row: Kizuki gets out of the way

    @property
    def message(self) -> str:
        n = self.name or "This chat"
        rows = f"about {self.rows_away} row{'s' if self.rows_away != 1 else ''}"
        return {
            "visible": "Click it in Teams when you're ready.",
            "below": f"{n} is lower in Teams' chat list, {rows} below what's shown. Scroll down in Teams to see it.",
            "above": f"{n} is higher in Teams' chat list, {rows} above what's shown. Scroll up in Teams to see it.",
            "not_found": f"{n} isn't in the part of Teams' chat list Kizuki can read now. Brief me again, "
                         "or find it in Teams yourself.",
            "minimised": "Teams is minimised. Open it, then choose Show in Teams again.",
            "covered": "Teams is behind other windows. Bring it forward, then choose Show in Teams again.",
            "teams_not_open": "Teams isn't open, so there's nothing to point at.",
        }[self.state]


def same_chat(name: str, item: Item) -> bool:
    """Does chat-list row text `name` belong to the chat of `item`? Exact text first, then chat name."""
    if item.raw_text and name == item.raw_text:
        return True
    it = parse_chat_item(name) if item.source == "chat" else parse_team_badge(name)
    return bool(it and it.source == item.source and it.chat == item.chat)


def locate(item: Item, rows: list[tuple[str, Rect]], view: Rect) -> Located:
    """rows: (row text, rect) in list order; view: the chat-list tree's on-screen rectangle."""
    label = item.sender or item.chat
    idx = next((k for k, (n, _) in enumerate(rows) if n == item.raw_text and item.raw_text), None)
    if idx is None:
        idx = next((k for k, (n, _) in enumerate(rows) if same_chat(n, item)), None)
    if idx is None:
        return Located("not_found", name=label)
    l, t, r, b = rows[idx][1]
    h = max(b - t, 1)
    if b - t <= 0 or r - l <= 0:              # virtualised row with no rectangle
        return Located("not_found", name=label)
    if t >= view[1] and b <= view[3]:
        return Located("visible", rect=(l, t, r, b), name=label)
    if t < view[1]:
        return Located("above", rows_away=max(1, round((view[1] - t) / h)), name=label)
    return Located("below", rows_away=max(1, round((b - view[3]) / h)), name=label)


def is_own_window(hwnd) -> bool:  # pragma: no cover - Windows only
    """Is hwnd one of Kizuki's own windows (same process)?"""
    import ctypes
    import ctypes.wintypes
    import os
    pid = ctypes.wintypes.DWORD()
    ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value == os.getpid()


def find_in_teams(item: Item, window=None) -> Located:  # pragma: no cover - needs Teams
    import ctypes
    import ctypes.wintypes
    from .teams_reader import find_teams_window
    window = window or find_teams_window()
    if window is None:
        return Located("teams_not_open")
    hwnd = window.element_info.handle
    u = ctypes.windll.user32
    if hwnd and u.IsIconic(hwnd):
        return Located("minimised", name=item.sender or item.chat)
    best, best_hits, view = [], -1, (0, 0, 0, 0)
    for t in window.descendants(control_type="Tree"):
        rows = []
        for i in t.descendants(control_type="TreeItem"):
            rc = i.rectangle()
            rows.append((i.element_info.name or "", (rc.left, rc.top, rc.right, rc.bottom)))
        hits = sum(1 for n, _ in rows if any(w in n for w in LAST))
        if hits > best_hits:
            tr = t.rectangle()
            best, best_hits, view = rows, hits, (tr.left, tr.top, tr.right, tr.bottom)
    found = locate(item, best, view)
    if found.state == "visible" and hwnd:
        l, t, r, b = found.rect
        pt = ctypes.wintypes.POINT((l + r) // 2, (t + b) // 2)
        under = u.GetAncestor(u.WindowFromPoint(pt), 2)   # GA_ROOT
        if under != hwnd:
            if is_own_window(under):
                found.kizuki_on_top = True
            else:
                return Located("covered", name=found.name)
    return found
