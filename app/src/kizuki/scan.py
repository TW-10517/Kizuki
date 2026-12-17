"""B1 reader service: one read-only scan of the Teams chat list, with its state and coverage.

`classify` is pure and tested on any OS. `scan` gathers rows from live Teams (Windows only)
through UI Automation property reads: it never focuses, clicks, scrolls or types (D-010, D-015).

States (REQ-011): ok, teams_not_open, signed_out, chat_list_not_showing, previews_off,
layout_changed, blocked. "Nothing new" is decided later and is never claimed when coverage
is partial.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from .models import Item
from .teams_reader import LAST, TYPES, _UNREAD_PREFIX, parse_chat_item, parse_team_badge

STATES = ("ok", "teams_not_open", "signed_out", "chat_list_not_showing", "previews_off",
          "layout_changed", "blocked")

CHATS_HEADERS = ("チャット", "Chats", "Chat")
SIGN_IN = re.compile(r"サインイン|Sign in", re.I)
BLOCKED = re.compile(r"access.?denied|アクセスが拒否|E_ACCESSDENIED|0x80070005", re.I)

MESSAGES = {
    "teams_not_open": ("Teams isn't open", "Kizuki reads the chat list in the Teams window. Start Teams, then try again."),
    "signed_out": ("Teams is signed out", "Sign in to Teams yourself, then try again."),
    "chat_list_not_showing": ("Chat list isn't showing", "Teams is on another view. Click Chat in Teams once, then try again."),
    "previews_off": ("Message previews are off", "Names were found but no message text. Turn on message previews in Teams settings."),
    "layout_changed": ("Teams has changed", "The chat list is there, but Kizuki doesn't understand its layout. No briefing until this is fixed."),
    "blocked": ("Blocked by security software", "Your PC's security software stopped Kizuki from reading Teams. Ask IT before trying again."),
}


@dataclass
class Row:
    """One TreeItem of the chat-list tree, as UI Automation exposes it."""
    name: str
    level: Optional[int] = None        # 1 = section header, 2 = chat
    expanded: Optional[bool] = None    # headers only


@dataclass
class ScanResult:
    state: str
    items: list[Item] = field(default_factory=list)
    rows_read: int = 0
    chats_read: int = 0
    teams: int = 0
    unread: int = 0
    coverage_ok: bool = False
    coverage_note: str = ""
    detail: str = ""


def _looks_like_chat(name: str) -> bool:
    s = _UNREAD_PREFIX.sub("", re.sub(r"\s+", " ", name or "").strip())
    return any(s.startswith(w + " ") for w, _ in TYPES)


def classify(rows: Optional[list[Row]], window_title: str = "", error: str = "") -> ScanResult:
    if error and BLOCKED.search(error):
        return ScanResult("blocked", detail=error)
    if rows is None:
        return ScanResult("teams_not_open", detail=error)
    if not rows:
        state = "signed_out" if SIGN_IN.search(window_title or "") else "chat_list_not_showing"
        return ScanResult(state, detail=error)

    items, chats, teams = [], 0, 0
    with_preview = 0
    for r in rows:
        it = parse_chat_item(r.name)
        if it is not None:
            items.append(it)
            chats += 1
            if any(w in r.name for w in LAST):
                with_preview += 1
            continue
        t = parse_team_badge(r.name)
        if t is not None:
            items.append(t)
            teams += 1

    chat_rows = [r for r in rows if r.level != 1]
    if chats == 0 and chat_rows and not any(_looks_like_chat(r.name) for r in chat_rows):
        return ScanResult("layout_changed", rows_read=len(rows),
                          detail=f"{len(chat_rows)} rows, none in a known shape")
    if chats >= 3 and with_preview == 0:
        return ScanResult("previews_off", rows_read=len(rows), chats_read=chats)

    header = next((r for r in rows if r.level == 1 and r.name.strip() in CHATS_HEADERS), None)
    if header is None:
        ok, note = False, ("Kizuki can't see the top of your chat list. "
                           "Scroll Teams' chat list to the top, then try again.")
    elif header.expanded is False:
        ok, note = False, "The Chats section is collapsed in Teams. Expand it, then try again."
    else:
        ok, note = True, ""
    return ScanResult("ok", items=items, rows_read=len(rows), chats_read=chats, teams=teams,
                      unread=sum(1 for i in items if i.source == "chat" and i.unread_count),
                      coverage_ok=ok, coverage_note=note)


def describe(result: ScanResult, briefing) -> str:
    """Text for the command line and logs. Never a false 'Nothing new' (REQ-011)."""
    if result.state != "ok":
        title, what = MESSAGES[result.state]
        return f"{title}\n{what}"
    plural = "chat" if result.chats_read == 1 else "chats"
    lines = []
    has_any = briefing is not None and any(briefing.groups.values())
    if briefing is not None and has_any:
        lines.append(briefing.to_text())
    elif result.coverage_ok:
        stamp = f" at {briefing.scanned_at:%H:%M}" if briefing is not None else ""
        lines.append(f"Nothing new in the {result.chats_read} {plural} read{stamp}.")
    else:
        lines.append(f"No new messages in the {result.chats_read} {plural} Kizuki could see.")
    if not result.coverage_ok:
        lines.append(f"Only part of the list was read: {result.coverage_note}")
    else:
        lines.append(f"Read {result.chats_read} {plural} and {result.teams} team(s).")
    return "\n".join(lines)


# ---------------------------------------------------------------- Windows only
UIA_LEVEL = 30154            # aria-level
UIA_EXPAND_STATE = 30070     # 0 collapsed, 1 expanded, 3 leaf


def gather_rows(window) -> list[Row]:  # pragma: no cover - needs Teams
    """Rows of the chat-list tree: property reads only. Never focuses, clicks or scrolls."""
    best, best_hits = [], -1
    for t in window.descendants(control_type="Tree"):
        rows = []
        for i in t.descendants(control_type="TreeItem"):
            el = i.element_info.element
            try:
                lvl = int(el.GetCurrentPropertyValue(UIA_LEVEL)) or None
            except Exception:
                lvl = None
            try:
                ec = el.GetCurrentPropertyValue(UIA_EXPAND_STATE)
                exp = {0: False, 1: True}.get(ec)
            except Exception:
                exp = None
            rows.append(Row(name=i.element_info.name or "", level=lvl, expanded=exp))
        hits = sum(1 for r in rows if any(w in r.name for w in LAST))
        if hits > best_hits:
            best, best_hits = rows, hits
    return best


def scan(window=None) -> ScanResult:  # pragma: no cover - needs Teams
    from .teams_reader import find_teams_window
    try:
        window = window or find_teams_window()
    except Exception as e:  # COM errors from security software land here
        return classify(None, error=f"{type(e).__name__}: {e}")
    if window is None:
        return classify(None)
    title = ""
    try:
        title = window.window_text()
        return classify(gather_rows(window), window_title=title)
    except Exception as e:  # Teams is open but its tree couldn't be read
        return classify([], window_title=title, error=f"{type(e).__name__}: {e}")


def teams_language(items) -> str:
    """Which language Teams shows its chat list in, from the row words. "" when unknown."""
    texts = [getattr(i, "raw_text", "") for i in items]
    if any("最後のメッセージ" in t or "バッジ付き" in t for t in texts):
        return "日本語"
    if any("Last message" in t for t in texts):
        return "English"
    return ""


def setup_checks(result) -> list[tuple[str, bool, str]]:
    """First-run checks (approved screen 1) from one read-only scan: (title, passed, detail)."""
    s = result.state
    checks = [
        ("Teams is running", s != "teams_not_open", "" if s != "teams_not_open" else MESSAGES[s][1]),
        ("Signed in", s not in ("teams_not_open", "signed_out"), MESSAGES["signed_out"][1] if s == "signed_out" else ""),
    ]
    readable = s in ("ok", "previews_off")
    if readable:
        detail = f"{result.chats_read} chats found. Teams stayed in the background."
    elif s in MESSAGES:
        detail = MESSAGES[s][1]
    else:
        detail = result.detail
    checks.append(("Chat list readable", readable, detail))
    lang = teams_language(result.items)
    if readable:
        checks.append((f"Teams language: {lang or 'unknown'}", bool(lang),
                       "Kizuki understands Japanese and English Teams." if lang else
                       "Kizuki couldn't tell. It understands Japanese and English Teams."))
    checks.append(("Message previews are on" if s != "previews_off" else "Message previews are off",
                   s != "previews_off" and readable,
                   "" if s != "previews_off" else "Kizuki found names but no message text, so it can't tell "
                   "what needs you. In Teams' settings, turn message previews back on, then choose Check again."))
    return checks
