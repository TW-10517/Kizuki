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
