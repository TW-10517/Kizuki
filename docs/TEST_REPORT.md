# Test Report

| Date | Command | Result | Failures / notes |
| --- | --- | --- | --- |
| 2026-12-16 | `python3 -m py_compile phase0/*.py` (Linux, syntax only) | PASS | Not a functional test. No script has run on Windows |
| 2026-12-17 | `python3 -m pytest -q` in app/ (Linux, Python 3.13, rapidfuzz) | 38 passed | First run: 3 failures. 1 real bug (time parser merged "30 8:00" into "308:00", fixed); 2 wrong test expectations (urgent 1:1 = 55 = Today per plan points; prompt template itself contains </msg>), fixed. Not run on Windows; DpapiCipher untested |
| 2026-12-17 | `phase0\run_phase0_auto.bat` on the user's PC (Windows 11, Python 3.12.10) | check 0 PASS, check 8 PASS, check 6 PASS, check 7 FAIL, pytest 38/38 PASS | check 7: qwen2.5:3b 18.9 s but obeyed hostile text and copied instead of summarising; qwen2.5:7b 33.5 s and answered in Chinese |
