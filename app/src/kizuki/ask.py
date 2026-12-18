"""B3 "Ask and point" question matcher (REQ-012, D-016). Rules only, no AI (D-012).

Understands: names ("田中さんから", "from Watanabe"), keywords ("見積 について", "about 見積"),
and four intents: needs me, urgent, unread, today. Anything else is a keyword search.
Answers come only from items already read from the chat list and their rule rankings,
so message text cannot change which items are chosen beyond plain keyword matching.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .models import Item, Ranking
from .parser import norm
from .rules import RuleConfig, _has_any

ORDER = {"now": 0, "today": 1, "fyi": 2}

INTENTS = [  # first match wins
    ("urgent", re.compile(r"至急|急ぎ|緊急|urgent|asap", re.I)),
    ("needs_me", re.compile(r"needs?\s+me|what\s+needs|やること|要対応|対応(が)?必要|返事(が)?必要", re.I)),
    ("unread", re.compile(r"未読|unread", re.I)),
    ("today", re.compile(r"今日|today", re.I)),
]
WHO = [
    re.compile(r"^(?:.*?\s)?(?P<who>[^\s、,]+?)(?:さん|様|さま|くん|ちゃん)?から"),
    re.compile(r"\bfrom\s+(?P<who>[^\s?？!！,、]+)", re.I),
]
ABOUT = [
    re.compile(r"(?P<about>[^\s、,]+)\s*(?:について|の件)"),
    re.compile(r"\babout\s+(?P<about>[^?？!！,、]+)", re.I),
]
PUNCT = re.compile(r"[?？!！。、,.\s]+$")
FILLER = re.compile(r"^(?:anything|any|is there|are there|何か|なにか)\s+", re.I)


@dataclass
class Query:
    intent: Optional[str] = None
    who: Optional[str] = None
    about: Optional[str] = None
    words: str = ""


@dataclass
class Match:
    item: Item
    ranking: Ranking


@dataclass
class Answer:
    text: str
    matches: list[Match] = field(default_factory=list)
    query: Query = field(default_factory=Query)


def parse_question(q: str) -> Query:
    s = (q or "").strip()
    out = Query(words=PUNCT.sub("", s))
    for name, rx in INTENTS:
        if rx.search(s):
            out.intent = name
            break
    for rx in WHO:
        m = rx.search(s)
        if m:
            out.who = PUNCT.sub("", m.group("who")).strip() or None
            break
    for rx in ABOUT:
        m = rx.search(s)
        if m:
            out.about = PUNCT.sub("", m.group("about")).strip() or None
            break
    return out


def _contains(term: str, *texts: str) -> bool:
    if re.fullmatch(r"[A-Za-z0-9_.-]+", term):  # ASCII word: match whole words only
        rx = re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])", re.I)
        return any(rx.search(t or "") for t in texts)
    n = norm(term)
    return any(n in norm(t) for t in texts)


def _keep(it: Item, r: Ranking, q: Query, now: datetime, cfg: RuleConfig) -> bool:
    # Your own latest message: nothing waits for you there (same rule as the briefing).
    if it.from_me and (q.intent or q.who):
        return False
    if q.intent == "needs_me" and r.priority not in ("now", "today"):
        return False
    if q.intent == "urgent" and not _has_any(it.preview, cfg.urgent_keywords):
        return False
    if q.intent == "unread" and it.unread_count <= 0:
        return False
    if q.intent == "today" and (it.posted_at_estimate is None or it.posted_at_estimate.date() != now.date()):
        return False
    if q.who and not _contains(q.who, it.sender, it.chat):
        return False
    if q.about and not _contains(q.about, it.preview, it.chat):
        return False
    return True


def _what(q: Query) -> str:
    parts = []
    if q.intent:
        parts.append({"needs_me": "needing you", "urgent": "urgent", "unread": "unread", "today": "from today"}[q.intent])
    if q.who:
        parts.append(f"from {q.who}")
    if q.about:
        parts.append(f"about {q.about}")
    return " ".join(parts) or f"matching “{q.words}”"


def _line(m: Match) -> str:
    it = m.item
    when = f", {it.raw_time_text}" if it.raw_time_text else ""
    unread = ", not read yet" if it.unread_count else ""
    where = "" if it.chat in ("", it.sender) else f" in {it.chat}"
    return f"{it.sender}{where}{when}{unread}"


def answer(question: str, pairs: list[tuple[Item, Ranking]], now: datetime,
           chats_read: Optional[int] = None, coverage_ok: bool = True,
           cfg: Optional[RuleConfig] = None) -> Answer:
    cfg = cfg or RuleConfig()
    q = parse_question(question)
    if not q.words:
        return Answer("Type a question, for example “What needs me?” or “田中さんから何か来てる？”", query=q)
    if not (q.intent or q.who or q.about):
        q.about = FILLER.sub("", q.words) or q.words
    found = [Match(i, r) for i, r in pairs if _keep(i, r, q, now, cfg)]
    found.sort(key=lambda m: (ORDER.get(m.ranking.priority, 3), -m.ranking.score))

    n = chats_read if chats_read is not None else sum(1 for i, _ in pairs if i.source == "chat")
    scope = f"the {n} chat{'s' if n != 1 else ''} read" if coverage_ok else \
        f"the {n} chat{'s' if n != 1 else ''} Kizuki could see"
    if not found:
        text = (f"No: nothing {_what(q)} in {scope}." if coverage_ok else
                f"Nothing {_what(q)} in {scope}. Scroll Teams' chat list to the top to check the rest.")
        return Answer(text, [], q)
    if len(found) == 1:
        text = f"Yes: 1 chat, {_line(found[0])}."
    else:
        unread = sum(1 for m in found if m.item.unread_count)
        verb = {"needs_me": "need you", "urgent": "look urgent", "unread": "are unread",
                "today": "are from today"}.get(q.intent, "")
        rest = " ".join(x for x in (verb, f"from {q.who}" if q.who else "", f"about {q.about}" if q.about else "") if x)
        text = f"{len(found)} chats {rest or 'match'}, most important first" + \
            (f". {unread} not read yet." if unread and q.intent != "unread" else ".")
    return Answer(text, found, q)
