"""People & channels (approved screen 5): who messages you, and testing rules on recent items."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .frequency import FrequencyStats
from .prefs import get_list
from .rules import RuleConfig, rank


@dataclass
class PersonRow:
    name: str
    week: int
    today: int
    status: str          # "vip", "ignored" or ""


@dataclass
class RuleTest:
    total: int
    counts: dict = field(default_factory=dict)
    moved: int = 0       # items whose priority would change from what they were given


def who_messages_you(store, now: datetime, kind: str = "people", limit: int = 30) -> list[PersonRow]:
    freq = FrequencyStats(store.observations(7, now), now)
    vips, ignore = set(get_list(store, "vips")), set(get_list(store, "ignore"))
    counts = freq.sender_7d if kind == "people" else freq.chat_7d
    today = freq.sender_today if kind == "people" else {}
    rows = []
    for name, week in counts.most_common():
        if not name or name == "You":
            continue
        status = "ignored" if name in ignore else "vip" if name in vips else ""
        rows.append(PersonRow(name, week, today.get(name, 0), status))
    return rows[:limit]


def test_rules(store, cfg: RuleConfig, n: int = 50) -> RuleTest:
    """Re-rank the last n items with cfg. Nothing is saved."""
    items = store.recent_items(n)
    res = RuleTest(total=len(items), counts={"now": 0, "today": 0, "fyi": 0})
    for it, was in items:
        p = rank(it, cfg).priority
        res.counts[p] += 1
        res.moved += p != was
    return res


test_rules.__test__ = False   # not a pytest test
