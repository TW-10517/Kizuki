# Decision Log

| ID | Date | Decision | Why | By |
| --- | --- | --- | --- | --- |
| D-001 | 2026-12-16 | Standalone Windows app; no API keys, connectors or IT approval | User requirement | User |
| D-002 | 2026-12-16 | Read only Activity, Chat list and Channels list; never open a chat | Opening marks chats read | User |
| D-003 | 2026-12-16 | Screenshots + Windows OCR as the main method; UI Automation probed as backup | Works without permissions; muted chats send no notifications | User |
| D-004 | 2026-12-16 | Local AI only (Ollama on 127.0.0.1); online GPU removed | Data must not leave the PC | User (v2) |
| D-005 | 2026-12-16 | Rules decide priority; AI only summarises Now/Today in one batched call | Speed and resistance to hidden instructions | Review (v3) |
| D-006 | 2026-12-16 | Idle detection with low-level hooks ignoring injected input, not GetLastInputInfo | GetLastInputInfo counts Kizuki's own keys | Review (v3) |
| D-007 | 2026-12-16 | SQLCipher with DPAPI-protected key; fallback DPAPI-encrypted fields | Packaging risk of SQLCipher on Windows | Review (v3) |
| D-008 | 2026-12-16 | Phase 0 stop/go gate before any design or build | Core rule must be proven first | User (v2) |
| D-009 | 2026-12-17 | Build core modules (rules, parser, store, AI, briefing) before the Phase 0 gate | User asked to start development in parallel. Capture, OCR wiring and UI stay behind the gate. If Phase 0 fails, these modules may be unused | User |
| D-010 | 2026-12-17 | Direct reading through Windows UI Automation is the main method; screenshots + OCR become the backup | Check 6 read 64 chat-list items with exact text while Teams stayed in the background: no OCR errors, no screenshots, no focus, likely no keystrokes. Reads ONLY chat-list TreeItems (the open chat's messages are also exposed, so everything else is ignored) | User (approved 2026-12-17) |
| D-011 | 2026-12-17 | Local AI model: qwen2.5:3b with the hardened prompt + JSON schema (check_7b) | Warm 18.1 s, 10/10 correct, resists hostile text. qwen2.5:7b too slow (76 s) and unreliable. Newer models cannot be downloaded on the office network | Claude (from test results). **Revised same day:** live T-020 runs showed the 7b pass was cache-assisted; 3b mixes up chats in batches. Superseded by D-012 |
| D-012 | 2026-12-17 | v1 ships rules-only: no AI summaries; the briefing shows each chat's real preview. AI summaries (REQ-008) move to v2 | qwen2.5:3b credits messages to the wrong chat and changes details (RISK-015); 7b too slow; better models cannot be downloaded; cloud AI breaks the 127.0.0.1-only rule. The AI code stays in app/ai.py, unused, for v2 | User (2026-12-17) |
| D-013 | 2026-12-17 | Phase 0 gate: CONDITIONAL PASS for the Design phase only; build phases wait for REQ-001 proof | Design touches no Teams and no app code, so it carries little risk; REQ-001 is still the stop/go risk. Screens follow Plan v3, adjusted for D-010 (no capture/OCR steps) and D-012 (raw previews, no AI) | User (2026-12-17) |
| D-014 | 2026-12-17 | Visual style: familiar Windows 11 look (light grey ground, white panels, Windows-blue accent #0F6CBD, initials avatars, top command bar, left rail, Segoe UI + Noto Sans JP). Replaces Plan v3's navy dark mode | User disliked the first (navy) design and chose "Teams-like familiar". Generic Windows style, no Teams branding, so Kizuki never looks like Teams itself | User (2026-12-17) |

## D-015 · Do not scroll the Teams chat list (2026-12-17)
- **Context:** the chat list is virtualised (RISK-016); only rows near the scroll position are exposed.
- **Tested:** UI Automation ScrollPattern (check 6g). It reads 71–72 of ~74 chats, but in two controlled runs it brought Teams to the front.
- **Decision:** v1 never scrolls the list. It reads only rendered rows. The briefing and the "Nothing new" state say how many chats were read, so a partial read is never shown as complete (REQ-011).
- **Consequence:** chats far down the list can be missed. Chats with new messages move to the top of their section, which is usually rendered, but this is not guaranteed.
- **Approved by:** user chose to test scrolling; result applied per D-010.

## D-016 · Add "Ask and point", modelled on OpenAI Skydive (2026-12-17)
- **Context:** the user wants Kizuki's Teams feature to work like Skydive (OpenAI, 2026-12-14): an on-demand assistant you ask in text or voice that answers and draws annotations on screen. Skydive itself also clicks and types in apps and streams the screen to the cloud.
- **Decision (user chose "Ask and point"):** keep the on-demand ask/answer and on-screen highlight. Drop the parts that break D-010 and the hard rules: no clicking, typing or opening chats in Teams, no screen streaming, no cloud AI.
- **How:** answers come from the rules engine over the chat-list items (D-012, no AI in v1). The highlight is a transparent, click-through, always-on-top Kizuki window placed over the row's UI Automation bounding rectangle. Teams is never touched.
- **Voice:** text first. Offline Windows speech input is a later option, to be checked separately (must not use a cloud speech service).
- **Scope change:** approved by the user 2026-12-17. Adds REQ-012, T-031, T-032.

## D-017 · Retire the screenshot-era Phase 0 checks (2026-12-17)
- **Context:** manual checks 1 (capture cases A–F), 2 (idle hook), 4 (view screenshots) and 5 (OCR) tested the original method: keyboard shortcuts, screenshots and OCR. D-010 replaced that with direct reading of the chat list, which sends no keys and takes no screenshots.
- **Decision (user approved):** retire them: T-002, T-003, T-005, T-006 set to REJECTED. They are not counted as passed. The safety question behind check 1 was answered for direct reading by the REQ-001 test (unread chat stayed unread after 5 scans) and checks 6g/6i.
- **Still open for the Phase 0 gate:** T-004 security software, user review of the live briefing (T-019), D-015 coverage of new messages. Teams preview steps for First-run stay open but don't block.

## D-018 · Re-plan build phases as B1–B4 (2026-12-17)
- **Context:** original phases 1–3, 5 and 6 assumed shortcuts, screenshots and OCR. D-010, D-012 and D-017 replaced that approach.
- **Decision (user approved):** build in B1 Reader service → B2 App shell → B3 Ask and point → B4 Polish & release (see MASTER_PLAN.md). Retire REQ-003 and REQ-006; REQ-005 v1 = chat list + team badges; REQ-010 ≤5 s.
- **Risk:** B2 needs PySide6, not installable offline yet (RISK-017).

## D-019 · Brief me hotkey is Ctrl+Alt+B (2026-12-17)
- **Context:** Ctrl+Alt+K (proposed in T-029) is already registered by another app on the work PC (RISK-019); Win+Alt+K and Ctrl+Alt+Space too.
- **Decision (user):** Ctrl+Alt+B ("B" for Brief). Registered and tested: one synthetic press reached Kizuki. Designs (Settings, Tray, Ask) updated. It becomes changeable in Settings (B2).

## D-020 · Theme and app language are out of v1 (2026-12-17)
- **Context:** The approved Settings screen shows Theme (System/Light/Dark) and App language (English/日本語). Neither was built in B2.
- **Decision (user):** Drop both from v1. v1 ships light theme, English interface; it still reads Japanese and English Teams.
- **Consequence:** Settings in the app has no Theme or App language rows; the design canvas still shows them (marked as later). Candidates for v1.1 (backlog T-042).

## D-021 · v1 ships as a folder with Setup.cmd and Kizuki.cmd (2026-12-17)
- **Context:** An installer (PyInstaller) would be a new download and dependency.
- **Decision (user):** Ship the kizuki folder. `Setup.cmd` makes `app\.venv` with Python 3.12 and installs only from `wheels\` (no internet, app/requirements-v1.txt); `Kizuki.cmd` starts the app without a console.
- **Needs:** Python 3.12 (py launcher) on the PC, and the wheels folder copied with the repo (wheels are gitignored, so a git clone alone is not enough).

## D-022 · 今すぐ is a default urgent keyword (2026-12-17, T-027)
- **Decision (user):** Default urgent keywords are 至急, 急ぎ, 今すぐ, urgent, asap (+25 each match). Editable in People & channels; a list the user has already saved is kept as it is.
