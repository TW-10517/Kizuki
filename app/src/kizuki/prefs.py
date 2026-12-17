"""User lists kept in the store's settings: VIPs, ignore list, your names for @mentions.
They hold names, so they are encrypted like every other name field."""
from __future__ import annotations

import json

from .rules import DEFAULT_POINTS, RuleConfig

LISTS = ("vips", "ignore", "display_names", "urgent_keywords", "request_keywords")
DEFAULTS = {"urgent_keywords": RuleConfig().urgent_keywords, "request_keywords": RuleConfig().request_keywords}


def get_list(store, key: str) -> list[str]:
    assert key in LISTS
    raw = store._dec(store.get_setting(key))
    if raw is None:
        return list(DEFAULTS.get(key, []))
    try:
        return [str(x) for x in json.loads(raw)]
    except ValueError:
        return list(DEFAULTS.get(key, []))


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
    cfg.urgent_keywords = get_list(store, "urgent_keywords")
    cfg.request_keywords = get_list(store, "request_keywords")
    cfg.points = get_points(store)
    return cfg


def get_points(store) -> dict:
    """Rule points: the defaults, with any the user changed. Only known rules, whole numbers."""
    pts = dict(DEFAULT_POINTS)
    try:
        saved = json.loads(store.get_setting("points") or "{}")
    except ValueError:
        saved = {}
    for k, v in saved.items():
        if k in pts and isinstance(v, int) and not isinstance(v, bool):
            pts[k] = v
    return pts


def set_points(store, changes: dict) -> None:
    pts = get_points(store)
    for k, v in changes.items():
        if k in pts and isinstance(v, int) and not isinstance(v, bool) and -200 <= v <= 200:
            pts[k] = v
    store.set_setting("points", json.dumps(pts))
