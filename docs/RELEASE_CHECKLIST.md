# Release Checklist

Release: Kizuki v1.0 (rules-only) · Date: 2026-12-17 · Assessed by: Claude (pre-release check, not a release decision)

- [ ] Required functionality complete (all in-scope tasks VERIFIED or DONE): **no**. B2 (T-036–T-039), B3 (T-040) and B4 (T-041) are built and in TESTING; none is VERIFIED until the user checks it on real Teams. Theme and 日本語 UI from the Settings design are not built (decision pending)
- [~] No open critical or high-severity bugs: BUG-001–003 and 005–009 fixed. BUG-004 (High, local AI obeyed hidden text) has a fix but its retest is pending; v1 is rules-only (D-012), so the AI path is not used in this release
- [x] Automated tests pass: 122 passed, 2026-12-17 (TEST_REPORT.md)
- [ ] Database migrations verified, backups tested: no migrations yet (schema v1); backup is not offered, by design (Clear all data / 30-day retention)
- [x] Configuration correct, no secrets in the repository: no keys or tokens; database, wheels and venvs gitignored
- [~] Security checks: no network except 127.0.0.1 (static test + host guard); names and messages DPAPI-encrypted, saved lists too; Teams read-only (D-010/D-015, live checks). Not done: dependency vulnerability scan (no network tool allowed here)
- [ ] Installation tested on a clean machine: **no**. Runs from this folder via Kizuki.cmd; no installer (PyInstaller needs a download and approval)
- [ ] Rollback and recovery documented: git tags not yet made; rollback = previous commit
- [ ] User documentation available: First-run screen explains what Kizuki does; no user guide yet
- [x] CHANGELOG.md updated

## Readiness assessment

Decision: **NOT READY**

Reasons and conditions:
1. User acceptance on the work PC: full Brief me flow from the hotkey and tray (B2 gate), Item detail / People / Settings on real data, ~20 real Ask questions (target ≥18 right), Show in Teams highlight seen on the right row, First-run setup.
2. Decisions: Theme + 日本語 UI (build or drop from v1); installer (approve PyInstaller download, or ship as folder + Kizuki.cmd); exact Teams steps for previews-off; T-027 (今すぐ as an urgent keyword).
3. Dependency vulnerability scan and a clean-machine install test.
