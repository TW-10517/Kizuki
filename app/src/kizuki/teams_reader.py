"""Read the Teams chat list directly through Windows UI Automation (decision D-010).

Hard rules enforced here:
- Reads ONLY TreeItem names inside the chat-list tree. Never reads the message pane,
  never reads Text/Group elements elsewhere in the window.
- Never focuses, clicks or types: Teams can stay in the background.

The parsing functions are pure and tested on any OS. `read_chat_list_names` needs
Windows + pywinauto.
"""
from __future__ import annotations

import re
from typing import Optional

from .models import Item

TYPES = [  # longest first
    ("グループ チャット", "group"), ("会議チャット", "meeting"), ("チャット", "direct"),
    ("Group chat", "group"), ("Meeting chat", "meeting"), ("Chat", "direct"),
]
LAST = ("最後のメッセージ", "Last message")
YOU = ("あなた", "You")
MUTED = ("ミュート", "Muted")
PRESENCE = (
    "一時退席中", "連絡可能", "取り込み中", "応答不可", "退席中", "オフライン", "不在", "通話中",
    "会議中", "発表中", "Do not disturb", "Be right back", "Out of office", "In a meeting",
    "In a call", "Available", "Presenting", "Offline", "Busy", "Away",
)
_TIME = re.compile(
    r"\s(\d{1,2}:\d{2}|\d{1,2}/\d{1,2}(?:/\d{2,4})?|\d{4}/\d{1,2}/\d{1,2}|昨日|Yesterday|"
    r"[月火水木金土日]曜日|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s*$"
)
_UNREAD = [
    re.compile(r"(\d+)\s*件の未読"),
    re.compile(r"未読(?:メッセージ)?\s*(\d+)"),
    re.compile(r"(\d+)\s*unread", re.I),
]
_UNREAD_PREFIX = re.compile(r"^(?:未読メッセージ|未読|Unread messages?|Unread)\s+", re.I)
_UNREAD_FLAG = re.compile(r"(?:^|\s)(未読|Unread|新着)(?:\s|$)")
_BADGE = [  # Teams writes "<team> N バッジ付きチャット数"; accept the reverse order too
    re.compile(r"^(?P<team>.+?)\s+(?P<n>\d+)\s+(?:バッジ付きチャット数|badged chats?)", re.I),
    re.compile(r"^(?P<team>.+?)\s+(?:バッジ付きチャット数|badged chats?)\s*(?P<n>\d+)", re.I),
]


def _strip_words(text: str, words) -> tuple[str, bool]:
    found = False
    for w in words:
        pattern = r"(?:^|\s)" + re.escape(w) + r"(?=\s|$)"
        if re.search(pattern, text):
            found = True
            text = re.sub(pattern, " ", text)
    return re.sub(r"\s+", " ", text).strip(), found


def _unread(text: str) -> tuple[str, int]:
    for rx in _UNREAD:
        m = rx.search(text)
        if m:
            return (text[:m.start()] + " " + text[m.end():]).strip(), int(m.group(1))
    m = _UNREAD_FLAG.search(text)
    if m:
        return (text[:m.start()] + " " + text[m.end():]).strip(), 1
    return text, 0


def parse_chat_item(name: str) -> Optional[Item]:
    """Turn one chat-list TreeItem name into an Item, or None if it isn't a chat."""
    s = re.sub(r"\s+", " ", (name or "")).strip()
    # Teams puts the unread label before the chat type: "未読メッセージ 会議チャット ..." (check 6f).
    m = _UNREAD_PREFIX.match(s)
    lead_unread = bool(m)
    if m:
        s = s[m.end():]
    kind = None
    for word, k in TYPES:
        if s.startswith(word + " "):
            kind, s = k, s[len(word):].strip()
            break
    if kind is None:
        return None

    head, tail = s, ""
    for w in LAST:
        idx = s.find(w)
        if idx >= 0:
            head, tail = s[:idx], s[idx + len(w):]
            break

    head, unread = _unread(head)
    if lead_unread:
        unread = max(unread, 1)
    head, muted = _strip_words(head, MUTED)
    head, _ = _strip_words(head, PRESENCE)
    chat_name = head.strip(" 、,")

    tail = tail.strip()
    time_text = ""
    m = _TIME.search(" " + tail)
    if m:
        time_text = m.group(1)
        tail = (" " + tail)[:m.start()].strip()
    # Teams puts the muted label after the preview, just before the time.
    for w in MUTED:
        if tail == w or tail.endswith(" " + w):
            muted, tail = True, tail[: -len(w)].strip()
            break

    sender, preview, from_me = chat_name, tail, False
    you = re.match(r"^(?:%s)\s*[:：]\s*(.*)$" % "|".join(map(re.escape, YOU)), tail, re.S)
    if you:
        sender, preview, from_me = "You", you.group(1), True
    elif kind != "direct":
        g = re.match(r"^([^:：]{1,40}?)\s*[:：]\s(.*)$", tail, re.S)
        if g:
            sender, preview = g.group(1).strip(), g.group(2)

    return Item(source="chat", sender=sender, chat=chat_name, preview=preview.strip(),
                raw_time_text=time_text, unread_count=unread, is_direct=(kind == "direct"),
                is_muted=muted, from_me=from_me, raw_text=name or "")


def parse_team_badge(name: str) -> Optional[Item]:
    """Team rows in the combined Chat view: '<team> バッジ付きチャット数 N ...'."""
    s = re.sub(r"\s+", " ", name or "").strip()
    m = next((rx.match(s) for rx in _BADGE if rx.match(s)), None)
    if not m:
        return None
    team = m.group("team").strip()
    n = int(m.group("n"))
    return Item(source="channel", sender="", chat=team, preview=f"{n} channel(s) with new activity",
                unread_count=n, raw_text=name or "")


def parse_names(names: list[str]) -> list[Item]:
    items = []
    for n in names:
        it = parse_chat_item(n) or parse_team_badge(n)
        if it:
            items.append(it)
    return items


# ---------------------------------------------------------------- Windows only
def teams_window_handles(title_regex: str = r".*Microsoft Teams.*") -> list[int]:  # pragma: no cover
    """Top-level windows that look like the Teams main window, found with plain Win32 calls.

    Doesn't enumerate through UI Automation, so it never calls into other apps' (or Kizuki's
    own) UI threads. Visible windows come first.
    """
    import ctypes
    import ctypes.wintypes as wt
    u = ctypes.windll.user32
    rx = re.compile(title_regex)
    found = []

    def cb(h, _):
        n = u.GetWindowTextLengthW(h)
        if n:
            b = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, b, n + 1)
            if rx.match(b.value):
                found.append((0 if u.IsWindowVisible(h) else 1, h))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)(cb), 0)
    return [h for _, h in sorted(found)]


def find_teams_window(title_regex: str = r".*Microsoft Teams.*"):  # pragma: no cover
    from pywinauto.controls.uiawrapper import UIAWrapper
    from pywinauto.uia_element_info import UIAElementInfo
    for h in teams_window_handles(title_regex):
        try:
            return UIAWrapper(UIAElementInfo(h))
        except Exception:
            continue
    return None


def read_chat_list_names(window=None) -> list[str]:  # pragma: no cover
    """Names of TreeItems in the chat-list tree only. Never focuses or clicks Teams."""
    window = window or find_teams_window()
    if window is None:
        raise RuntimeError("Teams window not found")
    trees = window.descendants(control_type="Tree")
    best, best_hits = None, -1
    for t in trees:
        names = [i.element_info.name or "" for i in t.descendants(control_type="TreeItem")]
        hits = sum(1 for n in names if any(w in n for w in LAST))
        if hits > best_hits:
            best, best_hits = names, hits
    if best is None or best_hits <= 0:
        raise RuntimeError("Chat list not found: open the Chat view in Teams")
    return best
