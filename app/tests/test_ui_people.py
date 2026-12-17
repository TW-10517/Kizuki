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
