"""Point at a chat (B3): where its row is relative to what Teams shows. Made-up names."""
from kizuki.models import Item
from kizuki.point import Located, locate

VIEW = (0, 100, 350, 500)       # chat list shows y 100..500
ROW = 70


def rows(names, first_top=100):
    return [(n, (0, first_top + k * ROW, 350, first_top + (k + 1) * ROW)) for k, n in enumerate(names)]


def chat(name, raw=""):
    return Item(source="chat", sender=name, chat=name, preview="x", raw_text=raw)


def row_text(name, msg="資料を送りました", t="10:14"):
    return f"チャット {name} 最後のメッセージ {msg} {t}"


def test_visible_row_by_exact_text():
    names = [row_text("Ito"), row_text("田中 花子")]
    got = locate(chat("田中 花子", raw=names[1]), rows(names), VIEW)
    assert got.state == "visible" and got.rect == (0, 170, 350, 240)


def test_falls_back_to_chat_name_when_the_message_changed():
    names = [row_text("田中 花子", msg="新しいメッセージ")]
    got = locate(chat("田中 花子", raw=row_text("田中 花子")), rows(names), VIEW)
    assert got.state == "visible"


def test_below_and_above_count_rows():
    names = [row_text(f"P{k}") for k in range(12)]
    below = locate(chat("P10", raw=names[10]), rows(names), VIEW)
    assert below.state == "below" and below.rows_away == 5
    above = locate(chat("P0", raw=names[0]), rows(names, first_top=-180), VIEW)
    assert above.state == "above" and above.rows_away == 4
    assert "Scroll down in Teams" in below.message and "Scroll up" in above.message


def test_not_found_and_zero_size_rows():
    assert locate(chat("Nobody"), rows([row_text("Ito")]), VIEW).state == "not_found"
    flat = [(row_text("Ito"), (0, 0, 0, 0))]
    assert locate(chat("Ito", raw=row_text("Ito")), flat, VIEW).state == "not_found"


def test_messages_never_promise_kizuki_moves_teams():
    for st in ("visible", "below", "above", "not_found", "minimised", "covered", "teams_not_open"):
        m = Located(st, rows_away=2, name="Ito").message.lower()
        assert "kizuki will" not in m and "scrolling for you" not in m
