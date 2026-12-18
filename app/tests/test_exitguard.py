"""RISK-020 exit watchdog: a hung exit is logged and ended; a normal exit leaves an empty log."""
import subprocess
import sys
import time
from pathlib import Path

from kizuki.exitguard import LOG_NAME, last_exit_hung

SRC = str(Path(__file__).resolve().parents[1] / "src")


def _run(folder, body):
    code = (f"import sys; sys.path.insert(0, {SRC!r}); from pathlib import Path; "
            f"from kizuki.exitguard import arm; f = arm(Path({str(folder)!r}), 1); {body}")
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-c", code], timeout=30)
    return r.returncode, time.monotonic() - t


def test_hung_exit_is_logged_and_ended(tmp_path):
    rc, took = _run(tmp_path, "import time; time.sleep(25)")
    assert rc != 0 and took < 15
    log = (tmp_path / LOG_NAME).read_text(encoding="utf-8")
    assert "sleep" in log or "line" in log.lower()
    assert last_exit_hung(tmp_path)


def test_normal_exit_leaves_empty_log_and_keeps_previous(tmp_path):
    (tmp_path / LOG_NAME).write_text("old stacks", encoding="utf-8")
    rc, _ = _run(tmp_path, "pass")
    assert rc == 0 and not last_exit_hung(tmp_path)
    assert (tmp_path / "exit-hang-previous.log").read_text(encoding="utf-8") == "old stacks"
