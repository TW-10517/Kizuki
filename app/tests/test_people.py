"""B2 People & channels support: saved keyword lists and points, recent items, rule test. Made-up names."""
from datetime import datetime, timedelta

from kizuki.models import Item
from kizuki.pipeline import process_scan
from kizuki.prefs import add_to_list, get_list, get_points, load_rule_config, remove_from_list, set_points
from kizuki.rules import DEFAULT_POINTS, RuleConfig
from kizuki.store import Store
from kizuki.people import test_rules, who_messages_you

NOW = datetime(2026, 12, 17, 10, 0)


def chat(sender, preview, unread=1, direct=True):
    return Item(source="chat", sender=sender, chat=sender, preview=preview, unread_count=unread, is_direct=direct)


def test_keyword_lists_start_from_the_defaults_and_can_change(tmp_path):
    s = Store(tmp_path / "k.db")
    assert get_list(s, "urgent_keywords") == RuleConfig().urgent_keywords
    add_to_list(s, "urgent_keywords", "早めに")
    remove_from_list(s, "request_keywords", "deadline")
    cfg = load_rule_config(s)
    assert "早めに" in cfg.urgent_keywords and "至急" in cfg.urgent_keywords
    assert "deadline" not in cfg.request_keywords and "確認" in cfg.request_keywords


def test_points_can_be_changed_and_unknown_keys_are_ignored(tmp_path):
    s = Store(tmp_path / "k.db")
    assert get_points(s) == DEFAULT_POINTS
    set_points(s, {"vip": 40, "made_up": 999, "mention": "x"})
    p = load_rule_config(s).points
    assert p["vip"] == 40 and p["mention"] == DEFAULT_POINTS["mention"] and "made_up" not in p


def test_recent_items_come_back_decrypted_newest_first(tmp_path):
    s = Store(tmp_path / "k.db")
    process_scan([chat("Ito", "確認お願いします")], s, RuleConfig(), NOW)
    process_scan([chat("Kato", "了解")], s, RuleConfig(), NOW + timedelta(minutes=5))
    got = s.recent_items(10)
    assert [i.sender for i, _ in got] == ["Kato", "Ito"]
    assert got[1][1] == "today"       # stored priority comes back too


def test_rule_test_counts_and_reports_moves(tmp_path):
    s = Store(tmp_path / "k.db")
    process_scan([chat("Ito", "早めに電話ください", direct=False)], s, RuleConfig(), NOW)
    before = test_rules(s, load_rule_config(s))
    add_to_list(s, "urgent_keywords", "早めに")
    after = test_rules(s, load_rule_config(s))
    assert before.counts["fyi"] == 1 and after.counts["today"] == 1
    assert after.moved == 1 and before.moved == 0


def test_who_messages_you_ranks_people_and_marks_lists(tmp_path):
    s = Store(tmp_path / "k.db")
    process_scan([chat("田中 花子", "a", unread=3), chat("Bot Notifier", "b", unread=9)], s, RuleConfig(), NOW)
    add_to_list(s, "vips", "田中 花子")
    add_to_list(s, "ignore", "Bot Notifier")
    rows = who_messages_you(s, NOW, kind="people")
    assert [(r.name, r.week, r.status) for r in rows] == [("Bot Notifier", 9, "ignored"), ("田中 花子", 3, "vip")]
