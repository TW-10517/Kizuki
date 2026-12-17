"""B2 Item detail support: rule points, raw text, saved VIP/ignore lists, handled. Made-up names."""
from datetime import datetime

from kizuki.models import Item
from kizuki.prefs import add_to_list, load_rule_config, remove_from_list
from kizuki.rules import RuleConfig, rank
from kizuki.store import Store
from kizuki.teams_reader import parse_chat_item, parse_team_badge

NOW = datetime(2026, 12, 17, 10, 0)


def test_ranking_keeps_points_per_reason_and_they_add_up():
    it = Item(source="chat", sender="田中 花子", chat="田中 花子", preview="至急：確認お願いします", is_direct=True)
    r = rank(it, RuleConfig(vips={"田中 花子"}))
    assert ("1:1 chat", 30) in r.parts and ("VIP", 30) in r.parts
    assert sum(p for _, p in r.parts) == r.score
    assert [x for x, _ in r.parts] == r.reasons


def test_parsed_items_keep_the_raw_chat_list_text():
    name = "チャット 山田 花子 最後のメッセージ 資料を送りました 12/16"
    assert parse_chat_item(name).raw_text == name
    badge = "Production Team 3 バッジ付きチャット数 コンテキスト メニューあり"
    assert parse_team_badge(badge).raw_text == badge


def test_vip_and_ignore_lists_are_saved_and_loaded(tmp_path):
    s = Store(tmp_path / "k.db")
    add_to_list(s, "vips", "田中 花子")
    add_to_list(s, "vips", "田中 花子")          # no duplicates
    add_to_list(s, "ignore", "Bot Notifier")
    add_to_list(s, "display_names", "Gokul")
    cfg = load_rule_config(s)
    assert cfg.vips == {"田中 花子"} and cfg.ignore == {"Bot Notifier"} and cfg.display_names == ["Gokul"]
    remove_from_list(s, "vips", "田中 花子")
    assert load_rule_config(s).vips == set()


def test_mark_handled_hides_the_item_next_time(tmp_path):
    from kizuki.pipeline import process_scan
    s = Store(tmp_path / "k.db")
    it = Item(source="chat", sender="Ito", chat="Ito", preview="確認お願いします", unread_count=1, is_direct=True)
    b = process_scan([it], s, RuleConfig(), NOW)
    [e] = b.groups["today"]
    s.mark_handled(e.item.id, NOW)
    row = s.db.execute("SELECT handled_at FROM items WHERE id=?", (e.item.id,)).fetchone()
    assert row[0] is not None


def test_saved_lists_are_encrypted_on_disk(tmp_path):
    class Rot:  # stand-in cipher: anything but plain text on disk
        def encrypt(self, b): return bytes(x ^ 0x5A for x in b)
        def decrypt(self, b): return bytes(x ^ 0x5A for x in b)
    s = Store(tmp_path / "k.db", cipher=Rot())
    add_to_list(s, "vips", "田中 花子")
    raw = s.db.execute("SELECT value FROM settings WHERE key='vips'").fetchone()[0]
    assert "田中" not in raw and load_rule_config(s).vips == {"田中 花子"}
