"""Parser tests for direct reading (D-010). Names are made up, in the shape Teams uses."""
from datetime import datetime

from kizuki.parser import detect_new
from kizuki.teams_reader import parse_chat_item, parse_names, parse_team_badge

NOW = datetime(2026, 12, 17, 10, 0)


def test_direct_chat_from_other_person():
    it = parse_chat_item("チャット 山田 花子 連絡可能 最後のメッセージ 資料を送りました 12/16")
    assert (it.chat, it.sender, it.preview, it.raw_time_text) == ("山田 花子", "山田 花子", "資料を送りました", "12/16")
    assert it.is_direct and not it.is_muted and not it.from_me


def test_direct_chat_from_me_is_never_new():
    it = parse_chat_item("チャット Taro Sato 最後のメッセージ あなた: OK, thanks 9:41")
    assert it.from_me and it.sender == "You" and it.preview == "OK, thanks" and it.raw_time_text == "9:41"
    [it] = detect_new([it], {}, NOW)
    assert not it.is_new


def test_group_chat_with_sender_and_comma_names():
    it = parse_chat_item("グループ チャット 鈴木、田中、Ito ミュート 最後のメッセージ 鈴木: 明日の件、確認お願いします 昨日")
    assert it.chat == "鈴木、田中、Ito" and it.sender == "鈴木"
    assert it.preview == "明日の件、確認お願いします" and it.raw_time_text == "昨日"
    assert it.is_muted and not it.is_direct


def test_meeting_chat_and_preview_with_colon_in_direct_chat():
    m = parse_chat_item("会議チャット 定例会議 最後のメッセージ Kato: Note: room changed 14:05")
    assert m.sender == "Kato" and m.preview == "Note: room changed"
    d = parse_chat_item("チャット Ito 最後のメッセージ Note: room changed 14:05")
    assert d.sender == "Ito" and d.preview == "Note: room changed"


def test_unread_markers():
    assert parse_chat_item("チャット Ito 3 件の未読メッセージ 最後のメッセージ hi 9:00").unread_count == 3
    assert parse_chat_item("チャット Ito 未読 最後のメッセージ hi 9:00").unread_count == 1
    assert parse_chat_item("Chat Ito Unread Last message hi 9:00").unread_count == 1


def test_english_labels():
    it = parse_chat_item("Chat Ann Lee Available Muted Last message You: see you 10/3")
    assert it.chat == "Ann Lee" and it.is_muted and it.from_me and it.raw_time_text == "10/3"


def test_muted_label_after_preview_as_teams_writes_it():
    it = parse_chat_item("グループ チャット 開発 最後のメッセージ Sato: ビルド完了 ミュート 12/15")
    assert it.is_muted and it.preview == "ビルド完了" and it.sender == "Sato" and it.raw_time_text == "12/15"


def test_team_badge_as_teams_writes_it():
    t = parse_team_badge("Production Team 3 バッジ付きチャット数 コンテキスト メニューあり")
    assert t.chat == "Production Team" and t.unread_count == 3


def test_team_badge_and_non_chat_rows():
    t = parse_team_badge("Production Team バッジ付きチャット数 4 コンテキスト メニューあり")
    assert t.source == "channel" and t.chat == "Production Team" and t.unread_count == 4
    items = parse_names(["お気に入り", "Copilot", "チャット A 最後のメッセージ x 9:00",
                         "Dev バッジ付きチャット数 2 コンテキスト メニューあり"])
    assert [i.source for i in items] == ["chat", "channel"]


def test_chat_without_messages():
    it = parse_chat_item("チャット New Person")
    assert it.chat == "New Person" and it.preview == ""


def test_unread_prefix_before_type_as_teams_writes_it():
    """Live Teams (2026-12-17, check 6f) puts the unread label first: these rows were dropped."""
    m = parse_chat_item("未読メッセージ 会議チャット 定例会議 最後のメッセージ Kato: 資料あります 10:41")
    assert m is not None and m.unread_count == 1 and m.chat == "定例会議"
    assert m.sender == "Kato" and m.preview == "資料あります" and m.raw_time_text == "10:41"
    d = parse_chat_item("未読メッセージ チャット Ito 最後のメッセージ hi 9:00")
    assert d is not None and d.unread_count == 1 and d.is_direct and d.chat == "Ito"
    e = parse_chat_item("Unread message Chat Ito Last message hi 9:00")
    assert e is not None and e.unread_count == 1 and e.chat == "Ito"
    assert parse_chat_item("チャット Ito 最後のメッセージ hi 9:00").unread_count == 0
