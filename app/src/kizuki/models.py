"""Data shapes shared by every Kizuki module."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

SOURCES = ("activity", "chat", "channel")
PRIORITIES = ("now", "today", "fyi")


@dataclass
class Item:
    """One thing Kizuki read from Teams without opening it."""

    source: str                      # activity / chat / channel
    sender: str
    chat: str                        # chat or channel name ("" for unknown)
    preview: str
    raw_time_text: str = ""          # exactly what Teams showed, e.g. 昨日, 14:05
    unread_count: int = 0
    is_direct: bool = False
    is_muted: bool = False
    activity_type: Optional[str] = None   # mention / reply / reaction / other (Activity only)
    ocr_confidence: Optional[float] = None
    from_me: bool = False            # the latest message is yours: nothing new for you
    raw_text: str = ""                # the chat-list text exactly as read (kept in memory, not stored)
    # Filled in by the parser:
    posted_at_estimate: Optional[datetime] = None
    is_new: bool = False
    unread_increase: int = 0
    unseen_count: int = 0            # "+N unread not seen"
    id: Optional[int] = None
    handled_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.source not in SOURCES:
            raise ValueError(f"unknown source: {self.source}")
        if self.unread_count < 0:
            raise ValueError("unread_count cannot be negative")


@dataclass
class Ranking:
    priority: str
    score: int
    reasons: list[str] = field(default_factory=list)
    parts: list[tuple[str, int]] = field(default_factory=list)   # (reason, points), for "Why Now"


@dataclass
class Summary:
    chat: str
    text: str
    model: str
