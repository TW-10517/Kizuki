"""B1 reader service: scan states and coverage (REQ-011, D-015, T-033).

Rows are made up, in the shape live Teams gives them (checks 6b-6j)."""
from datetime import datetime

from kizuki.briefing import Briefing
from kizuki.scan import Row, ScanResult, classify, describe

NOW = datetime(2026, 12, 17, 10, 0)


def hdr(name, expanded=True):
    return Row(name=name, level=1, expanded=expanded)


def chat(name):
    return Row(name=name, level=2)


GOOD = [
    hdr("お気に入り"),
    chat("チャット 山田 花子 最後のメッセージ 資料を送りました 9:12"),
    hdr("Production Team 3 バッジ付きチャット数 コンテキスト メニューあり", expanded=False),
    hdr("チャット"),
    chat("未読メッセージ 会議チャット 定例会議 最後のメッセージ Kato: 資料あります 10:41"),
    chat("グループ チャット 開発 最後のメッセージ Sato: ビルド完了 ミュート 12/15"),
    chat("チャット Ito 最後のメッセージ あなた: OK 9:41"),
]


def test_good_list_is_ok_with_full_coverage():
    r = classify(GOOD)
    assert r.state == "ok" and r.coverage_ok
    assert r.chats_read == 4 and r.unread == 1 and r.teams == 1
    assert len(r.items) == 5


def test_no_window_is_teams_not_open():
    assert classify(None).state == "teams_not_open"


def test_window_but_no_rows_is_chat_list_not_showing():
    assert classify([]).state == "chat_list_not_showing"


def test_sign_in_title_is_signed_out():
    assert classify([], window_title="サインイン | Microsoft Teams").state == "signed_out"
    assert classify([], window_title="Sign in | Microsoft Teams").state == "signed_out"


def test_access_denied_is_blocked():
    assert classify(None, error="COMError: アクセスが拒否されました (access denied)").state == "blocked"


def test_rows_but_nothing_parses_is_layout_changed():
    rows = [hdr("チャット")] + [chat(f"Conversation {i} Latest: hi 9:0{i}") for i in range(5)]
    r = classify(rows)
    assert r.state == "layout_changed" and r.chats_read == 0


def test_names_without_previews_is_previews_off():
    rows = [hdr("チャット")] + [chat(f"チャット Person {i}") for i in range(6)]
    r = classify(rows)
    assert r.state == "previews_off"


def test_chats_header_missing_means_partial_coverage():
    rows = [chat("チャット Ito 最後のメッセージ hi 9:00"), chat("チャット Kato 最後のメッセージ yo 8:00")]
    r = classify(rows)
    assert r.state == "ok" and not r.coverage_ok
    assert "scroll" in r.coverage_note.lower()


def test_chats_section_collapsed_means_partial_coverage():
    rows = [hdr("お気に入り"), chat("チャット Ito 最後のメッセージ hi 9:00"), hdr("チャット", expanded=False)]
    r = classify(rows)
    assert not r.coverage_ok and "collapsed" in r.coverage_note.lower()


def test_english_teams_headers():
    rows = [hdr("Favorites"), hdr("Chats"), chat("Chat Ann Lee Last message hi 9:00")]
    r = classify(rows)
    assert r.state == "ok" and r.coverage_ok and r.chats_read == 1


def test_nothing_new_is_never_claimed_on_partial_coverage():
    partial = classify([chat("チャット Ito 最後のメッセージ hi 9:00")])
    text = describe(partial, Briefing(scanned_at=NOW))
    assert "Nothing new" not in text and "1 chat" in text and "scroll" in text.lower()


def test_nothing_new_states_what_was_read():
    full = classify(GOOD)
    text = describe(full, Briefing(scanned_at=NOW))
    assert "Nothing new in the 4 chats read" in text


def test_error_state_text_says_what_to_do():
    text = describe(classify(None), None)
    assert "Teams isn't open" in text and "Nothing new" not in text


def test_scan_result_never_has_items_in_error_states():
    for r in (classify(None), classify([]), classify(None, error="COMError: access denied")):
        assert r.items == [] and isinstance(r, ScanResult)
