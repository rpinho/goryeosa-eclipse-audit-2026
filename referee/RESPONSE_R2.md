# Response to referee R2 (verdict PASS, 2 MAJOR, 9 MINOR)

| Finding | Fix | Where |
|---|---|---|
| MAJOR 1: G085 visible over the north of the peninsula; "referee found the same" wrong | `extras.py` reports all cells >= 0.05 and eight named sites. G085: 116/260 cells, 38.5N and north (Pyongyang 0.071, Hamhung 0.095, Uiju 0.108, Kaesong 0.039). We count 116, not 117; same picture. Headline now "16 of 18 invisible across the peninsula and at Chinese capitals"; G075 and G085 named as possible borrowed observations. The misattribution is removed and the error is described in REPORT. | src/extras.py, results/extras.json, REPORT headline and Results |
| MAJOR 2: 卷50 names the calendar | Fetched 高麗史 卷50 (revid 2153168, data/raw/goryeosa_50.json) and cite the preface. "Goryeo's own calendar / Liao calendar" framing removed; the Yuan reading now engages 卷50 and names both channels (contemporaneous announcement, compile-time back-fill, G107 quotes 《元史》). Xuanming method not tested: listed as next step. | REPORT headline, Limits; FREEZE A8 |
| MINOR 3: uniform null too precise | North-only null added (Moon north of Sun at greatest eclipse): Yuan plain 2/2, p = 1.7e-3; all types 3/5, p = 4e-4; Song/Jin plain 0/8. Reported as p range 6e-5 to 2e-3. Era contrast 3/4 vs 0/12, Fisher p = 0.007, reported. | src/copy_baseline.py, results/copy_baseline.json |
| MINOR 4: denominators | "3 of the 4 that were also invisible at Dadu". | REPORT |
| MINOR 5: pre-1260 shared prediction entries | G032 and G041 described as the lists carry them; "Goryeo's own" dropped; prediction vs plain 4/9 vs 0/12, Fisher p = 0.02, reported with both readings. | REPORT, copy_baseline.json |
| MINOR 6: 元告 | "2 of the 3 are in the Yuan list"; G117 used as evidence the Yuan list is incomplete. | REPORT |
| MINOR 7: ganzhi check partial | `shuo_not_at_month_start` flag; 大定23年11月壬午 now flagged and dropped. Copy-test numbers unchanged. Flagged list in FREEZE A8. | src/resolve.py |
| MINOR 8: post-hoc labels | Base rate/binomial, grid, Ganghwa (E-class only), 既, 1322 night, century table labelled exploratory; listed in A8. | REPORT, FREEZE |
| MINOR 9: sun_alt_at_max | Computed at greatest eclipse ignoring the horizon when nothing is visible. G060 now -25.5, G109 -19.1. No class changes. | src/eclipse_engine.py |
| MINOR 10: reproducibility | indep.py path relative; astropy in the install line; data/raw/jinshi_20.json moved to Trash and removed from git; memory note added. FREEZE header left as is (A7 discloses). | independent_check/indep.py, REPORT |
| MINOR 11: prior art | G103 checked: 高麗史 卷32 世家 reads 「三月，辛未朔，日食」 (revid 2150550). Ahn (2008) still not read; said so. | REPORT |
