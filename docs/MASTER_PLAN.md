# Master Plan

Approved scope: Plan v3 (Claude Doc "Kizuki – Teams Briefing Agent: Plan v3"), 16 Dec 2026. v1 = 6 screens, local-only, Teams only. Outlook = v2.

| Phase | Deliverable | Gate | Sessions | Status |
| --- | --- | --- | --- | --- |
| 0 Feasibility | Phase 0 checks run on the work PC, RESULTS.md filled | Stop/go: REQ-001 and REQ-002 pass | 2 | **CONDITIONAL PASS** |
| D Design | Brand, icons, 6 screens | User approves every screen | 1 | **PASS** |
| 1 Capture | Capture module | 10 live scans, no chat read | 2–3 | Not started |
| 2 Read | OCR + parser + new detection | OCR and new-detection tests | 2 | Not started |
| 3 Sort | Rules, VIP/ignore, frequency | Rules test | 1–2 | Not started |
| 4 Summarise | **Moved to v2 (D-012).** v1 shows raw previews | — | — | Deferred |
| 5 App | PySide6 screens, tray, hotkey | Full Brief me flow | 3–4 | Not started |
| 6 Polish | Settings, encrypted store, installer | Clean install; leak and clean-up tests | 1–2 | Not started |

## Phase gate decisions

| Phase | Decision | Date | Notes |
| --- | --- | --- | --- |
| 0 | **CONDITIONAL PASS — Design only** | 2026-12-17 | Approved by user (D-013). Passed: storage (8), direct reading works in background without focus (6, 6b). Open, must pass before any build phase (1–6): REQ-001 unread counts unchanged by a scan, unread detection (RISK-014), Teams minimised, manual checks 1–2, user review of briefing_live.txt |
| D | **PASS** | 2026-12-17 | All 7 screens approved by user (brand, Briefing, Item detail, People & channels, overlay + states, Settings + tray, First-run). Style D-014. One open placeholder: Teams preview steps (Phase 0 check 4) |
| D (addendum) | **PASS** | 2026-12-17 | Screen 8 "Ask and point" approved (D-016, REQ-012) |
| 0 (full) | **CONDITIONAL PASS** | 2026-12-17 | Stop/go met for direct reading. REQ-001 PASS: unread chat stayed unread after 5 scans, plus 6g/6i. REQ-002 PASS by design: the reader only reads UI Automation properties and sends no input (D-010). Also passed: minimised Teams (6i), unread detection after BUG-006, security software (T-004), user briefing review (T-019), new-message coverage (6j: every section's top rendered; Chats top 20, unread at rows 1 and 8). Retired: checks 1, 2, 4, 5 (D-017). **Conditions:** (a) coverage depends on Teams' list scroll position, so the app must detect when a section's top isn't rendered and say so (T-033); (b) REQ-003, REQ-005 (Activity feed) and REQ-006 (OCR) need re-scoping for direct reading; (c) REQ-004 network watch to run in Phase 6; (d) First-run preview steps placeholder; (e) T-027 urgent keywords. Phases 1–3 were written for screenshots and need re-planning before the build starts |

## Proposed re-plan of build phases (2026-12-17) · AWAITING USER APPROVAL

Phases 1–3 above were written for shortcuts, screenshots and OCR. Direct reading (D-010) and rules-only v1 (D-012) replaced those, and reader, parser, rules, briefing and storage already exist in `app/` (54 tests). Proposed replacement:

| Phase | Deliverables | Gate (acceptance) | Est. days |
| --- | --- | --- | --- |
| B1 Reader service | `scan()` returns items + coverage + state; detects the 7 error states (Teams not open, signed out, chat list not showing, previews off, layout changed, blocked, nothing new); T-033 coverage warning; pipeline wired to the live reader; `python -m kizuki brief` prints a briefing | Unit tests on recorded row shapes; 10 live scans: unread unchanged, Teams never activated, each reachable error state shown | 1–2 |
| B2 App shell | **Prereq: PySide6 installed (RISK-017).** Main window (Briefing, Item detail, People & channels, Settings), tray menu, global hotkey (Windows RegisterHotKey, no extra library), scan overlay, error states, as approved in Phase D | Full Brief me flow on the work PC from the hotkey and the tray | 2–3 |
| B3 Ask and point | Question matcher (names, keywords, unread, urgent, today, "needs me"); click-through, no-activate, always-on-top highlight window over the row's rectangle; off-screen and Teams-hidden messages | ≥18 of 20 sample questions answered right; highlight on the right row; Teams never activated | 2 |
| B4 Polish & release | First-run checks; encrypted store and 30-day clean-up wired in; network watch (REQ-004); packaging and install/uninstall; RELEASE_CHECKLIST | Clean install on the work PC; leak and clean-up tests; no traffic except 127.0.0.1 | 1–2 |

**Requirement changes proposed with it**
- REQ-003 (idle detection ignores injected input): retire. Kizuki injects no input.
- REQ-005 (Activity feed, Chat list, Channels): v1 = chat list including team badge counts. Activity feed and channel posts move to v2, because reading them needs navigation in Teams.
- REQ-006 (OCR): retire. No OCR in v1.
- REQ-010 (speed): rules-only briefing ≤5 s (measured 0.7–3.7 s).
- New RISK-017: PySide6 has no offline wheel and pip is blocked on the office network.
