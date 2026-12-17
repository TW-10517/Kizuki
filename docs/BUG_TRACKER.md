# Bug Tracker

| ID | Severity | Title | Status | Found | Fixed | Verified |
| --- | --- | --- | --- | --- | --- | --- |

## Details

### BUG-001 · Title
- **Severity:** critical / high / medium / low
- **Steps to reproduce:**
  1. 
- **Expected:** 
- **Actual:** 
- **Root cause:** 
- **Fix:** 
- **Verification:** 

| ID | Description | Severity | Root cause | Fix | Verification |
| --- | --- | --- | --- | --- | --- |
| BUG-001 | `2026/11/30 8:00` parsed as 3 Nov | Medium | Whitespace stripped before matching the time, so "30 8:00" became "308:00" | Remove spaces only between Japanese characters; time regex bounded by non-digits | test_parse_time_text passes |
| BUG-002 | requirements.txt pinned mss==10.0.0 but offline wheel is 10.2.0, so install failed | High | Pin too strict | mss>=10.0 | Offline install succeeded 2026-12-17 |
| BUG-003 | Log file locked: `ollama list` started the Ollama server, which inherited the log file handle | Medium | Child process kept the redirected handle | Start Ollama app separately; new log name | Run completed 2026-12-17 |
| BUG-004 | Local AI (qwen2.5:3b) obeyed hidden instruction in message text | High | Weak prompt; plain-text answer format | check_7b: system message, JSON data, JSON-schema answer | Retest pending |
| BUG-005 | Reader missed muted chats and team badges on real data | Medium | Teams writes the muted label after the preview and the count before 'バッジ付きチャット数'; parser assumed the opposite | Parser accepts Teams' real order | Real-data check: muted 7, team badges 4 |
| BUG-006 | Unread chats were dropped from the briefing entirely | **High** | Teams puts "未読メッセージ" before the chat type; parser required the name to start with the type, so the row was rejected as "not a chat" | Parser strips a leading unread label and sets unread ≥1; test_unread_prefix_before_type_as_teams_writes_it | Live 6b 2026-12-17: unread_detected 1 (the chat the user left unread); 54/54 tests |
| BUG-007 | "What needs me?" listed chats where the user wrote the last message (17 matches vs 7 in the briefing) | Medium | Matcher used rule priority only; the briefing also drops from-me items | Matcher skips from-me items for intents and names, keeps them for keyword search; test_chats_where_you_wrote_last_never_need_you | Live: 7 matches = briefing Now+Today; 92/92 tests |
| BUG-008 | App crashed on scan: COM error 0x8001010D, then access violation | **High** | UI Automation first used on the main thread, then called from a new scan thread each time | One long-lived scan thread does all UI Automation; main thread never touches it; Teams found by Win32 window title instead of enumerating every window through UI Automation | Live window check: 2 scans ok, no crash; 3 first-chance COM notices → 1 (Qt main thread, recovered) |
| BUG-009 | Each app scan opened a database connection and never closed it | Medium | Worker created a Store per scan without close | Store closed in a finally block after every scan | Clear all data test deletes the file (would fail on Windows with an open handle) |
| BUG-010 | Teams was found minimised after a live end-to-end run | — | **Not a bug:** the user minimised Teams themselves during the run (confirmed 2026-12-17). App code only reads IsIconic | None needed | Closed |
| BUG-011 | Show in Teams said "Teams is behind other windows" for chats on screen | **High** (feature unusable) | The window covering the row was Kizuki's own (it comes to the front when you ask) | If only a Kizuki window covers the row, Kizuki minimises its own window and draws the highlight; Teams untouched | Live e2e: below, above, then visible + Kizuki moved, highlight shown, Teams state unchanged |
