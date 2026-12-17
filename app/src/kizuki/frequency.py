"""Approximate message frequency, counted from unread-count increases (Plan v3, change #24)."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable


@dataclass
class Observation:
    seen_at: datetime
    source: str
    sender: str
    chat: str
    is_direct: bool
    unread_increase: int


class FrequencyStats:
    def __init__(self, history: Iterable[Observation], now: datetime, days: int = 7):
        since = now - timedelta(days=days)
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        self.direct_7d: Counter = Counter()
        self.channel_7d: Counter = Counter()
        self.sender_7d: Counter = Counter()
        self.sender_today: Counter = Counter()
        self.chat_7d: Counter = Counter()
        for o in history:
            if o.seen_at < since or o.unread_increase <= 0:
                continue
            n = o.unread_increase
            self.sender_7d[o.sender] += n
            self.chat_7d[o.chat] += n
            if o.seen_at >= today:
                self.sender_today[o.sender] += n
            if o.is_direct:
                self.direct_7d[o.sender] += n
            if o.source == "channel":
                self.channel_7d[o.chat] += n

    def top_direct_senders(self, n: int = 10) -> set[str]:
        return {s for s, _ in self.direct_7d.most_common(n)}

    def busiest_channels(self, share: float = 0.25) -> set[str]:
        if not self.channel_7d:
            return set()
        k = max(1, math.ceil(len(self.channel_7d) * share))
        return {c for c, _ in self.channel_7d.most_common(k)}
