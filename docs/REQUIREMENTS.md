# Requirements

Source: Plan v3 (Claude Doc), 16 Dec 2026. Full detail lives there; this file holds the IDs for traceability.

| ID | Requirement | Priority | Acceptance criteria |
| --- | --- | --- | --- |
| REQ-001 | A scan never marks a chat or channel as read | Must (stop/go) | Unread counts identical before/after scans in cases A–F, incl. an open chat that receives a new message |
| REQ-002 | No keystroke or text reaches Teams except navigation shortcuts | Must (stop/go) | Typing during wait/capture stops the scan; no text appears in Teams |
| REQ-003 | Idle detection ignores Kizuki's own injected input  — **retired (D-018): Kizuki injects no input**| Must | 10 scans with no user input never stop themselves |
| REQ-004 | No data leaves the PC (only 127.0.0.1) | Must | Network watch of Kizuki and Ollama over 5 scans |
| REQ-005 | Read Activity feed, Chat list (Unread incl. Muted) and Channels list  — **v1: chat list + team badge counts; Activity feed and channel posts moved to v2 (D-018)**| Must | All three captured in 10 live scans |
| REQ-006 | Japanese + English OCR  — **retired (D-018): no OCR in v1**| Must | Sender, chat, time exact in ≥95% of 50 labelled items |
| REQ-007 | Rules set priority Now / Today / FYI | Must | ≥9/10 true Now caught; ≥27/30 overall |
| REQ-008 | Local AI summaries for Now and Today, batched — **deferred to v2 (D-012)** | Should (v2) | Batched call ≤30 s; no untrue claims; hostile text not obeyed |
| REQ-009 | Encrypted local storage, 30-day retention, secure deletion | Must | Storage and clean-up tests pass |
| REQ-010 | Briefing within 60 s (AI) / 20 s (rules only); Teams in front ≤15 s  — **v1 target: rules-only briefing ≤5 s (D-018)**| Should | Speed test on a 30-item scan |
| REQ-011 | Error states: Teams closed, signed out, previews off, blank capture, layout changed, AI down, blocked by security software | Must | Each state shown, never a false "Nothing new" |
| REQ-012 | **Ask and point** (Skydive-style, D-016): from the hotkey, the user types a question about Teams ("what needs me?", "anything from 田中?", "about 見積"); Kizuki answers from the chat list it read and draws a highlight over the matching Teams row. Never clicks, focuses or types in Teams | Must | Answer in ≤3 s; highlight lands on the right row; Teams stays in the background; off-screen rows say where to look instead of highlighting |
