"""Put ranked items and summaries together into the briefing the user reads."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .ai import ChatInput
from .models import Item, Ranking

ORDER = ("now", "today", "fyi")
LABEL = {"now": "Needs you now", "today": "Today", "fyi": "FYI"}


@dataclass
class BriefingEntry:
    item: Item
    ranking: Ranking
    summary: str = ""          # empty = show the raw preview


@dataclass
class Briefing:
    scanned_at: datetime
    groups: dict = field(default_factory=lambda: {p: [] for p in ORDER})
    ai_error: str = ""
    freq: object = None        # FrequencyStats behind this briefing, for Item detail

    @property
    def counts(self) -> dict:
        return {p: len(v) for p, v in self.groups.items()}

    def to_text(self) -> str:
        lines = [f"Kizuki briefing {self.scanned_at:%Y-%m-%d %H:%M}"]
        if self.ai_error:
            lines.append(f"({self.ai_error}: showing raw previews)")
        for p in ORDER:
            entries = self.groups[p]
            if not entries:
                continue
            lines.append(f"\n{LABEL[p]} ({len(entries)})")
            for e in entries:
                where = e.item.chat or e.item.source
                extra = f" +{e.item.unseen_count} unread not seen" if e.item.unseen_count else ""
                lines.append(f"- {e.item.sender} ({where}): {e.summary or e.item.preview}{extra}")
        if not any(self.groups.values()):
            lines.append("Nothing new.")
        return "\n".join(lines)


def chats_to_summarise(pairs: list[tuple[Item, Ranking]]) -> list[ChatInput]:
    """Now and Today items only, grouped by chat (Plan v3, change #23)."""
    by_chat: dict[str, ChatInput] = {}
    for it, r in pairs:
        if r.priority == "fyi":
            continue
        key = it.chat or it.sender
        if key not in by_chat:
            by_chat[key] = ChatInput(chat=key, sender=it.sender, previews=[])
        by_chat[key].previews.append(it.preview)
    return list(by_chat.values())


def build_briefing(pairs: list[tuple[Item, Ranking]], summaries: dict[str, str],
                   scanned_at: datetime, ai_error: str = "") -> Briefing:
    b = Briefing(scanned_at=scanned_at, ai_error=ai_error or "")
    for it, r in pairs:
        if not it.is_new or it.handled_at is not None:
            continue
        summary = "" if r.priority == "fyi" else summaries.get(it.chat or it.sender, "")
        b.groups[r.priority].append(BriefingEntry(it, r, summary))
    for p in ORDER:
        b.groups[p].sort(key=lambda e: -e.ranking.score)
    return b
