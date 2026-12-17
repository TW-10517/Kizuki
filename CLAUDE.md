# Kizuki 気づき – project rules

Follows `../CLAUDE.md`. Project specifics:

- **Plan:** "Kizuki – Teams Briefing Agent: Plan v3" (Claude Doc). Records in `docs/`.
- **Stack (v1):** Python 3.11+ on Windows 10/11, PySide6, pywinauto, mss, winrt-Windows.Media.Ocr, Ollama (127.0.0.1 only), SQLite + SQLCipher (fallback DPAPI fields).
- **Current phase:** Phase 0, feasibility stop/go. Code in `phase0/` is throwaway test code. Core modules (no Teams access) are in `app/` (D-009). Tests: `cd app; python -m pytest`.
- **Hard rules (never break):** read only the chat-list TreeItems through UI Automation (D-010), never the message pane; never open a chat or channel; never type text into Teams (navigation shortcuts only); no network except 127.0.0.1; screenshots deleted after OCR (except the Phase 0 test folder); data only on this PC.
- **Run Phase 0:** see `phase0/README.md`. Results go in `phase0/RESULTS.md`.
- **Git:** repo `github.com/TW-10517/Kizuki`, branch `main` (initialised 2026-12-17). Deletion is off in this folder, which can break git lock files; if git fails on a lock, run it from the user's own terminal. Wheels, venvs, captures and databases are gitignored.
