# Response to referee R1 (VERDICT PASS, 6 MAJOR, 5 MINOR)

| # | Finding | Fix |
|---|---|---|
| MAJOR 1 | Copy test differs by era; "Goryeo's own" not supported after 1260 | New `src/copy_baseline.py`, written up in the REPORT "Copy test with a base rate" table. The headline is reworded: before 1260 the predictions are of unidentified source (0/12 shared; the Liao calendar is untested); after 1260, 3/4 are shared with the Yuan list (p = 6e-5), so likely Yuan predictions. "Goryeo's own" is dropped. |
| MAJOR 2 | G091 is a prediction, not "plain 日食" | New type `predicted` (A4) and a regression test. Observed n = 115, E = 18, robust over ±1 h = 15. |
| MAJOR 3 | Chinese lists not reproducible; Jin 十二庚子 misdated; no ganzhi-in-month check | `src/build_chinese.py` is now shipped and reproduces `chinese_records.json`. A month written without 月 is now parsed (1228-12-28 now matches G075). Ganzhi outside the month are flagged; 2 Song entries are now undated. Regression test added. `jinshi_20.json` (the empty response) is left out of the bundle. |
| MAJOR 4 | Fisher test is confounded | The frozen number is kept, with its confound stated. The interpretation now rests on the base-rate test. |
| MAJOR 5 | Undisclosed Path B fix; Path A implementation; shared reign table | Disclosed as amendment A5. |
| MAJOR 6 | Independent re-implementation missing | `independent_check/` (astropy, blind; 135/135) is in the bundle. Your own re-implementation is also cited. |
| MINOR 7 | 132 vs 135 | Explained in the REPORT. |
| MINOR 8 | G065 "hidden"; G120 needs two edits; G103 textual support; date span; σ = 15 s / 240σ; Delta-T agreement wording; capitals | All corrected. Capitals now follow each court (A6); the E records visible at a Chinese capital are still 2 (G075, G085). The G103 support is cited as referee-reported and not checked by me. |
| MINOR 9 | Numbers without code | New `src/extras.py`, output `results/extras.json`: 763 BC sites, 1358 Jeolla, 1322 at night, the peninsula grid, Ganghwa vs Kaesong. |
| MINOR 10 | Controls are weak in the target era | Stated in the REPORT. The two blind re-implementations are named as the real cross-engine checks. |
| MINOR 11 | Prior art: Stephenson wording; Ahn 2008 | The Stephenson wording is softened (abstract only). Ahn 2008 is cited as referee-reported and not read. |
| Freeze time | ~09:05Z vs 13:52Z | A7. |
