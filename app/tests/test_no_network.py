"""REQ-004: no network except 127.0.0.1. Static check of every Kizuki module, plus the AI host guard."""
import re
from pathlib import Path

import pytest

from kizuki import ai

SRC = Path(__file__).resolve().parent.parent / "src" / "kizuki"
NET = re.compile(r"^\s*(?:import|from)\s+(socket|urllib|http|requests|httpx|aiohttp|websocket|ftplib|smtplib|"
                 r"QtNetwork|PySide6\.QtNetwork)\b", re.M)
NET_INLINE = re.compile(r"PySide6\.QtNetwork|QNetworkAccessManager|socket\.socket")


def test_only_the_ai_module_imports_network_code():
    offenders = []
    for f in SRC.rglob("*.py"):
        text = f.read_text(encoding="utf-8")
        if f.name != "ai.py" and (NET.search(text) or NET_INLINE.search(text)):
            offenders.append(f.relative_to(SRC).as_posix())
    assert offenders == []


@pytest.mark.parametrize("url", ["http://example.com:11434", "http://10.0.0.5:11434", "https://ollama.ai"])
def test_ai_refuses_any_host_but_this_pc(url):
    with pytest.raises(ai.LocalOnlyError):
        ai.check_local(url)
