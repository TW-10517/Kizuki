"""Decide what is new since the last scan, and how many messages it represents.

Rule (Plan v3): an item is new when its chat's latest preview changes, or its
unread count goes up. Small OCR differences (similarity >= 90) count as the same text.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Optional

from .models import Item
from .timeparse import parse_time_text

try:
    from rapidfuzz import fuzz as _fuzz

    def similarity(a: str, b: str) -> float:
        return _fuzz.ratio(a, b)
except ImportError:  # pragma: no cover - fallback used only if rapidfuzz is missing
    from difflib import SequenceMatcher

    def similarity(a: str, b: str) -> float:
        return SequenceMatcher(None, a, b).ratio() * 100

SAME_TEXT = 90.0


def norm(text: str) -> str:
    return re.sub(r"\s+", "", text or "").casefold()


def same_text(a: str, b: str) -> bool:
    a, b = norm(a), norm(b)
    if a == b:
        return True
    if not a or not b:
        return False
    return similarity(a, b) >= SAME_TEXT


@dataclass
class ChatState:
    """What Kizuki saw last time for one chat or channel."""

    preview: str
    unread_count: int


def state_key(item: Item) -> tuple:
    if item.source == "activity":
        return ("activity", norm(item.sender), norm(item.chat))
    return (item.source, norm(item.chat or item.sender))


def fingerprint(item: Item, salt: bytes) -> str:
    raw = "\x1f".join([item.source, norm(item.chat), norm(item.sender), norm(item.preview),
                       str(item.unread_count)]).encode("utf-8")
    return hashlib.sha256(salt + raw).hexdigest()


def detect_new(items: Iterable[Item], previous: dict, now: datetime,
               seen_activity: Optional[list[str]] = None) -> list[Item]:
    """Mark each item new or not, and fill unread_increase / unseen_count / time estimate.

    previous: state_key -> ChatState from the last scan (updated in place).
    seen_activity: previews of Activity entries already seen (updated in place).
    """
    seen_activity = seen_activity if seen_activity is not None else []
    out = []
    for it in items:
        it.posted_at_estimate = parse_time_text(it.raw_time_text, now)
        if it.source == "activity":
            it.is_new = not any(same_text(it.preview, s) for s in seen_activity)
            it.unread_increase = 1 if it.is_new else 0
            if it.is_new:
                seen_activity.append(it.preview)
            out.append(it)
            continue

        key = state_key(it)
        last = previous.get(key)
        if last is None:
            it.is_new = True
            it.unread_increase = max(it.unread_count, 1)
        else:
            changed = not same_text(it.preview, last.preview)
            went_up = it.unread_count > last.unread_count
            it.is_new = changed or went_up
            if went_up:
                it.unread_increase = it.unread_count - last.unread_count
            elif changed:
                it.unread_increase = max(it.unread_count, 1)
            else:
                it.unread_increase = 0
        if it.from_me:  # you wrote the latest message: nothing new for you
            it.is_new, it.unread_increase = False, 0
        it.unseen_count = max(0, it.unread_increase - 1) if it.is_new else 0
        previous[key] = ChatState(it.preview, it.unread_count)
        out.append(it)
    return out
