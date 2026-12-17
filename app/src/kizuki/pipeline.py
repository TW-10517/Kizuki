"""Steps 7-10 of a Brief me scan: new detection, rules, batched summary, save, briefing.
Capture and OCR (steps 1-6) feed `items` in; they are built after Phase 0."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from . import ai
from .briefing import Briefing, build_briefing, chats_to_summarise
from .frequency import FrequencyStats
from .models import Item
from .parser import detect_new
from .rules import RuleConfig, rank
from .store import Store


def process_scan(items: list[Item], store: Store, cfg: RuleConfig, now: datetime,
                 engine: Optional[ai.Engine] = None, retention_days: int = 30) -> Briefing:
    scan_id = store.start_scan(now)
    try:
        items = detect_new(items, store.last_states(), now, store.seen_activity(retention_days, now))
        freq = FrequencyStats(store.observations(7, now), now)
        pairs = [(it, rank(it, cfg, freq)) for it in items]
        new_pairs = [(it, r) for it, r in pairs if it.is_new]
        # D-012: v1 is rules-only (engine=None): no AI call and no "AI off" warning.
        summaries, err = ({}, None) if engine is None else ai.summarise(chats_to_summarise(new_pairs), engine)[:2]
        for it, r in pairs:
            store.add_item(scan_id, it, r, now)
        model = getattr(engine, "model", "") if engine else ""
        for chat, text in summaries.items():
            store.add_summary(scan_id, chat, text, model)
        briefing = build_briefing(pairs, summaries, now, ai_error=err or "")
        store.finish_scan(scan_id, now, "done", len(items),
                          len(new_pairs), model or "rules-only")
        store.purge_older_than(retention_days, now)
        return briefing
    except Exception:
        store.finish_scan(scan_id, now, "failed", 0, 0)
        raise
