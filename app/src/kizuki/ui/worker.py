"""Runs one scan off the UI thread. Read-only: same scan() as the command line (D-010)."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QObject, Signal

import copy

from ..frequency import FrequencyStats
from ..pipeline import process_scan
from ..prefs import load_rule_config, retention_days
from ..rules import RuleConfig
from ..scan import ScanResult, scan


class ScanWorker(QObject):
    stage = Signal(int, int)            # step (1 found Teams, 2 reading, 3 sorting), chats so far
    finished = Signal(object, object)      # ScanResult, Briefing or None
    located = Signal(object, object)       # item, point.Located
    failed = Signal(str)

    def __init__(self, store_factory, cfg: RuleConfig, demo=None):
        super().__init__()
        self._store_factory = store_factory
        self._cfg = cfg
        self._demo = demo               # callable returning (ScanResult, Briefing) for --demo
        self._cancel = False

        self._com_ready = False
        self.vips: set = set()

    def cancel(self) -> None:
        self._cancel = True

    def reset(self) -> None:
        self._cancel = False

    def run(self) -> None:
        try:
            if self._demo is not None:
                self.stage.emit(1, 0)
                result, briefing = self._demo()
                self.stage.emit(3, result.chats_read)
                self.finished.emit(result, briefing)
                return
            if not self._com_ready:  # UI Automation is COM: initialise it once, on this thread
                try:
                    import pythoncom
                    pythoncom.CoInitialize()
                except Exception:
                    pass
                self._com_ready = True
            self.stage.emit(1, 0)
            result: ScanResult = scan()
            if self._cancel:
                return
            self.stage.emit(2, result.chats_read)
            briefing = None
            if result.state == "ok":
                self.stage.emit(3, result.chats_read)
                store, now = self._store_factory(), datetime.now()
                try:
                    cfg = load_rule_config(store, base=copy.deepcopy(self._cfg))   # saved lists and points
                    briefing = process_scan(result.items, store, cfg, now, retention_days=retention_days(store))
                    briefing.freq = FrequencyStats(store.observations(7, now), now)
                    self.vips = cfg.vips
                finally:
                    store.close()   # one connection per scan, always closed (Clear all data needs the file free)
            if not self._cancel:
                self.finished.emit(result, briefing)
        except Exception as e:  # never crash the app on a scan
            self.failed.emit(f"{type(e).__name__}: {e}")


    def locate(self, item) -> None:
        """Find item's row in Teams for Show in Teams. Same thread as scans (COM rule, BUG-008)."""
        from ..point import Located, find_in_teams
        try:
            if self._demo is not None:
                self.located.emit(item, Located("below", rows_away=3, name=item.sender or item.chat))
                return
            if not self._com_ready:
                try:
                    import pythoncom
                    pythoncom.CoInitialize()
                except Exception:
                    pass
                self._com_ready = True
            self.located.emit(item, find_in_teams(item))
        except Exception as e:
            self.located.emit(item, Located("not_found", name=f"{item.sender or item.chat} ({type(e).__name__})"))
