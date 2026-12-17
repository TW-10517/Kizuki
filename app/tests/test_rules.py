

def test_imasugu_is_urgent_by_default_t027():
    from kizuki.models import Item
    from kizuki.rules import RuleConfig, rank
    it = Item(source="chat", sender="Ito", chat="Ito", preview="今すぐ電話できますか？", is_direct=True)
    r = rank(it, RuleConfig())
    assert any("今すぐ" in x for x in r.reasons)
