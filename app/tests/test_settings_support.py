"""Settings support: hotkey parsing, retention bounds, pause. No Teams."""
from kizuki.prefs import is_paused, retention_days, set_paused, set_retention_days
from kizuki.store import Store
from kizuki.ui.hotkey import MOD_ALT, MOD_CONTROL, MOD_SHIFT, parse


def test_hotkey_parse_accepts_and_normalises():
    assert parse("Ctrl+Alt+B") == (MOD_CONTROL | MOD_ALT, ord("B"), "Ctrl+Alt+B")
    assert parse("alt + ctrl + b")[2] == "Ctrl+Alt+B"
    assert parse("Ctrl+Shift+Space")[1:] == (0x20, "Ctrl+Shift+Space")
    assert parse("Ctrl+F9")[1] == 0x78
    assert parse("Meta+K")[2] == "Win+K"


def test_hotkey_parse_rejects_unsafe_or_unusable():
    for bad in ("B", "Shift+B", "Ctrl+Alt", "Ctrl+Alt+Del", "Hyper+B", "", "Ctrl+F13", "Ctrl+あ"):
        assert parse(bad) is None, bad


def test_retention_is_bounded_and_saved(tmp_path):
    s = Store(tmp_path / "k.db")
    assert retention_days(s) == 30
    assert set_retention_days(s, 0) == 1 and set_retention_days(s, 9999) == 365
    set_retention_days(s, 14)
    assert retention_days(s) == 14
    s.set_setting("retention_days", "abc")
    assert retention_days(s) == 30


def test_pause_is_saved(tmp_path):
    s = Store(tmp_path / "k.db")
    assert not is_paused(s)
    set_paused(s, True)
    assert is_paused(s)
