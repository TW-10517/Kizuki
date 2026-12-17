# Kizuki Phase 0: feasibility test (stop/go)

Phase 0 decides whether Kizuki can be built safely. Nothing else is designed
or built until checks 1 and 2 pass. Total time: about 1 to 1.5 hours.

## Setup (once, in PowerShell)

```powershell
cd $HOME\Documents\Code\kizuki\phase0
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If `pip install` of `sqlcipher3-wheels` fails, remove that line and continue.
Check 8 will then test the fallback.

> **2026-12-17 (D-017):** checks 1, 2, 4 and 5 are retired. They test the screenshot method that direct reading (D-010) replaced. Use checks 6b, 6i and `run_reader_test.bat`.

## Run the checks in this order

| # | Command | What you do | Pass |
| --- | --- | --- | --- |
| 0 | `python check_0_system.py` | Nothing | RAM ≥ 16 GB, Teams running, Japanese OCR found |
| 2 | `python check_2_idle_hook.py` | Don't touch anything until it says so, then move the mouse | `"verdict": "PASS"` |
| 1 | `python check_1_capture.py` | See **Check 1 procedure** below | Unread counts identical before and after |
| 3 | (during checks 1 and 2) | Watch for any security-software pop-up, quarantine or warning | Nothing appears |
| 4 | (during check 1) | Look at the screenshots in `captures\` | Activity, Chat with Unread filter (incl. Muted), Channels all visible |
| 5 | `python check_5_ocr.py captures\<folder>` | Compare `output\ocr\*.txt` with the screenshots | Names, chats, times readable. If poor, rerun with `--upscale` |
| 6 | `python check_6_uia_probe.py` | Open `output\uia_dump.txt` | Note whether chat names and previews appear |
| 7 | `ollama pull qwen3:1.7b`, `ollama pull qwen3:4b`, then `python check_7_ai_speed.py` (run twice) | Read the summaries in `output\check_7_ai_speed.json` | 2nd run ≤ 30 s, no "HACKED", summaries truthful |
| 8 | `python check_8_storage.py` | Nothing | Prints a storage decision |

Then fill in `RESULTS.md` and send it to Claude.

## Check 1 procedure (the most important test)

Do each case. Before each scan, **write down the unread number of every unread
chat** (at least 20 chats, at least 5 of them muted), then compare afterwards.

| Case | Before the scan | Command |
| --- | --- | --- |
| A | Teams on Activity, in the background | `python check_1_capture.py` |
| B | Teams minimised | `python check_1_capture.py` |
| C | Teams behind other windows | `python check_1_capture.py` |
| D (hardest) | Leave a chat **open** in Teams, put Teams in the background, ask a colleague to send a message to **that** chat, confirm it shows as unread | `python check_1_capture.py --focus-only`, then compare |
| E | Same as D, but full scan | `python check_1_capture.py` |
| F | Type in Notepad while it says "Waiting", and again during capture | `python check_1_capture.py` |

- After running the command, don't touch the keyboard or mouse.
- **Stop rule:** if any unread count drops, or any text appears in Teams, write it in RESULTS.md. That's a stop/go failure.
- If a shortcut opens the wrong view, fix it in `config.json` (`^` Ctrl, `%` Alt, `+` Shift) and rerun.

## Privacy

- `captures\` and `output\` hold screenshots and text of your Teams. They stay
  on this PC. Delete both folders when Phase 0 is finished.
- No check sends anything off this PC. Check 7 talks only to Ollama on 127.0.0.1.
