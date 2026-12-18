"""UI wording: rule reasons shown in plain words (no Qt needed)."""
from kizuki.ui.theme import nice_reason


def test_reasons_read_as_plain_words():
    assert nice_reason("1:1 chat") == "Direct"
    assert nice_reason("keyword 至急") == "至急"
    assert nice_reason("@mention (name match)") == "Mentions you"
    assert nice_reason("VIP") == "VIP"
