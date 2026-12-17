# Master Plan

Approved scope: Plan v3 (Claude Doc "Kizuki – Teams Briefing Agent: Plan v3"), 16 Dec 2026. v1 = 6 screens, local-only, Teams only. Outlook = v2.

| Phase | Deliverable | Gate | Sessions | Status |
| --- | --- | --- | --- | --- |
| 0 Feasibility | Phase 0 checks 0–8 run on the work PC, RESULTS.md filled | Stop/go: REQ-001 and REQ-002 pass | 2 | IN PROGRESS |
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
