# Project Status

As of: 2026-12-17 · Updated by: Claude

## Summary

| Measure | Value |
| --- | --- |
| Verified completion | 41% (11 of 27 v1 tasks VERIFIED or DONE). Excluded: T-008 and T-020 (v2), T-024 (umbrella, split into T-025–T-030) |
| Implemented, not yet verified | 16 tasks: T-002–T-006 Phase 0 checks not run; T-010–T-019 TESTING (53/53 unit tests pass on the user's PC) |
| Current phase | Between phases: Phase D PASS; build (Phase 1+) blocked on the Phase 0 open items |
| Phase gate status | Phase 0: CONDITIONAL PASS (Design only, D-013). Phase D: PASS (all 7 screens approved) |
| Open bugs (critical / high / other) | 0 / 0 / 0 (BUG-006 high, fixed and verified) |
| Last test run | 2026-12-17: 6i Teams minimised PASS (27 items, 0.7–0.9 s); after scroll tests both chats stayed unread (user); REQ-001 PASS for direct reading (chat stayed unread after 5 reads); BUG-006 fixed, unread chat now detected; 54/54 tests; checks 6b PASS (partial), 7b cache-assisted; live AI FAIL vs REQ-008 (moved to v2); 53/53 unit tests PASS |

## Completed (verified / done)

- T-001 system check, T-007 UI Automation probe, T-009 encrypted storage, T-021 rules-only pipeline
- Phase D design (D-014 Windows 11 style): T-022 brand and icons, T-023 Briefing, T-025 Item detail, T-026 People & channels, T-028 overlay and error states, T-029 Settings and tray, T-030 First-run setup. Canvas: claude.ai artifact "Kizuki – Teams Briefing Agent screens"

## In progress

| Task | Status | Note |
| --- | --- | --- |
| T-002 to T-006 | CODE COMPLETE | Phase 0 manual checks; need the user and Teams |
| T-010 to T-019 | TESTING | Core modules and reader; unit tests pass; live reader partial |

## Blocked

| Task | Blocked by | Action needed |
| --- | --- | --- |
| Phase 1+ (build) | Phase 0 open items: rendered-rows coverage (D-015), checks 1–2, briefing review | User |
| T-002 case D | A colleague must send a message to a chat left open in Teams | User arranges this |

## Top risks

See RISK_REGISTER.md: RISK-001 (focus marks an open chat read), RISK-003 (security software), RISK-014 (unread state may not be in the chat-list text), RISK-015 (local AI mixes up chats; v2).

## Decisions needed

- T-027: add 今すぐ (and others) to the default urgent keywords?
- Hotkey: Ctrl+Alt+K is a proposal (T-029)

## Next recommended actions

1. User reviews phase0/output/briefing_live.txt (T-019)
2. Manual checks 1 (cases A–F) and 2 (idle hook), check 4 (Teams preview setting steps for First-run)
3. Check that chats with new messages are always in the rendered rows (D-015)
4. Record the full Phase 0 gate; if PASS, start Phase 1 build (app shell in PySide6 from the approved screens)
