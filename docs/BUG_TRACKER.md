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
