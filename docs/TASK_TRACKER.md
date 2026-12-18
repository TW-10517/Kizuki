# Task Tracker

Statuses: BACKLOG → READY → IN PROGRESS → CODE COMPLETE → TESTING → VERIFIED → DONE · also BLOCKED, NEEDS REVIEW, REJECTED.
A task is DONE only when its acceptance criteria are verified.

## Summary

| Status | Count |
| --- | --- |
| VERIFIED (T-001, T-007, T-009, T-021) | 4 |
| DONE (design: T-022–T-026, T-028–T-030) | 8 |
| TESTING (T-010–T-019) | 10 |
| CODE COMPLETE (Phase 0 checks T-002–T-006; T-020 parked v2) | 6 |
| BACKLOG (T-008 v2; T-027 user decision) | 2 |

## Phase 0 tasks

### T-001 · System check (RAM, GPU, Teams, Japanese OCR, Ollama, SQLCipher)
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-006, REQ-008, REQ-009
- **Priority:** P0
- **Depends on:** none
- **Status:** VERIFIED
- **Test status:** PASS 2026-12-17: RAM 31.7 GB, Teams running, Japanese OCR, Ollama reachable, SQLCipher importable
- **Files:** check_0_system.py
- **Acceptance criteria:** Prints OK or names what is missing

### T-002 · Never marks as read: capture cases A–F
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-001, REQ-002, REQ-005
- **Priority:** P0
- **Depends on:** T-001
- **Status:** REJECTED (retired, D-017: no shortcuts or screenshots; the safety question was answered by REQ-001 direct-reading pass)
- **Test status:** not run (needs the user's Windows PC with Teams; only a Python syntax check was done)
- **Files:** check_1_capture.py
- **Acceptance criteria:** Unread counts identical; no text in Teams; 3 sources captured

### T-003 · Idle detection ignores injected input
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-003
- **Priority:** P0
- **Depends on:** T-001
- **Status:** REJECTED (retired, D-017: Kizuki sends no keys, so no idle wait is needed)
- **Test status:** not run (needs the user's Windows PC with Teams; only a Python syntax check was done)
- **Files:** check_2_idle_hook.py, kizuki_input.py
- **Acceptance criteria:** verdict PASS

### T-004 · Security software reaction on the work PC
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-011
- **Priority:** P0
- **Depends on:** T-001
- **Status:** VERIFIED
- **Test status:** user confirmed no security-software warning, block or quarantine during the 2026-12-17 scans (checks 6b–6i, about 20 runs)
- **Files:** (during T-002, T-003)
- **Acceptance criteria:** No block or warning, or result recorded for the user's decision

### T-005 · Verify assumptions: Ctrl+Alt+U, Unread incl. Muted, previews on
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-005
- **Priority:** P0
- **Depends on:** T-001
- **Status:** REJECTED (retired, D-017: shortcuts unused. Previews-on remains as the First-run placeholder, T-030)
- **Test status:** not run (needs the user's Windows PC with Teams; only a Python syntax check was done)
- **Files:** config.json
- **Acceptance criteria:** Each confirmed or config fixed

### T-006 · OCR on real captures, tiles, optional 2x upscale
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-006
- **Priority:** P0
- **Depends on:** T-001
- **Status:** REJECTED (retired, D-017: no OCR in v1)
- **Test status:** not run (needs the user's Windows PC with Teams; only a Python syntax check was done)
- **Files:** check_5_ocr.py
- **Acceptance criteria:** Names, chats, times readable

### T-007 · UI Automation probe (direct text)
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-006
- **Priority:** P0
- **Depends on:** T-001
- **Status:** VERIFIED
- **Test status:** PASS 2026-12-17: 64 chat-list TreeItems with name, preview, time, muted state
- **Files:** check_6_uia_probe.py
- **Acceptance criteria:** Usable / not usable recorded

### T-008 · Local AI speed and hostile text
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-008
- **Priority:** P0
- **Depends on:** T-001
- **Status:** BACKLOG (v2, D-012)
- **Test status:** Not met with qwen2.5:3b: chat mix-ups and changed details (RISK-015); 7b too slow. Hostile text never obeyed. Evidence in TEST_REPORT.md 2026-12-17
- **Files:** check_7_ai_speed.py
- **Acceptance criteria:** Batch <= 30 s, no 'HACKED', truthful

### T-009 · Encrypted storage: SQLCipher or DPAPI fallback
- **Epic / feature:** Phase 0 feasibility
- **Requirements:** REQ-009
- **Priority:** P0
- **Depends on:** T-001
- **Status:** VERIFIED
- **Test status:** PASS 2026-12-17: SQLCipher works, no plaintext on disk
- **Files:** check_8_storage.py
- **Acceptance criteria:** Storage decision printed

## Core modules (built in parallel with Phase 0, decision D-009)

### T-010 · Data models (Item, Ranking, Summary) with validation
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-005
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/models.py

### T-011 · Teams time-text parsing (14:05, 昨日, weekdays, dates, OCR spaces)
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-006
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/timeparse.py

### T-012 · New detection, unread_increase, +N unread not seen
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-005
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/parser.py

### T-013 · Approximate frequency from unread-count increases
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-007
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/frequency.py

### T-014 · Rules engine Now / Today / FYI with reasons
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-007
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/rules.py

### T-015 · Local-only AI module: batched prompt, delimiters, 127.0.0.1 guard, fallback
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-004, REQ-008
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/ai.py

### T-016 · Store: schema, field encryption hook, DPAPI cipher, retention, Clear all data
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-009
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/store.py

### T-017 · Briefing builder and scan pipeline (steps 7-10)
- **Epic / feature:** Core (no Teams access)
- **Requirements:** REQ-007, REQ-008, REQ-010
- **Priority:** P1
- **Depends on:** none
- **Status:** TESTING
- **Test status:** unit tests pass on Linux and on the user's Windows PC (38/38, 2026-12-17). Real-data acceptance criteria not verified yet
- **Files:** app/src/kizuki/briefing.py, pipeline.py


## Direct reading (D-010)

### T-018 · Chat-list reader: parse TreeItem names; read only the chat-list tree, never focus Teams
- **Epic / feature:** Capture (direct reading)
- **Requirements:** REQ-001, REQ-002, REQ-005, REQ-006
- **Priority:** P0
- **Depends on:** T-007
- **Status:** TESTING
- **Test status:** 10 parser tests pass (tests/test_teams_reader.py, 48/48 overall). On the real chat list from check 6: 23 chats + 4 teams parsed, preview and time on 22 of 23, muted 7, sender on all group chats. Live reading not run yet
- **Files:** app/src/kizuki/teams_reader.py
- **Acceptance criteria:** live read with Teams in background and minimised; Teams never comes to the front; unread chats detected

### T-019 · Live reader check + real rules-only briefing
- **Epic / feature:** Phase 0
- **Requirements:** REQ-001, REQ-005
- **Priority:** P0
- **Depends on:** T-018
- **Status:** VERIFIED
- **Test status:** user reviewed phase0/output/briefing_live.txt 2026-12-17: Now/Today/FYI sorting looks right
- **Test status:** 2026-12-17 run: teams_brought_to_front = false, 74 chats parsed in 1.86 s, briefing 0/18/32. Open: user to confirm briefing_live.txt reads correctly; unread detection still 0 (needs a known unread chat); minimised not tested
- **Files:** phase0/check_6b_live_reader.py, phase0/run_reader_test.bat
- **Acceptance criteria:** teams_brought_to_front = false; chats parsed; briefing_live.txt readable

### T-020 · AI cold start: warm the model and keep it loaded
- **Epic / feature:** AI (local)
- **Requirements:** REQ-008
- **Priority:** P1
- **Depends on:** T-008
- **Status:** CODE COMPLETE (parked for v2, D-012)
- **Done so far:** app/ai.py now uses the check_7b prompt (system message + JSON data + JSON schema, /api/chat), `keep_alive` 60m, `warm_up()`, and batches of 5 that keep earlier results if a later batch fails. 52/52 unit tests pass. Live: cold model load 3.2 s with warm-up; but a 10-chat summary still takes ~31 s and batching causes mix-ups (see T-008)
- **Approach:** send Ollama `keep_alive` with each request and a tiny warm-up call at app start, so the first real batch does not pay the ~18 s model load. Side effect: ~2–3 GB RAM held while loaded (32 GB available)
- **Files:** app/src/kizuki/ai.py, app/tests/test_core.py
- **Acceptance criteria:** first batch after warm-up ≤ 30 s on the user's PC; unit test covers the keep_alive field

### T-021 · v1 rules-only pipeline (no AI call, no "AI off" warning)
- **Epic / feature:** Briefing
- **Requirements:** REQ-001, REQ-007 (D-012)
- **Priority:** P0
- **Depends on:** T-016
- **Status:** VERIFIED
- **Test status:** test_pipeline_rules_only_v1_has_no_ai_note passes; 53/53 (2026-12-17, user's PC)
- **Files:** app/src/kizuki/pipeline.py, app/tests/test_core.py
- **Acceptance criteria:** with engine=None no AI request is made, the briefing shows raw previews and no AI warning, and the scan is logged as rules-only

## Phase D · Design (D-013)

Canvas: claude.ai artifact "Kizuki – Teams Briefing Agent screens" (owner-only). Screens follow Plan v3 → Screens, adjusted for D-010 (scan = reading the chat list, no capture/OCR) and D-012 (raw previews, no AI summaries).

### T-022 · Brand and icons: logo, app icon set, 3 tray states, colour and type sheet
- **Requirements:** Plan v3 Brand
- **Priority:** P1
- **Status:** DONE
- **Test status:** approved by user 2026-12-17 (Windows 11 style, D-014)
- **Acceptance criteria:** user approves the brand sheet

### T-023 · Screen 3: Briefing (home)
- **Requirements:** REQ-007, REQ-011
- **Priority:** P1
- **Depends on:** T-022
- **Status:** DONE
- **Test status:** approved by user 2026-12-17 (second version, D-014)
- **Acceptance criteria:** user approves; shows Now/Today/FYI, raw previews, reason tags, "+N unread not seen", Brief me, Copy as text, Mark as handled

### T-025 · Screen 4: Item detail (side panel)
- **Requirements:** REQ-007
- **Priority:** P1
- **Depends on:** T-023
- **Status:** DONE
- **Test status:** approved by user 2026-12-17
- **Acceptance criteria:** user approves; shows latest message, unseen-unread note, score breakdown from the real rule points (rules.py), approx. frequency, correct priority (suggests a rule change), VIP / ignore, mark handled, raw chat-list text

### T-026 · Screen 5: People & channels
- **Requirements:** REQ-007
- **Priority:** P1
- **Depends on:** T-025
- **Status:** DONE
- **Test status:** approved by user 2026-12-17
- **Acceptance criteria:** user approves; approx. counts per person and per chat/channel (7 days / today), VIP, ignore, urgent and request keywords, rule points and thresholds as in rules.py, test rules on recent items

### T-027 · Decide default urgent keywords (e.g. add 今すぐ, 大至急, 至急対応)
- **Requirements:** REQ-007
- **Priority:** P2
- **Status:** DONE (user: yes, 2026-12-17)
- **Test status:** test_imasugu_is_urgent_by_default_t027 passes; 123/123
- **Note:** found while designing T-026: rules.py urgent defaults are 至急, 急ぎ, urgent, asap; 今すぐ is not included, so "今すぐ…？" in a 1:1 scores 35 (Today)

### T-028 · Scan overlay and error states
- **Requirements:** REQ-011
- **Priority:** P1
- **Depends on:** T-026
- **Status:** DONE
- **Test status:** approved by user 2026-12-17
- **Acceptance criteria:** user approves; overlay steps for direct reading (found Teams → reading chat list → sorting) with Cancel; states: Teams not open, signed out, chat list not showing, previews off, Teams changed (layout), blocked by security software, nothing new (states what was read). AI and OCR states dropped (D-010, D-012)

### T-029 · Screens 6 and 2: Settings and tray menu
- **Requirements:** REQ-009, REQ-004
- **Priority:** P1
- **Depends on:** T-028
- **Status:** DONE
- **Test status:** approved by user 2026-12-17 (hotkey Ctrl+Alt+K still a proposal)
- **Acceptance criteria:** user approves. Settings: hotkey (proposed Ctrl+Alt+K), theme, language, @mention names, Pause, Teams check (replaces "Re-calibrate", D-010), retention days, data folder, Clear all data. Tray: Now count, last scan, Brief me, Open, Pause, Settings, Quit

### T-031 · Probe: can Kizuki locate a Teams row on screen?
- **Requirements:** REQ-012
- **Priority:** P1
- **Status:** VERIFIED
- **Test status:** check 6h 2026-12-17: rows 351×70 px; 3 of 72 rendered rows in Teams' visible area; Teams not brought to front
- **Acceptance criteria:** read-only check reads each rendered row's bounding rectangle and IsOffscreen; on-screen rows have sensible rectangles inside the Teams window; Teams not brought to front

### T-032 · Design: Ask panel and on-screen highlight
- **Requirements:** REQ-012
- **Priority:** P1
- **Depends on:** T-031
- **Status:** DONE
- **Test status:** approved by user 2026-12-17
- **Acceptance criteria:** user approves the Ask panel (question box, answers, "Show in Teams"), the highlight over a Teams row, and the off-screen case

### T-033 · Warn when the top of a chat-list section isn't rendered
- **Requirements:** REQ-011, D-015
- **Priority:** P1
- **Status:** VERIFIED
- **Test status:** 4 unit tests (header missing, Chats collapsed, partial "never Nothing new", English headers); live 10/10 coverage_ok
- **Acceptance criteria:** if a section header (お気に入り, チャット, custom) or its first rows aren't in the rendered rows, the briefing says "Kizuki can't see the top of your chat list; scroll it to the top in Teams" and never shows "Nothing new"; unit tests on recorded row structures

### T-034 · B1 Reader service: scan(), states, command-line briefing
- **Requirements:** REQ-001, REQ-002, REQ-010, REQ-011
- **Priority:** P0
- **Depends on:** T-021, T-033
- **Status:** VERIFIED (error states by unit tests; live error states not provoked)
- **Files:** app/src/kizuki/scan.py, app/src/kizuki/__main__.py, app/tests/test_scan.py, phase0/check_b1_ten_scans.py
- **Test status:** 68/68 unit tests; B1 gate 10 live scans 2026-12-17: all ok, unread stable (2), Teams never activated, minimised state unchanged, 1.25–2.16 s
- **Acceptance criteria:** scan() returns items, coverage and one of 7 states; `python -m kizuki brief` prints the briefing (`--counts-only` for testing); never a false "Nothing new"; 10 live scans without disturbing Teams

### T-035 · B3 question matcher and `kizuki ask`
- **Requirements:** REQ-012
- **Priority:** P1
- **Depends on:** T-034
- **Status:** TESTING
- **Files:** app/src/kizuki/ask.py, app/src/kizuki/__main__.py, app/tests/test_ask.py
- **Test status:** 24 unit tests (11 question shapes JP/EN; names, keywords, needs me, urgent, unread, today; from-me; hostile text; partial coverage). Live counts-only: needs me 7 (= briefing), unread 6, today 13, 1.8–3.7 s (one cold run 31 s, RISK-018)
- **Acceptance criteria:** ≥18 of 20 sample questions answered right **on the user's real chats** (user judges; Claude can't see names); answer ≤3 s from the latest scan

### T-036 · B2 slice 1: window shell, Briefing on live scan, overlay, states, tray, hotkey
- **Requirements:** REQ-011, REQ-004 (no network added)
- **Priority:** P0
- **Depends on:** T-034
- **Status:** TESTING
- **Files:** app/src/kizuki/ui/ (theme, worker, hotkey, views, app), `python -m kizuki app [--demo]`, phase0/check_b2_live_app.py
- **Test status:** demo screenshot checked (made-up data only). Live: 2 Brief me runs through the real window, ok, 23 chats, Teams stayed minimised and never in front, tray works. Hotkey Ctrl+Alt+B (D-019) registered, one synthetic press received. 92/92 unit tests
- **Acceptance criteria:** full Brief me flow from the hotkey and the tray on the work PC; user sees their real briefing and confirms it matches the approved screen
- **Next slices:** Item detail, People & channels, Settings, error-state live checks with the user

### T-037 · B2 slice 2: Item detail
- **Requirements:** REQ-007, REQ-009
- **Priority:** P1
- **Depends on:** T-036
- **Status:** TESTING
- **Files:** app/src/kizuki/ui/detail.py, prefs.py, models.py (Ranking.parts, Item.raw_text), rules.py, tests/test_detail_support.py
- **Test status:** 5 unit tests (points add up to score, raw text kept, VIP/ignore saved and encrypted, handled). Demo screenshot matches approved screen 4. Live window: 2 scans ok, Teams state unchanged (was already in front, user using it)
- **Acceptance criteria:** clicking a card shows why it was ranked (points per rule and score), how often, unseen note, raw text; Mark as handled, VIP, ignore and priority correction are saved (encrypted) and apply from the next scan; user checks on real data

### T-038 · B2 slice 3: People & channels
- **Requirements:** REQ-008, REQ-009
- **Priority:** P1
- **Depends on:** T-037
- **Status:** TESTING
- **Files:** app/src/kizuki/people.py, prefs.py (keyword lists, points), store.recent_items, ui/people_view.py; tests/test_people.py, tests/test_ui_people.py
- **Test status:** 6 tests (lists from defaults, points validated, recent items, rule test counts and moves, who-messages-you ranking, page buttons save). Demo screenshot matches approved screen 5 (made-up history)
- **Acceptance criteria:** user sees who messages them most (approx.), edits VIP/ignore/keyword lists and points, runs "Test on recent items" without changing anything; changes apply from the next scan; user checks on real data

### T-039 · B2 slice 4: Settings
- **Requirements:** REQ-004, REQ-011, REQ-013 (retention / clear data)
- **Priority:** P1
- **Depends on:** T-038
- **Status:** TESTING
- **Files:** app/src/kizuki/ui/settings_view.py, ui/hotkey.py (parse, set_combo), prefs.py (retention, pause), ui/worker.py (store closed after each scan, retention applied); tests/test_settings_support.py, tests/test_ui_people.py
- **Test status:** 6 new tests. Live on the work PC: hotkey changed to Ctrl+Shift+Space and back, Ctrl+Alt+K refused with the old key kept, pause unregisters and resume re-registers. Demo screenshot matches screen 6 (Theme and App language out of v1, D-020)
- **Acceptance criteria:** hotkey changeable and saved; @mention names, pause, retention saved; Clear all data asks first and deletes the database; Teams check shows the last scan state
- **Out of v1 (D-020):** Theme and App language from the approved design

### T-040 · B3: Ask and point in the app
- **Requirements:** REQ-012
- **Priority:** P1
- **Depends on:** T-035, T-036
- **Status:** TESTING
- **Files:** app/src/kizuki/point.py, ui/ask_view.py, ui/highlight.py, ui/worker.py (locate on the scan thread), ui/app.py (Ask box in the command bar); tests/test_point.py; phase0/check_b3_point.py
- **Test status:** 5 point tests (visible by exact text, fallback by chat name, rows above/below, not found, honest messages). Demo screenshot of the answer panel. Live (counts only): 23/23 chats located (6 visible, 3 above, 14 below), Teams front/minimised state unchanged. Highlight not yet seen by the user on real Teams
- **Acceptance criteria:** ≥18 of 20 real questions answered right (user); Show in Teams draws a click-through box on the right row, or says honestly where it is; Teams never clicked, focused, scrolled or raised
- **Differs from design:** Ask is a box in Kizuki's command bar (the hotkey stays Brief me); Esc hides the highlight only while Kizuki has focus (a global Esc would take Esc away from other apps)

### T-041 · B4: First-run setup, no-network check, launcher
- **Requirements:** REQ-004, REQ-011
- **Priority:** P1
- **Depends on:** T-036
- **Status:** TESTING
- **Files:** app/src/kizuki/scan.py (setup_checks, teams_language), ui/first_run.py, ui/app.py (shown until finished; failures reach it), Kizuki.cmd; tests/test_setup.py, tests/test_no_network.py
- **Test status:** 4 setup tests, 4 no-network tests (only ai.py may import network code; AI refuses non-local hosts). Demo screenshot matches screen 1 (5 of 5 checks)
- **Acceptance criteria:** first launch shows the checks from one read-only scan, Finish only when all pass, names saved; user runs it on the work PC
- **Install (D-021):** Setup.cmd ran on this PC: app\.venv created, 7 packages from wheels\ offline; demo ran in it. Not tried on a clean PC
- **Open:** exact Teams steps for turning previews back on (needs the user's Teams)

### T-043 · Visual and wording polish of every screen
- **Requirements:** REQ-011 (usable UI); D-014 (Windows 11 / Teams-like)
- **Priority:** P1
- **Depends on:** T-036 to T-041 (screens built)
- **Status:** DONE
- **Approach:** one style sheet in theme.py (Fluent type ramp 12/14/16/20, one button height and radius, thin scrollbars, styled inputs), nav rail with Windows icon-font icons, priority shown as a coloured left edge on each card, plain-word reason chips (rules keep their own wording), shorter Ask headline, People/Settings/First-run text rewritten without system terms or middle-dot strings
- **Test status:** 125 unit tests pass; demo screenshots of all 5 screens reviewed before and after; approved by the user 2026-12-18 ("Looks good")
- **Acceptance criteria:** user approves the look and wording of Briefing, Item detail, Ask answer, People, Settings and First-run

### T-042 · v1.1: Dark theme and 日本語 interface
- **Requirements:** — (out of v1, D-020)
- **Priority:** P3
- **Depends on:** v1 release
- **Status:** BACKLOG
- **Acceptance criteria:** Theme System/Light/Dark and App language English/日本語 in Settings, as in the approved screen 6

### T-030 · Screen 1: First-run setup
- **Requirements:** REQ-011
- **Priority:** P1
- **Depends on:** T-029
- **Status:** DONE
- **Test status:** approved by user 2026-12-17 (one placeholder: Teams preview steps, Phase 0 check 4)
- **Acceptance criteria:** user approves; promises (chat list only, never opens a chat, stays on this PC); checks: Teams running, signed in, chat list readable, Teams language, message previews (with fix steps), @mention names; Check again; Finish only when checks pass. OCR and AI checks dropped (D-010, D-012). Open placeholder: exact Teams steps for previews (Phase 0 check 4)

### T-024 · Remaining screens in design order: scan overlay + error states · Settings + tray · First-run setup
- **Priority:** P1
- **Depends on:** T-023 approved
- **Status:** DONE (split into T-025, T-026, T-028, T-029, T-030, all approved 2026-12-17)

