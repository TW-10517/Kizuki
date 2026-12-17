"""Turn the time text Teams shows (14:05, 昨日, 月曜日, 12/3 ...) into a date and time."""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional

_WEEKDAYS = {
    # Monday = 0
    "mon": 0, "monday": 0, "月": 0, "月曜": 0, "月曜日": 0,
    "tue": 1, "tuesday": 1, "火": 1, "火曜": 1, "火曜日": 1,
    "wed": 2, "wednesday": 2, "水": 2, "水曜": 2, "水曜日": 2,
    "thu": 3, "thursday": 3, "木": 3, "木曜": 3, "木曜日": 3,
    "fri": 4, "friday": 4, "金": 4, "金曜": 4, "金曜日": 4,
    "sat": 5, "saturday": 5, "土": 5, "土曜": 5, "土曜日": 5,
    "sun": 6, "sunday": 6, "日": 6, "日曜": 6, "日曜日": 6,
}
_TIME = re.compile(r"(?<!\d)(\d{1,2})[:：](\d{2})(?!\d)")
_YMD = re.compile(r"(\d{4})[/\-年](\d{1,2})[/\-月](\d{1,2})")
_MD = re.compile(r"(\d{1,2})[/月](\d{1,2})日?")


def _clean(text: str) -> str:
    # OCR often puts spaces between Japanese characters; keep spaces between numbers.
    t = re.sub(r"(?<=[^\x00-\x7f])\s+(?=[^\x00-\x7f])", "", (text or "").strip())
    return t.lower()


def parse_time_text(text: str, now: datetime) -> Optional[datetime]:
    """Best estimate of when a message was posted, or None if the text is unreadable."""
    t = _clean(text)
    if not t:
        return None
    m = _TIME.search(t)
    hh, mm = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    if m and not (0 <= hh <= 23 and 0 <= mm <= 59):
        return None
    rest = re.sub(r"\s+", "", _TIME.sub("", t)).strip(",.")

    if rest in ("", "today", "今日"):
        if not m:
            return None
        guess = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        return guess if guess <= now else guess - timedelta(days=1)
    if rest in ("yesterday", "昨日"):
        d = now - timedelta(days=1)
        return d.replace(hour=hh, minute=mm, second=0, microsecond=0)
    if rest in _WEEKDAYS:
        back = (now.weekday() - _WEEKDAYS[rest]) % 7 or 7
        d = now - timedelta(days=back)
        return d.replace(hour=hh, minute=mm, second=0, microsecond=0)
    y = _YMD.search(rest)
    if y:
        try:
            return datetime(int(y.group(1)), int(y.group(2)), int(y.group(3)), hh, mm)
        except ValueError:
            return None
    md = _MD.search(rest)
    if md:
        try:
            d = datetime(now.year, int(md.group(1)), int(md.group(2)), hh, mm)
        except ValueError:
            return None
        return d if d <= now else d.replace(year=now.year - 1)
    return None
