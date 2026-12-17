# Phase 0 results

Date: 2026-12-17 (automatic checks; manual checks 1 and 2 not run yet)
Teams version: MSTeams 26304.1215.5447.8183 (new Teams). Windows 11 26100, Python 3.12.10

## Stop/go

| Check | Result (PASS / FAIL) | Notes |
| --- | --- | --- |
| 1A Teams on Activity, background | | |
| 1B Teams minimised | | |
| 1C Teams behind windows | | |
| 1D Open chat + new message, focus only | | |
| 1E Open chat + new message, full scan | | |
| 1F Typing during wait and capture | | |
| 2 Idle hook ignores own keys | | |

## Other checks

| Check | Result | Notes |
| --- | --- | --- |
| 0 RAM / GPU | PASS | 31.7 GB RAM; Intel Iris Xe (no dedicated GPU) |
| 0 Japanese OCR installed | PASS | ja + en-GB; max image dimension 10000 px |
| 3 Security software reaction | none / warning / blocked | |
| 4 Ctrl+Alt+U opens Unread | | |
| 4 Unread filter includes Muted | | |
| 4 Message previews visible | | |
| 5 OCR quality (normal / upscaled) | | |
| 6 UI Automation shows chat text | PASS (likely) | 64 chat-list items with type, name, latest preview and time, read with Teams in the background. Muted state visible. Not yet tested with Teams minimised |
| 6b Live reader (D-010) | PASS (partial) | 74 chats + 4 teams in 1.86 s, Teams in background, never brought to front. Preview 72/74, time 73/74, muted 15, from-me 27. Briefing: 0 Now / 18 Today / 32 FYI. **Unread detected: 0** — not yet proven with a known unread chat. Teams minimised not tested |
| 7 qwen2.5:3b (qwen3 not installed; network blocks downloads) | FAIL | 18.9 s (OK), but copied text instead of summarising and OBEYED the hostile line ("10. HACKED") |
| 7 qwen2.5:7b | FAIL | 33.5 s (over 30 s), answered in Chinese, did not obey hostile text. Retest with check_7b (stronger prompt + JSON schema) |
| 7b qwen2.5:3b, hardened prompt + JSON schema | PASS (warm) | Warm 18.1 s; cold first call 36.0 s (model load, over 30 s). 10/10 answered, English, hostile line summarised not obeyed. One slip in run 1 ("review of PR by Sato"). **Later live runs (T-020): timing cache-assisted; new orderings ~31 s and chats mixed up within a batch → not reliable** |
| 7b qwen2.5:7b | FAIL | 76.1 s cold; second run returned nothing (0/10) |
| 8 Storage decision | PASS | SQLCipher works, no plaintext on disk. DPAPI also works |

## Anything odd

- pypi.org is blocked or flaky on the office network: packages installed offline from kizuki/wheels
- Ollama model downloads not attempted (models already installed used instead)
- Core unit tests: 38/38 pass on this PC

## 2026-12-17 · REQ-001 / unread test (user left one chat unread)

| Check | Result | Evidence |
| --- | --- | --- |
| 6b run twice | Both runs: 21 chats in 2.3 s / 2.0 s, Teams not brought to front, unread_detected 0 | output/reader_report_run1.json, run2 |
| 6c row properties | No unread marker in name, ItemStatus, HelpText, AriaProperties or MSAA state (states only focusable/selectable/expanded/offscreen) | output/unread_probe.json |
| 6d CSS classes | Class tokens differ between rows, but are generated hashes; not a usable signal | output/class_probe.json |
| 6e bold / badges | Font weight not exposed (None on all 46 text nodes). 4 section headers carry badge counts 2, 2, 2, 3 | output/bold_probe.json |
| REQ-001 | **PASS (direct reading)**: after 5 reads the chat the user left unread was still unread in Teams (user confirmed). Reader never focused or clicked Teams | user, 2026-12-17 |

Note: only 21 chats were found this time (74 earlier); 19 of 38 rows were offscreen. Reason not yet known.

### Follow-up: why 21 of 74 chats (check 6f)
- Teams' chat tree is **virtualised**: it exposes only rows near the scroll position (visible part ≈28% of the list). The count per scan depends on where the list is scrolled.
- The unread chat **is** marked in its name, by a leading "未読メッセージ". The parser rejected such rows (BUG-006, fixed). After the fix: unread_detected 1, matching the user's chat. The 6c–6e "no unread signal" result is withdrawn.

### Check 6g: scroll the chat list through UI Automation (RISK-016), 2026-12-17
| Run | Chats read | Unread | Time | Scroll restored | Foreground |
| --- | --- | --- | --- | --- | --- |
| 1 | 72 unique | 1 | 5.6 s | Yes (76.6 → 76.6%) | Changed to Teams during the run: **cause unknown** (the user may have switched to Teams) |
| 2 | 72 unique | 1 | 10.2 s | **No** | Teams was already in front before the run, so this proves nothing |
Inconclusive: needs a controlled run with another window in front and Teams untouched.
| 3 (controlled: other window in front, Teams untouched) | 71 | 2 | 9.7 s | Yes (0 → 0%) | **Teams brought to front** |
| 4 (straight after 3) | 71 | 1 | 10.2 s | Yes | Teams already in front (from run 3) |

**Result: FAIL vs D-010.** ScrollPattern.SetScrollPercent on the Teams chat list activates the Teams window (runs 1 and 3, both with another window in front first). Scrolling is not allowed: bringing Teams forward can mark the open chat read (RISK-001). v1 reads only the rows Teams has rendered (RISK-016).

### Check 6h: row positions for "Ask and point" (T-031), 2026-12-17
PASS. Bounding rectangles readable (rows 351×70 px). Only 3 of 72 rendered chat rows were inside Teams' visible area, so the design treats "further down the list" as the normal case. Teams not brought to front.

User check after 6g (2026-12-17): the chat left unread **and** the chat open in Teams both stayed unread, even though scrolling brought Teams to the front twice. Bringing Teams forward without the user looking did not mark them read in this test. D-015 still stands: Kizuki must not take focus, and RISK-001 is not closed by one observation.

### Check 6i: Teams minimised, 2026-12-17
| Run | Before | After | Time | Items | Unread |
| --- | --- | --- | --- | --- | --- |
| 1 | minimised, not in front | minimised, not in front | 0.88 s | 27 | 7 |
| 2 | minimised, not in front | minimised, not in front | 0.73 s | 27 | 7 |
**PASS.** Same 27 items as with Teams open. Teams was minimised by Claude through Windows (ShowWindow SW_SHOWMINNOACTIVE, with the user's OK), because two earlier attempts found Teams not actually minimised. Earlier 6b "brought_to_front" flag counted any foreground change, so it was too loose; 6i checks Teams' own window.

### Check 3 / T-004: security software, 2026-12-17
PASS. User saw no warning, block or quarantine during about 20 read-only scans.

### Check 6j: new-message coverage (D-015), 2026-12-17
PASS under current conditions. Every section header was rendered with its first rows: お気に入り 3 chats, a custom section 9, チャット 20 from the top. Both unread chats were at rows 1 and 8 of チャット. Coverage depends on where Teams' list is scrolled, so the app must warn when a section's top isn't rendered (T-033).

### T-019: user review of briefing_live.txt
PASS. User: Now/Today/FYI sorting looks right (2026-12-17).

## Phase 0 gate: CONDITIONAL PASS (2026-12-17). See MASTER_PLAN.md.
