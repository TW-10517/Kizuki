# Kizuki 気づき

A Windows desktop app that reads the Microsoft Teams chat list (names, latest message, time)
without opening any chat, and tells you what needs you: Now, Today, FYI. Rules only, no AI in v1.
Nothing is clicked or typed in Teams and nothing leaves this PC.

Plan: "Kizuki – Teams Briefing Agent: Plan v3" (Claude Doc). Records: `docs/`.
User guide: `docs/USER_GUIDE.md`.

## Status

v1 built (B1–B4); waiting for user acceptance on the work PC. See `docs/PROJECT_STATUS.md`
and `docs/RELEASE_CHECKLIST.md`. `phase0/` holds the feasibility scripts, not the app.

## Install and run (v1, D-021)
1. Copy the whole `kizuki` folder, including `wheels\` (not in git).
2. Install Python 3.12, then double-click `Setup.cmd` once. It installs from `wheels\` only; nothing is downloaded.
3. Double-click `Kizuki.cmd`. Brief me: Ctrl+Alt+B (changeable in Settings).

## Tests
`cd app; ..\phase0\.venv\Scripts\python.exe -m pytest -q`

## Rollback
See "Rollback and recovery" in `docs/RELEASE_CHECKLIST.md`.
