"""First-run checks from one scan result. Made-up names."""
from kizuki.models import Item
from kizuki.scan import ScanResult, setup_checks, teams_language


def chat(raw):
    return Item(source="chat", sender="Ito", chat="Ito", preview="x", raw_text=raw)


def test_language_from_row_words():
    assert teams_language([chat("チャット Ito 最後のメッセージ x 10:00")]) == "日本語"
    assert teams_language([chat("Chat Ito Last message x 10:00")]) == "English"
    assert teams_language([chat("??")]) == ""


def test_all_pass_on_a_good_scan():
    r = ScanResult("ok", items=[chat("チャット Ito 最後のメッセージ x 10:00")], chats_read=74)
    checks = setup_checks(r)
    assert all(ok for _, ok, _ in checks) and len(checks) == 5
    assert "74 chats found" in checks[2][2]


def test_previews_off_fails_only_that_check():
    checks = setup_checks(ScanResult("previews_off", chats_read=20))
    assert [ok for _, ok, _ in checks][:3] == [True, True, True]
    assert checks[-1][0] == "Message previews are off" and not checks[-1][1]


def test_teams_not_open_fails_everything_after():
    checks = setup_checks(ScanResult("teams_not_open"))
    assert not any(ok for _, ok, _ in checks)
