"""User lists kept in the store's settings: VIPs, ignore list, your names for @mentions.
They hold names, so they are encrypted like every other name field."""
from __future__ import annotations

import json

from .rules import RuleConfig

LISTS = ("vips", "ignore", "display_names")


def get_list(store, key: str) -> list[str]:
    assert key in LISTS
    raw = store._dec(store.get_setting(key))
    try:
        return [str(x) for x in json.loads(raw)] if raw else []
    except ValueError:
        return []


def _save(store, key: str, values: list[str]) -> None:
    store.set_setting(key, store._enc(json.dumps(values, ensure_ascii=False)))


def add_to_list(store, key: str, value: str) -> None:
    value = (value or "").strip()
    vals = get_list(store, key)
    if value and value not in vals:
        _save(store, key, vals + [value])


def remove_from_list(store, key: str, value: str) -> None:
    _save(store, key, [v for v in get_list(store, key) if v != value])


def load_rule_config(store, base: RuleConfig | None = None) -> RuleConfig:
    cfg = base or RuleConfig()
    cfg.vips = set(get_list(store, "vips"))
    cfg.ignore = set(get_list(store, "ignore"))
    cfg.display_names = get_list(store, "display_names") or cfg.display_names
    return cfg
