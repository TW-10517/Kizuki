# Project Status

As of: 2026-12-17 · Updated by: Claude

## Summary

| Measure | Value |
| --- | --- |
| Verified completion | 15% (3 of 20 tasks VERIFIED) |
| Implemented, not yet verified | 17 tasks (9 Phase 0 scripts not run; 8 core modules with passing unit tests) |
| Current phase | Phase 0, feasibility stop/go (core modules built in parallel, D-009) |
| Phase gate status | Not reviewed: waiting for the Phase 0 run |
| Open bugs (critical / high / other) | 0 / 0 / 0 |
| Last test run | 2026-12-17: checks 6b PASS (partial), 7b cache-assisted; live AI runs FAIL vs REQ-008; 52/52 unit tests PASS |

## Completed (verified)

- None yet

## In progress

| Task | Status | Note |
| --- | --- | --- |
| T-001 to T-009 | CODE COMPLETE | Written, not run. Need Windows + Teams |
| T-010 to T-017 | TESTING | Unit tests pass on Linux; run on Windows next |

## Blocked

| Task | Blocked by | Action needed |
| --- | --- | --- |
| T-002 case D | A colleague must send a message to a chat left open in Teams | User arranges this |

## Top risks

See RISK_REGISTER.md: RISK-001 (focus marks an open chat read), RISK-003 (security software), RISK-010 (PC-monitoring software on the work PC).

## Decisions needed

- **T-008 / REQ-008 AI summaries:** qwen2.5:3b mixes up chats and changes details (RISK-015). User to choose: rules-only v1, guarded AI, or a better local model

## Next recommended actions

1. User decides the AI direction (above)
2. User reads phase0/output/briefing_live.txt and confirms it is correct (T-019)
3. Prove unread detection: leave one chat unread, run phase0/run_reader_test.bat (RISK-014)
4. Manual checks 1 (capture A–F) and 2 (idle hook); then the Phase 0 gate in MASTER_PLAN.md
