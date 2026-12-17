"""People page buttons save to the store (offscreen Qt, made-up names)."""
import os
import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication  # noqa: E402

from kizuki.prefs import get_list, get_points  # noqa: E402
from kizuki.store import Store  # noqa: E402
from kizuki.ui.people_view import PeoplePage  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_add_keyword_edit_points_and_test(qapp, tmp_path):
    s = Store(tmp_path / "k.db")
    page = PeoplePage(lambda: s)
    page.refresh()
    page.add_text.setText("今すぐ")
    page.add_kind.setCurrentIndex(page.add_kind.findData("urgent_keywords"))
    page._add()
    assert "今すぐ" in get_list(s, "urgent_keywords")
    page.edit_btn.setChecked(True)
    page.spins["vip"].setValue(45)
    page.edit_btn.setChecked(False)
    assert get_points(s)["vip"] == 45
    page._test()
    assert "Run Brief me first" in page.test_note.text()
    page._change("vips", "Ito", True)
    assert get_list(s, "vips") == ["Ito"]


def test_settings_page_saves_names_retention_and_clears(qapp, tmp_path):
    from kizuki.prefs import retention_days
    from kizuki.ui.app import MainWindow
    from kizuki.rules import RuleConfig
    from kizuki.ui.settings_view import SettingsPage
    db = tmp_path / "k.db"
    win = MainWindow(lambda: Store(db), RuleConfig())
    win.db_file = str(db)
    page = win.settings
    page.refresh()
    page.name_in.setText("Gokul")
    page._add_name()
    assert get_list(win.store(), "display_names") == ["Gokul"]
    page.keep.setValue(14)
    page._keep_set()
    assert retention_days(win.store()) == 14
    page._toggle_pause()
    win.brief()                       # paused: no scan starts
    assert not win.busy and "Paused" in win.status.text()
    removed = win.clear_all_data()
    assert str(db) in removed and not db.exists()
    assert get_list(win.store(), "display_names") == []      # fresh store after clearing
    assert isinstance(page, SettingsPage)


def test_change_hotkey_rejects_bad_keys(qapp, tmp_path):
    from kizuki.ui.app import MainWindow
    from kizuki.rules import RuleConfig
    win = MainWindow(lambda: Store(tmp_path / "k.db"), RuleConfig())
    ok, msg = win.change_hotkey("Shift+B")
    assert not ok and "can't be used" in msg
