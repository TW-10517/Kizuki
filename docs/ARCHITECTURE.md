# Architecture

Source: Plan v3 (Claude Doc), section "Technical architecture". Summary:

| Module | Job | Tools |
| --- | --- | --- |
| capture | Idle wait (input hooks), bring Teams forward, Activity first, capture Activity / Chat list (Unread, Muted) / Channels, leave Teams on Activity, restore window | pywinauto, mss, WH_KEYBOARD_LL / WH_MOUSE_LL |
| ocr | Tiled Japanese + English OCR | winrt-Windows.Media.Ocr |
| parser | Items, new detection, unread_increase frequency | Python, rapidfuzz |
| rules | Points → Now / Today / FYI with reasons | Python |
| ai | Batched summaries for Now / Today. **Not used in v1 (D-012)**: pipeline runs with engine=None | Ollama on 127.0.0.1 (v2) |
| store | Encrypted local data, 30-day retention | SQLite + SQLCipher (fallback DPAPI fields) |
| ui | 6 screens, tray, hotkey | PySide6 |

Data model: tables scans, items, rankings, summaries, rules, settings (see Plan v3).
Only capture touches Teams. No network except 127.0.0.1.
Status: not built. Phase 0 (`phase0/`) tests the risky parts first.
