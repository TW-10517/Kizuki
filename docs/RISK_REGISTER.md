# Risk Register

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
| --- | --- | --- | --- | --- | --- |
| RISK-001 | Bringing Teams forward marks a chat read, especially an open chat that just got a message | Medium | Critical | Phase 0 case D/E; leave Teams on Activity after each scan; stop project if unavoidable | Claude. 6g: Teams came to front twice; open chat stayed unread (user, 2026-12-17) |
| RISK-002 | Kizuki's own keys look like user input | High without fix | High | Low-level hooks ignoring injected input (T-003) | Claude |
| RISK-003 | Work PC security software blocks or flags Kizuki; IT may be alerted | Medium | High | Phase 0 T-004; code-sign if possible; user decides | User |
| RISK-004 | Company rules on automated capture (accepted risk) | Unknown | High | Local, encrypted, 30-day retention; one-page note for IT if asked | User |
| RISK-005 | Teams shortcuts or layout differ from assumptions | Medium | Medium | config.json; T-005; re-calibrate | Claude |
| RISK-006 | OCR misreads Japanese | Medium | Medium | Tiles, 2x upscale, raw text shown, UIA backup | Claude |
| RISK-007 | PC too slow for local AI | Medium | Low | 1.7B–4B model, batched, rules-only fallback | Claude |
| RISK-008 | Only latest preview visible per chat | Certain | Medium | "+N unread not seen"; approximate frequency | Claude |
| RISK-009 | Bringing Teams forward changes presence to Available | Certain | Low | Known behaviour; short, on-demand scans | User |
| RISK-010 | Company PC-monitoring software (FUVA Brain Eye247) is installed on the work PC; Kizuki's activity is likely visible to the company | High | High | Raises RISK-003 and RISK-004. User to decide with this known | User |
| RISK-011 | Core modules built before the Phase 0 gate may be wasted if Phase 0 fails | Medium | Low | Modules are small and independent of capture | User |
| RISK-012 | Office network blocks pypi.org and model downloads | High | Medium | Offline wheels in kizuki/wheels; use installed Ollama models | Claude |
| RISK-013 | UI Automation also exposes the open chat's messages | Certain | High (privacy) | Reader reads only TreeItems in the chat-list tree; nothing else is read or stored. phase0/output/uia_dump.txt contains real previews: delete after Phase 0 | Claude |
| RISK-014 | Unread state is in the chat-list text as a leading "未読メッセージ" label (found 6f; earlier 6c–6e found nothing because BUG-006 hid the row) | Low | High | Parser accepts common unread markers; check 6b reports label shapes when chats are unread; fallback: new-preview detection. 6c–6e found no per-chat unread signal (name, ItemStatus, MSAA state, font weight); only section headers carry "N バッジ付きチャット数". v1 must detect new messages by comparing previews between scans | Claude |
| RISK-015 | Local 3B model puts one chat's content on another chat, or changes details (times), when summarising | High (seen 2026-12-17) | High (false claims in briefing) | Rules-only briefing is always shown; v1 ships without AI summaries (D-012); revisit in v2 | Claude |
| RISK-016 | Teams chat list is virtualised: only rows near the scroll position are exposed (view ≈28% of the list; 21–47 of 74 chats per scan) | High (seen 2026-12-17) | High (chats with new messages may be missed) | Scrolling tested (6g): reads 71–72 chats but brings Teams to the front, so rejected (D-015). v1 reads rendered rows only and the briefing states how many chats were read | Claude |
| RISK-017 | PySide6 not installable offline: **resolved 2026-12-17** (PySide6-Essentials 6.12.1 + shiboken6 from pip's cache of pypi.org into kizuki/wheels, installed offline) | — | — | Closed | Claude |
| RISK-018 | First UI Automation read after Teams has been idle can take ~30 s (seen once, 2026-12-17; others 1.8–4.2 s) | Medium | Medium (Ask answer late vs REQ-012 ≤3 s) | App answers Ask from the latest scan and refreshes in the background; measure in B2 | Claude |
| RISK-019 | Ctrl+Alt+K already registered by another app on the work PC: **resolved** by D-019 (Ctrl+Alt+B, registered and tested) | — | — | Closed; Settings will show when a hotkey can't be registered | Claude |
| RISK-020 | App may hang on exit occasionally (seen 1 of 4 live e2e runs after a highlight; not reproduced) | Low–Medium | Low (quit needs a second try or Task Manager) | Watch during user acceptance. 2026-12-18: exit watchdog added (exitguard.py): if Quit takes over 20 s, thread stacks go to exit-hang.log in the data folder (no chat data) and the process ends. Main-window store now closed on shutdown. Cause still unknown: send the log if it is ever non-empty | Claude |
