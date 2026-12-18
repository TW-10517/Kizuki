# Release Checklist

Release: Kizuki v1.0 (rules-only) · Date: 2026-12-17 · Assessed by: Claude (pre-release check, not a release decision)

- [ ] Required functionality complete (all in-scope tasks VERIFIED or DONE): **no**. B2 (T-036–T-039), B3 (T-040) and B4 (T-041) are built and in TESTING; none is VERIFIED until the user checks it on real Teams. Theme and 日本語 UI are out of v1 (D-020)
- [~] No open critical or high-severity bugs: BUG-001–003 and 005–009 fixed. BUG-004 (High, local AI obeyed hidden text) has a fix but its retest is pending; v1 is rules-only (D-012), so the AI path is not used in this release
- [x] Automated tests pass: 127 passed, 2026-12-18 (TEST_REPORT.md)
- [ ] Database migrations verified, backups tested: no migrations yet (schema v1); backup is not offered, by design (Clear all data / 30-day retention)
- [x] Configuration correct, no secrets in the repository: no keys or tokens; database, wheels and venvs gitignored
- [~] Security checks: no network except 127.0.0.1 (static test + host guard); names and messages DPAPI-encrypted, saved lists too; Teams read-only (D-010/D-015, live checks). Not done: dependency vulnerability scan (no network tool allowed here)
- [~] Installation: folder + Setup.cmd + Kizuki.cmd (D-021). Setup.cmd tested on this PC (offline, app\.venv). Not yet tested on a clean PC
- [x] Rollback and recovery documented (section below). Not yet rehearsed; no release tag made yet
- [x] User documentation available: docs/USER_GUIDE.md (install, Brief me, Ask, lists, Settings, problems), README updated
- [x] CHANGELOG.md updated

## Readiness assessment

Decision: **NOT READY**

Reasons and conditions:
1. User acceptance on the work PC: full Brief me flow from the hotkey and tray (B2 gate), Item detail / People / Settings on real data, ~20 real Ask questions (target ≥18 right), Show in Teams highlight seen on the right row, First-run setup.
2. Decisions: exact Teams steps for previews-off.
3. Dependency vulnerability scan and Setup.cmd on a clean PC.

## Rollback and recovery

**Go back to an earlier Kizuki version**
1. Right-click the tray icon → Quit.
2. In the kizuki folder, check out the earlier version's files without touching history:
   `git checkout <commit> -- app Kizuki.cmd Setup.cmd` (commits: `git log --oneline`). To return to the latest: `git checkout main -- app Kizuki.cmd Setup.cmd`.
3. If that version needs other packages, run Setup.cmd again (offline, from `wheels\`).
4. Start with Kizuki.cmd. Data stays: the database schema has not changed since v1 (no migrations).

**Recover from a broken database**
- Symptoms: Kizuki fails every scan or won't start after a crash.
- Quit Kizuki, then Settings → Clear all data, or delete `%LOCALAPPDATA%\Kizuki\kizuki.db` (and any `-wal` / `-shm` / `-journal` next to it). Kizuki starts fresh; First-run setup shows again. Only Kizuki's own history and lists are lost; Teams is never affected.

**Moving to another PC or Windows account**
- Names and messages are encrypted with Windows DPAPI for the current Windows user (CryptProtectData, flags 0). Another account or PC can't read them, by design. Don't copy the database: start fresh and re-add VIP and keyword lists.

**Remove Kizuki**
- Quit from the tray; Settings → Clear all data (or delete `%LOCALAPPDATA%\Kizuki`); delete the kizuki folder. Kizuki adds nothing to startup or the registry.
