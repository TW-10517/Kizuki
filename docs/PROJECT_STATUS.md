# Project Status

As of: 2026-12-17 · Updated by: Claude

## Summary

| Measure | Value |
| --- | --- |
| Verified completion | 59% (17 of 29 v1 tasks VERIFIED or DONE). Excluded: T-008, T-020 (v2); T-024 (umbrella); T-002, T-003, T-005, T-006 (retired, D-017) |
| Implemented, not yet verified | 11 tasks: T-010–T-018 TESTING (core modules); T-035 TESTING (question matcher, needs the user's 20-question check); 92/92 unit tests |
| Current phase | B2 App shell in progress (slice 1 of 4: shell, Briefing, overlay, states, tray, hotkey) |
| Phase gate status | Phase 0: CONDITIONAL PASS (full, 2026-12-17). Phase D: PASS (all 7 screens approved) |
| Open bugs (critical / high / other) | 0 / 0 / 0 (BUG-006 high, fixed and verified) |
| Last test run | 2026-12-17: 6i Teams minimised PASS (27 items, 0.7–0.9 s); after scroll tests both chats stayed unread (user); REQ-001 PASS for direct reading (chat stayed unread after 5 reads); BUG-006 fixed, unread chat now detected; 54/54 tests; checks 6b PASS (partial), 7b cache-assisted; live AI FAIL vs REQ-008 (moved to v2); 53/53 unit tests PASS |

## Completed (verified / done)

- T-001 system check, T-007 UI Automation probe, T-009 encrypted storage, T-021 rules-only pipeline
- Phase D design (D-014 Windows 11 style): T-022 brand and icons, T-023 Briefing, T-025 Item detail, T-026 People & channels, T-028 overlay and error states, T-029 Settings and tray, T-030 First-run setup. Canvas: claude.ai artifact "Kizuki – Teams Briefing Agent screens"

## In progress

| Task | Status | Note |
| --- | --- | --- |
| T-010 to T-019 | TESTING | Core modules and reader; unit tests pass; live reader partial |

## Blocked

| Task | Blocked by | Action needed |
| --- | --- | --- |
| Hotkey | Ctrl+Alt+K taken by another app (RISK-019) | User: pick Ctrl+Alt+B or another free key |

## Top risks

See RISK_REGISTER.md: RISK-001 (focus marks an open chat read), RISK-003 (security software), RISK-014 (unread state may not be in the chat-list text), RISK-015 (local AI mixes up chats; v2).

## Decisions needed

- T-027: add 今すぐ (and others) to the default urgent keywords?
- Hotkey: Ctrl+Alt+K is a proposal (T-029)

## Next recommended actions

1. User: pick the hotkey (RISK-019) and try `python -m kizuki app` on the real briefing
2. B2 slices 2–4: Item detail, People & channels, Settings
3. Decision: T-027 urgent keywords
4. User: try `python -m kizuki ask` with ~20 real questions and say how many were right (T-035)
