# Test Report

| Date | Command | Result | Failures / notes |
| --- | --- | --- | --- |
| 2026-12-16 | `python3 -m py_compile phase0/*.py` (Linux, syntax only) | PASS | Not a functional test. No script has run on Windows |
| 2026-12-17 | `python3 -m pytest -q` in app/ (Linux, Python 3.13, rapidfuzz) | 38 passed | First run: 3 failures. 1 real bug (time parser merged "30 8:00" into "308:00", fixed); 2 wrong test expectations (urgent 1:1 = 55 = Today per plan points; prompt template itself contains </msg>), fixed. Not run on Windows; DpapiCipher untested |
| 2026-12-17 | `phase0\run_phase0_auto.bat` on the user's PC (Windows 11, Python 3.12.10) | check 0 PASS, check 8 PASS, check 6 PASS, check 7 FAIL, pytest 38/38 PASS | check 7: qwen2.5:3b 18.9 s but obeyed hostile text and copied instead of summarising; qwen2.5:7b 33.5 s and answered in Chinese |
| 2026-12-17 | `phase0\check_7b_ai_prompt.py` (user's PC, run by Claude) | 3b PASS warm, 7b FAIL | 3b: 36.0 s cold / 18.1 s warm, 10/10, no HACKED. 7b: 76.1 s cold, second run 0/10 |
| 2026-12-17 | `phase0\check_6b_live_reader.py` (user's PC, run by Claude) | PASS (partial) | 74 chats, 1.86 s, Teams not brought to front. Unread detected 0 (unproven); briefing_live.txt not reviewed by user yet; minimised not tested |
| 2026-12-17 | `python -m pytest -q` in app/ (user's PC, Python 3.12.10) | 52 passed | After T-020 changes: JSON prompt, keep_alive, warm_up, batches of 5 |
| 2026-12-17 | Live qwen2.5:3b via app ai.summarise (scratch scripts, user's PC) | FAIL vs REQ-008 | warm_up cold load 3.2 s. 10 chats: 29.0 / 31.8 / 31.4 / 31.5 s; cached repeat 22.6 s. Batches of 5: wrong chat credited (e.g. General given Ito's invoice request). batch_size=1: 34.5–36.1 s, Chinese in 2/10, "17:00" → "3 PM". Hostile text never obeyed |
| 2026-12-17 | `python -m pytest -q` in app/ (user's PC) | 53 passed | Adds rules-only v1 pipeline test (T-021) |
| 2026-12-17 | phase0 check_6f_structure_probe.py (live, read-only) | Finding | Tree is virtualised: ScrollPattern view 28.5% at 47.6%; 47 rows rendered. One row starts "未読メッセージ 会議チャット …" and was rejected by the parser (BUG-006) |
| 2026-12-17 | `python -m pytest -q` in app/ | 54 passed | New test for the unread prefix (fails before fix, passes after) |
| 2026-12-17 | phase0 check_6b_live_reader.py after fix | PASS | 2.19 s, Teams not brought to front, unread_detected 1 (matches the chat the user left unread) |
| 2026-12-17 | `python -m pytest -q` in app/ | 68 passed | Adds 14 scan-service tests (states, coverage, no false "Nothing new") |
| 2026-12-17 | `python -m kizuki brief --counts-only` (live) | PASS | ok, 23 chats, 4 teams, 2 unread, coverage ok, 2.72 s |
| 2026-12-17 | phase0/check_b1_ten_scans.py (live, B1 gate) | PASS | 10/10 ok; unread 2 every scan; Teams never activated; minimised unchanged; 1.25–2.16 s; new items 17, 0, 0, 1, 0… |
| 2026-12-17 | `python -m pytest -q` in app/ | 92 passed | Adds 24 question-matcher tests (T-035), including BUG-007 regression |
| 2026-12-17 | `python -m kizuki ask "<q>" --counts-only` (live) | PASS (counts) | needs me 7, unread 6, today 13, 見積 0; 1.8–4.2 s; one first run 31 s (RISK-018). Correctness of answers needs the user |
| 2026-12-17 | `python -m kizuki app --demo --screenshot` | PASS | Briefing screen renders with made-up data: command bar, rail, Now/Today/FYI cards, reason chips, unread badges |
| 2026-12-17 | phase0/check_b2_live_app.py (live window) | FAIL → fixed → PASS | First: COM 0x8001010D + crash (BUG-008). After fix: 2 scans ok, 23 chats, Teams minimised and not in front. Hotkey Ctrl+Alt+K not registered (taken) |
| 2026-12-17 | `python -m pytest -q` in app/ | 97 passed | Adds 5 Item-detail support tests (points, raw text, saved + encrypted lists, handled) |
| 2026-12-17 | `kizuki app --demo --screenshot` with first item open | PASS | Two-pane Item detail renders as approved; fixed VIP label and an untrue "will suggest a rule change" line |
| 2026-12-17 | phase0/check_b2_live_app.py (live) | PASS | 2 scans ok (23/27 chats); hotkey Ctrl+Alt+B registered; Teams already in front before each scan and unchanged after |
| 2026-12-17 | `python -m pytest -q` in app/ | 103 passed | Adds People & channels tests (5 logic, 1 offscreen UI) |
| 2026-12-17 | `kizuki app --demo --page people --screenshot` | PASS | People & channels renders as approved: who messages you, lists with remove, add, rule points, test button |
| 2026-12-17 | `python -m pytest -q` in app/ | 109 passed | Adds hotkey parsing, retention, pause, Settings page tests |
| 2026-12-17 | Live hotkey change script (work PC) | PASS | Ctrl+Alt+B → Ctrl+Shift+Space ok; Ctrl+Alt+K refused, previous kept; back to Ctrl+Alt+B saved; pause/resume |
| 2026-12-17 | `kizuki app --demo --page settings --screenshot` | PASS (partial) | Matches screen 6 except Theme and App language (not built) |
| 2026-12-17 | `python -m pytest -q` in app/ | 114 passed | Adds 5 point tests |
| 2026-12-17 | `kizuki app --demo --ask "What needs me?" --screenshot` | PASS | Answer panel with Show in Teams / Open in Kizuki and the honest "lower in the list" note |
| 2026-12-17 | phase0/check_b3_point.py (live, counts only) | PASS | 23/23 chats located: 6 visible, 3 above, 14 below, 0 not found; Teams state unchanged |
| 2026-12-17 | `python -m pytest -q` in app/ | 122 passed | Adds first-run checks and no-network tests |
| 2026-12-17 | `kizuki app --demo --first-run --screenshot` | PASS | First-run setup renders as approved; Finish enabled at 5 of 5 |
| 2026-12-17 | `Setup.cmd` (offline) then demo in app\.venv | PASS | 7 packages from wheels\, no internet; pythoncom, pywinauto, PySide6, rapidfuzz import; demo window rendered |
| 2026-12-17 | `python -m pytest -q` in app/ | 123 passed | Adds 今すぐ default test (D-022); People tests use 早めに as the custom keyword |
| 2026-12-17 | phase0/check_b4_e2e.py (live, counts only, temp database) | PARTIAL | Scan ok, 48 chats, coverage ok, 0 now / 16 today / 23 FYI. Ask: What needs me? 16 (= Now+Today), urgent today 0, Unread 8, 今日の未読 8, 確認 3, 至急 0. Show in Teams: Teams was minimised, so no highlight. Teams front → not front, not minimised → minimised (BUG-010, cause unknown). No errors |
| 2026-12-17 | check_b4_e2e.py rerun (Teams restored) | FAIL → fixed → PASS | Harness ran its finish step on the scan thread and deadlocked (script bug). Then on-screen rows came back "covered" by Kizuki's own window (BUG-011). After fix: below, above, visible + Kizuki moved aside, highlight shown, Teams state unchanged. 1 of 4 runs hung at exit (RISK-020) |
| 2026-12-17 | check_b4_e2e.py ×2 (Teams minimised by user) | PASS | All candidates "minimised", no highlight, Teams state unchanged, clean exit |
| 2026-12-17 | `python -m pytest -q` in app/ | 123 passed | After BUG-011 fix |
| 2026-12-18 | `kizuki app --demo` screenshots of Briefing, People, Settings, Ask, First-run (before and after) | PASS (own review) | Fixed: unstyled scrollbars with arrows, mixed font and button sizes, text-only rail, system terms in chips ("1:1 chat", "keyword 至急", "@mention (name match)"), run-on Ask answer, "~" counts, long data path, middle-dot strings, missing spinbox arrows after restyle |
| 2026-12-18 | `python -m pytest -q` in app/ | 125 passed | Adds answer headline and reason wording tests |
| 2026-12-18 | `python -m pytest -q` in app/ | 127 passed | Adds exit watchdog tests: a hung process is logged and ended in under 15 s; a normal exit leaves an empty log |
| 2026-12-18 | Demo app quit ×3 with watchdog armed | PASS | exit 0 in 5–6 s each, exit-hang.log empty |
