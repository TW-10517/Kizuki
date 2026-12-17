"""Local storage. Plan v3: SQLCipher when it packages; otherwise plain SQLite with
message text encrypted field by field (DPAPI on Windows). Data stays on this PC."""
from __future__ import annotations

import base64
import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Protocol

from .frequency import Observation
from .models import Item, Ranking
from .parser import ChatState, state_key

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
  id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, finished_at TEXT, duration_s REAL,
  item_count INTEGER DEFAULT 0, new_count INTEGER DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'running', engine_used TEXT);
CREATE TABLE IF NOT EXISTS items (
  id INTEGER PRIMARY KEY, scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
  seen_at TEXT NOT NULL, source TEXT NOT NULL, activity_type TEXT,
  sender TEXT NOT NULL, chat TEXT NOT NULL, is_direct INTEGER, is_muted INTEGER,
  raw_time_text TEXT, posted_at_estimate TEXT, preview TEXT NOT NULL,
  unread_count INTEGER, unread_increase INTEGER, unseen_count INTEGER,
  is_new INTEGER, ocr_confidence REAL, handled_at TEXT);
CREATE INDEX IF NOT EXISTS items_seen ON items(seen_at);
CREATE TABLE IF NOT EXISTS rankings (
  item_id INTEGER PRIMARY KEY REFERENCES items(id) ON DELETE CASCADE,
  priority TEXT NOT NULL, score INTEGER NOT NULL, reasons TEXT, corrected_by_user TEXT);
CREATE TABLE IF NOT EXISTS summaries (
  id INTEGER PRIMARY KEY, scan_id INTEGER NOT NULL REFERENCES scans(id) ON DELETE CASCADE,
  chat TEXT NOT NULL, summary_text TEXT NOT NULL, model TEXT);
CREATE TABLE IF NOT EXISTS rules (
  id INTEGER PRIMARY KEY, type TEXT NOT NULL, value TEXT NOT NULL, points INTEGER, enabled INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
"""
# Fields that hold names or message text are encrypted when a field cipher is used.
SECRET = ("sender", "chat", "preview", "raw_time_text", "summary_text", "reasons")


class Cipher(Protocol):
    def encrypt(self, data: bytes) -> bytes: ...
    def decrypt(self, data: bytes) -> bytes: ...


class NoCipher:
    """Used with SQLCipher (whole file encrypted) and in tests."""

    def encrypt(self, data: bytes) -> bytes:
        return data

    def decrypt(self, data: bytes) -> bytes:
        return data


class DpapiCipher:  # pragma: no cover - Windows only
    def __init__(self):
        import ctypes
        import ctypes.wintypes as wt

        class BLOB(ctypes.Structure):
            _fields_ = [("cbData", wt.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]
        self._ct, self._BLOB = ctypes, BLOB

    def _call(self, data: bytes, protect: bool) -> bytes:
        ct = self._ct
        buf = ct.create_string_buffer(data, len(data))
        bin_ = self._BLOB(len(data), ct.cast(buf, ct.POINTER(ct.c_char)))
        bout = self._BLOB()
        fn = ct.windll.crypt32.CryptProtectData if protect else ct.windll.crypt32.CryptUnprotectData
        if not fn(ct.byref(bin_), None, None, None, None, 0, ct.byref(bout)):
            raise OSError("DPAPI failed")
        try:
            return ct.string_at(bout.pbData, bout.cbData)
        finally:
            ct.windll.kernel32.LocalFree(bout.pbData)

    def encrypt(self, data: bytes) -> bytes:
        return self._call(data, True)

    def decrypt(self, data: bytes) -> bytes:
        return self._call(data, False)


def _iso(d: Optional[datetime]) -> Optional[str]:
    return d.isoformat(timespec="seconds") if d else None


class Store:
    def __init__(self, path: Path, cipher: Optional[Cipher] = None, connect=sqlite3.connect):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.cipher = cipher or NoCipher()
        self._plain = isinstance(self.cipher, NoCipher)
        self.db = connect(str(self.path))
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA secure_delete = ON")
        self.db.executescript(SCHEMA)

    # --- field encryption -------------------------------------------------
    def _enc(self, text: Optional[str]) -> Optional[str]:
        if text is None or self._plain:
            return text
        return base64.b64encode(self.cipher.encrypt(text.encode("utf-8"))).decode("ascii")

    def _dec(self, text: Optional[str]) -> Optional[str]:
        if text is None or self._plain:
            return text
        return self.cipher.decrypt(base64.b64decode(text)).decode("utf-8")

    # --- scans --------------------------------------------------------------
    def start_scan(self, now: datetime) -> int:
        cur = self.db.execute("INSERT INTO scans(started_at) VALUES (?)", (_iso(now),))
        self.db.commit()
        return cur.lastrowid

    def finish_scan(self, scan_id: int, now: datetime, status: str, item_count: int,
                    new_count: int, engine: str = "") -> None:
        started = self.db.execute("SELECT started_at FROM scans WHERE id=?", (scan_id,)).fetchone()[0]
        dur = (now - datetime.fromisoformat(started)).total_seconds()
        self.db.execute("UPDATE scans SET finished_at=?, duration_s=?, status=?, item_count=?, new_count=?, "
                        "engine_used=? WHERE id=?", (_iso(now), dur, status, item_count, new_count, engine, scan_id))
        self.db.commit()

    # --- items --------------------------------------------------------------
    def add_item(self, scan_id: int, it: Item, r: Ranking, seen_at: datetime) -> int:
        cur = self.db.execute(
            "INSERT INTO items(scan_id, seen_at, source, activity_type, sender, chat, is_direct, is_muted, "
            "raw_time_text, posted_at_estimate, preview, unread_count, unread_increase, unseen_count, is_new, "
            "ocr_confidence) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (scan_id, _iso(seen_at), it.source, it.activity_type, self._enc(it.sender), self._enc(it.chat),
             int(it.is_direct), int(it.is_muted), self._enc(it.raw_time_text), _iso(it.posted_at_estimate),
             self._enc(it.preview), it.unread_count, it.unread_increase, it.unseen_count, int(it.is_new),
             it.ocr_confidence))
        it.id = cur.lastrowid
        self.db.execute("INSERT INTO rankings(item_id, priority, score, reasons) VALUES (?,?,?,?)",
                        (it.id, r.priority, r.score, self._enc("\n".join(r.reasons))))
        self.db.commit()
        return it.id

    def add_summary(self, scan_id: int, chat: str, text: str, model: str) -> None:
        self.db.execute("INSERT INTO summaries(scan_id, chat, summary_text, model) VALUES (?,?,?,?)",
                        (scan_id, self._enc(chat), self._enc(text), model))
        self.db.commit()

    def mark_handled(self, item_id: int, now: datetime) -> None:
        self.db.execute("UPDATE items SET handled_at=? WHERE id=?", (_iso(now), item_id))
        self.db.commit()

    def correct_priority(self, item_id: int, priority: str) -> None:
        self.db.execute("UPDATE rankings SET corrected_by_user=? WHERE item_id=?", (priority, item_id))
        self.db.commit()

    # --- reads for the parser and frequency --------------------------------
    def last_states(self) -> dict:
        """state_key -> ChatState from each chat's most recent row."""
        rows = self.db.execute("SELECT source, sender, chat, preview, unread_count FROM items "
                               "WHERE source != 'activity' ORDER BY id").fetchall()
        states = {}
        for source, sender, chat, preview, unread in rows:
            it = Item(source=source, sender=self._dec(sender), chat=self._dec(chat), preview=self._dec(preview))
            states[state_key(it)] = ChatState(self._dec(preview), unread)
        return states

    def seen_activity(self, days: int, now: datetime) -> list[str]:
        rows = self.db.execute("SELECT preview FROM items WHERE source='activity' AND seen_at >= ?",
                               (_iso(now - timedelta(days=days)),)).fetchall()
        return [self._dec(p) for (p,) in rows]

    def observations(self, days: int, now: datetime) -> list[Observation]:
        rows = self.db.execute("SELECT seen_at, source, sender, chat, is_direct, unread_increase FROM items "
                               "WHERE seen_at >= ?", (_iso(now - timedelta(days=days)),)).fetchall()
        return [Observation(datetime.fromisoformat(s), src, self._dec(snd), self._dec(c), bool(d), inc or 0)
                for s, src, snd, c, d, inc in rows]

    def recent_items(self, n: int = 50) -> list:
        """The last n stored items (newest first) with the priority they were given, for the rule test."""
        rows = self.db.execute(
            "SELECT i.source, i.sender, i.chat, i.preview, i.is_direct, i.is_muted, i.unread_count, r.priority "
            "FROM items i JOIN rankings r ON r.item_id = i.id WHERE i.handled_at IS NULL "
            "ORDER BY i.id DESC LIMIT ?", (n,)).fetchall()
        return [(Item(source=src, sender=self._dec(snd), chat=self._dec(c), preview=self._dec(pv),
                      is_direct=bool(d), is_muted=bool(m), unread_count=u or 0), pr)
                for src, snd, c, pv, d, m, u, pr in rows]

    # --- settings -------------------------------------------------------------
    def set_setting(self, key: str, value: str) -> None:
        self.db.execute("INSERT INTO settings(key, value) VALUES (?,?) "
                        "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
        self.db.commit()

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        row = self.db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    # --- retention --------------------------------------------------------------
    def purge_older_than(self, days: int, now: datetime) -> int:
        cutoff = _iso(now - timedelta(days=days))
        n = self.db.execute("DELETE FROM items WHERE seen_at < ?", (cutoff,)).rowcount
        self.db.execute("DELETE FROM summaries WHERE scan_id IN (SELECT id FROM scans WHERE started_at < ?)", (cutoff,))
        self.db.execute("DELETE FROM scans WHERE started_at < ?", (cutoff,))
        self.db.commit()
        return n

    def clear_all(self) -> list[str]:
        """Close and delete the database and its WAL / journal files. Returns the paths removed."""
        self.db.close()
        removed = []
        for suffix in ("", "-wal", "-shm", "-journal"):
            p = Path(str(self.path) + suffix)
            if p.exists():
                os.remove(p)
                removed.append(str(p))
        return removed

    def close(self) -> None:
        self.db.close()
