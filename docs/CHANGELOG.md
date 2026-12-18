# Changelog

## 2026-12-16
- Project created from Plan v3
- Phase 0 test kit written: check_0 to check_8, kizuki_input.py, config.json, README, RESULTS template
- Project records created in docs/
- Next task: T-001 (system check) on the user's PC

## 2026-12-17
- Core modules added in app/src/kizuki: models, timeparse, parser, frequency, rules, ai, store, briefing, pipeline
- 38 unit tests (app/tests/test_core.py), all passing on Linux
- BUG-001 fixed (time parsing)
- D-009: core built in parallel with Phase 0 (user decision)
- RISK-010 logged: PC-monitoring software on the work PC
- Next task: user runs phase0/run_phase0_auto.bat; then run the unit tests on Windows

## 2026-12-17 (Phase 0 automatic run)
- Checks 0, 6, 8 PASS; check 7 FAIL (AI quality); core tests 38/38 PASS on Windows
- Offline wheels added (pypi.org blocked); BUG-002, BUG-003 fixed; BUG-004 logged
- Added check_7b_ai_prompt.py and run_ai_test.bat
- Finding: UI Automation exposes chat-list text directly (proposal D-010 pending user approval)

## 2026-12-17 (D-010 direct reading)
- D-010 approved: UI Automation is the main reading method, OCR the backup
- app/src/kizuki/teams_reader.py added; Item.from_me added (your own last message is never new)
- BUG-005 fixed (muted label and team badge order)
- 48/48 unit tests pass
- Added phase0/check_6b_live_reader.py and run_reader_test.bat
- Git repo set up: github.com/TW-10517/Kizuki (main)
- Check 7b run looked like a PASS for qwen2.5:3b (D-011); live T-020 runs then showed cache-assisted timing and chat mix-ups, so T-008 is back to NEEDS REVIEW
- app/ai.py: verified prompt ported from check_7b, keep_alive + warm_up, batches of 5 (52/52 tests)
- Check 6b run: live reading works with Teams in the background; unread detection unproven
- D-012: v1 is rules-only; AI summaries (REQ-008, T-008) moved to v2. Pipeline skips AI when no engine is set (T-021, 53/53 tests)
- Next task: user reviews briefing_live.txt and runs manual checks 1–2
- D-013: Phase 0 CONDITIONAL PASS for Design only. Phase D started: brand sheet (T-022) and Briefing screen (T-023) drawn, waiting for approval
- D-014: design restyled to a familiar Windows 11 look; brand sheet and Briefing redrawn
- Phase D PASS: all 7 screens approved (T-022–T-030). Next: prove REQ-001, then the full Phase 0 gate before Phase 1 build
- REQ-001 PASS for direct reading: an unread chat stayed unread after 5 scans (user confirmed). Teams exposes no per-chat unread state; v1 detects new messages by preview change
- BUG-006 fixed: unread chats ("未読メッセージ" before the type) were dropped; now detected live. Found the chat list is virtualised (RISK-016)
- D-015: scrolling the chat list brings Teams to the front (check 6g), so v1 reads rendered rows only
- D-016: added "Ask and point" (Skydive-style, no clicking or typing in Teams), REQ-012; check 6h passed; Ask screen drawn (T-032)
- Check 6i PASS: chat list reads the same with Teams minimised; Teams stays minimised
- D-017: retired screenshot-era checks 1, 2, 4, 5 (T-002, T-003, T-005, T-006 REJECTED)
- Phase 0 gate CONDITIONAL PASS: REQ-001/002 met for direct reading; T-004, T-019 verified; coverage check 6j; T-033 added
- D-018 re-plan approved. B1 Reader service built (scan.py, `python -m kizuki brief`), T-033 coverage warning; B1 gate PASS (10 live scans)
- B3 question matcher (ask.py) and `python -m kizuki ask`; BUG-007 fixed (from-me chats under "needs me"); RISK-018 logged
- PySide6 installed offline (RISK-017 closed). B2 slice 1: desktop window, Briefing on live scan, overlay, states, tray, hotkey; BUG-008 fixed; RISK-019 hotkey taken
- D-019: hotkey Ctrl+Alt+B (Ctrl+Alt+K taken); designs updated
- B2 slice 2: Item detail (why ranked with points, how often, wrong priority, VIP/ignore/handled saved encrypted, raw text)
- B2 slice 3: People & channels (who messages you, VIP/ignore/keyword lists, editable points, rule test); demo uses a temp database with made-up history
- B2 slice 4: Settings (changeable hotkey, @mention names, pause, Teams check, retention, open folder, Clear all data); BUG-009 fixed
- B3: Ask box and answer panel in the app; Show in Teams locates the row read-only and draws a click-through highlight, or says where it is
- B4: First-run setup on first launch, static no-network test, Kizuki.cmd launcher
- D-020: dark theme and 日本語 interface out of v1 (backlog T-042)
- D-021: v1 ships as a folder; Setup.cmd (offline install into app\.venv), Kizuki.cmd prefers app\.venv
- D-022: 今すぐ added to default urgent keywords (T-027 done)
- docs: USER_GUIDE.md, rollback and recovery steps in RELEASE_CHECKLIST.md, README brought up to date (no more Activity feed / Phase 0 wording)
- BUG-010 closed (user minimised Teams); BUG-011 fixed: Show in Teams moves Kizuki's own window aside; RISK-020 logged

## 2026-12-18
- T-043 design polish: one style sheet (Fluent type ramp, 32 px buttons, thin scrollbars, styled inputs), rail icons, coloured priority edge on cards, plain-word reason chips, shorter Ask headline (no run-on list), clearer People, Settings and First-run text
- Tests: 125 passed (adds answer headline and reason wording tests)
- Next task: user reviews the new look on their PC, then the acceptance checks T-036 to T-041
- T-043 approved by the user (DONE)
- RISK-020: exit watchdog (exitguard.py) logs thread stacks to exit-hang.log and ends the process if Quit takes over 20 s; main-window store closed on shutdown. 127 tests pass
