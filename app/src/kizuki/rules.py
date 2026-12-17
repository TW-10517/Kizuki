"""Priority rules (Plan v3). Rules alone decide priority; message text cannot change them
except through the listed keywords."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from .frequency import FrequencyStats
from .models import Item, Ranking
from .parser import norm

DEFAULT_POINTS = {
    "mention": 60,
    "direct": 30,
    "vip": 30,
    "urgent": 25,
    "request": 15,
    "frequent_direct": 10,
    "question_direct": 5,
    "busy_channel": -15,
    "reaction": -40,
    "ignore": -100,
}
NOW_AT = 60
TODAY_AT = 20


@dataclass
class RuleConfig:
    display_names: list[str] = field(default_factory=list)   # your name(s) for @mention matching
    vips: set[str] = field(default_factory=set)
    ignore: set[str] = field(default_factory=set)            # senders or chats
    urgent_keywords: list[str] = field(default_factory=lambda: ["至急", "急ぎ", "今すぐ", "urgent", "asap"])
    request_keywords: list[str] = field(default_factory=lambda: ["確認", "お願い", "期限", "今日中", "deadline"])
    points: dict = field(default_factory=lambda: dict(DEFAULT_POINTS))


def _has_any(text: str, words: list[str]) -> Optional[str]:
    t = norm(text)
    for w in words:
        if norm(w) and norm(w) in t:
            return w
    return None


def _mentions_me(item: Item, cfg: RuleConfig) -> Optional[str]:
    if item.activity_type == "mention":
        return "Activity: mentioned you"
    t = norm(item.preview)
    for name in cfg.display_names:
        n = norm(name)
        if n and re.search(r"[@＠]" + re.escape(n), t):
            return "@mention (name match)"
    return None


def rank(item: Item, cfg: RuleConfig, freq: Optional[FrequencyStats] = None) -> Ranking:
    p = cfg.points
    score, reasons, parts = 0, [], []

    def add(key: str, reason: str) -> None:
        nonlocal score
        score += p[key]
        reasons.append(reason)
        parts.append((reason, p[key]))

    mention = _mentions_me(item, cfg)
    if mention:
        add("mention", mention)
    if item.is_direct:
        add("direct", "1:1 chat")
    if norm(item.sender) in {norm(v) for v in cfg.vips}:
        add("vip", "VIP")
    kw = _has_any(item.preview, cfg.urgent_keywords)
    if kw:
        add("urgent", f"keyword {kw}")
    kw = _has_any(item.preview, cfg.request_keywords)
    if kw:
        add("request", f"keyword {kw}")
    if freq and item.is_direct and item.sender in freq.top_direct_senders():
        add("frequent_direct", "frequent sender (approx.)")
    if item.is_direct and ("?" in item.preview or "？" in item.preview):
        add("question_direct", "question")
    if freq and item.source == "channel" and not mention and item.chat in freq.busiest_channels():
        add("busy_channel", "busy channel (approx.)")
    if item.activity_type == "reaction":
        add("reaction", "reaction only")
    ignored = {norm(x) for x in cfg.ignore}
    if norm(item.sender) in ignored or (item.chat and norm(item.chat) in ignored):
        add("ignore", "ignore list")

    priority = "now" if score >= NOW_AT else "today" if score >= TODAY_AT else "fyi"
    return Ranking(priority=priority, score=score, reasons=reasons, parts=parts)
