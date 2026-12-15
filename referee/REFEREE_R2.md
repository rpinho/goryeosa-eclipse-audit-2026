# REFEREE R2: Goryeosa solar-eclipse audit (clean-room, blind)

Referee: independent. I worked only in this directory, plus one network fact check (高麗史 卷50 on Chinese
Wikisource, revid 2153168). Date 2026-12-15.

## What I re-ran
- **Environment.** I built a fresh venv with the exact install line from REPORT.md (uv; skyfield 1.55, numpy 2.0.2,
  scipy 1.13.1, sanmiao 0.2.12) and ran with `OMP_NUM_THREADS=2`.
- **Tests.** `pytest tests`: **26/26 pass**. This includes the new regressions for G091 and for the Jin
  十二庚子 entry.
- **Pipeline.** I ran `src/build_chinese.py`, then `src/audit.py`, then `src/copy_baseline.py`, then `src/extras.py`.
  Shipped `results/` was copied to `.shipped/results/` first. All six outputs are **byte-identical** to the shipped
  files: `chinese_records.json`, `goryeosa_audit.csv`, `summary.json`, `copy_baseline.json`,
  `copy_baseline_eclipses.csv` and `extras.json`. The code reproduces the shipped numbers.
- **Numbers in REPORT.md.** Every number I checked matches `summary.json`, `copy_baseline.json`, `controls.json` or
  `extras.json`:
  - the class table at all three thresholds; 115 / 18 / 15;
  - clouded 7 V / 5 E; 2 of the 4 weather-excused E entries robust over ±1 h;
  - 13 + 5 E reasons; the century table;
  - 127/130 朔 entries on day 1; 135/135 Path B;
  - the 1141/5875 base rate and binomial p ≈ 1.9e-11;
  - 既 magnitudes 0.78–0.99;
  - the base-rate table (520 / 25 / 4 / 1.01 / 0.014; 12 / 0 / 0.58; 206 / 6 / 4 / 0.20 / 7e-6; 4 / 3 / 0.117 / 5.5e-5);
  - Fisher 6e-9.
- **Independent check.** `independent_check/indep_results.csv` against the audit gives 135/135 nominal classes and a
  largest magnitude difference of 0.0010 (G019), as claimed. I did not rerun `indep.py` (see MINOR 10).
- **My own checks.** Code and outputs are in `refcheck/`:
  - `near_miss.py` and `gamma_null.py`: alternative nulls for the base-rate copy test;
  - `g085_grid.py`: every cell of the REPORT's own peninsula grid where each observed-type E record reaches
    m ≥ 0.05 over the ±3σ band;
  - direct computations, with the lane's own engine, of G085 at named sites and of the Sun's altitude during the
    invisible eclipses.

## Item 1: were the R1 MAJOR findings fixed in code and text?
| R1 | Code | Text | Status |
|---|---|---|---|
| 1. Era split, "Goryeo's own" | `copy_baseline.py`, `copy_test_by_era` | Headline split by era | Fixed. But the replacement attribution text has its own problems (MAJOR 2, MINOR 5) |
| 2. G091 is not plain 日食 | `classify_type` → `predicted`; regression test | 115 / 18 / 15 everywhere | Fixed |
| 3. Chinese lists reproducible; 十二庚子; ganzhi check | `build_chinese.py` reproduces byte for byte; month-without-月 rewrite; overflow flag | A6 | Fixed. The ganzhi check is partial (MINOR 7) |
| 4. Fisher test confounded | Frozen number kept | Confound stated | Fixed |
| 5. Path B post-freeze change | — | A5 in FREEZE and REPORT | Fixed (disclosed) |
| 6. Missing re-implementation | `independent_check/` shipped; numbers verified | Controls table | Fixed |

I searched every Chinese list and the Goryeosa section for a month numeral directly before a ganzhi with no 月. There is
exactly one case, the Jin 五年十二庚子朔, so the new rewrite rule cannot misfire anywhere else in these texts.

## Findings

### MAJOR 1: G085 *was* visible over the northern half of the peninsula. The headline sentence and the "referee found the same" line are wrong
The headline says: "None of the 18 was visible anywhere else on the Korean peninsula either." The Results section
says: "The other two reach it only at grid corners outside Goryeo: G085 at 42.5 N 124.5 E, in Liaodong … The
referee found the same at eight named Korean sites."

**The REPORT reads the grid wrongly.** `extras.py` keeps only the single best grid cell (`max(..., key=...)`) and
records where that cell is. The REPORT turns "the maximum is at the corner" into "only at the corner". Rerunning the
same grid and band with the lane's own engine (`refcheck/g085_grid.py`), G085 (1270-03-23) reaches m ≥ 0.05 in
**117 of the 260 grid cells**. That is every cell from 38.5 N northward, at magnitudes 0.06–0.17. At named sites
(full ±3σ band):

| Site | Magnitude |
|---|---|
| Pyongyang | 0.071 |
| Hamhung | 0.095 |
| Uiju | 0.108 |
| Kaesong | 0.039 |
| Ganghwa | 0.033 |

**The REPORT also misstates R1.** R1 explicitly reported the *opposite* for this record: "G085 (1270): 0.07 at
Pyongyang, up to 0.11 at Uiju."

G116 is described correctly: its 7 cells ≥ 0.05 all lie at sea south-west of Jeju, and Jeju itself is at 0.039.

**Consequences:**
- The headline's "none of the 18 visible anywhere on the peninsula" is false for G085. By the REPORT's own visibility
  rule (m ≥ 0.05), G085 was visible across northern Korea.
- G085 was also visible at Dadu (0.12, `mag_cn_capital`). The Song and Yuan lists both carry it as a plain eclipse.
  It is not robust over ±1 h even at Kaesong (0.088).
- The same applies to G075 (1228): it was visible at the Jin capital Kaifeng (0.37), it is in the Jin list as a plain
  eclipse, and it is not ±1 h robust (0.49). The REPORT itself says the Jin list "probably recorded it as an
  observation".

For these two entries, "an observation made elsewhere (northern Korea or China) entered in the Goryeo record" is at
least as good an explanation as "prediction". Yet the headline still says of all 18: "So they are predictions entered
as eclipses, not observations."

This error was introduced by the fix: `extras.py` and the grid paragraph are new in response to R1 MINOR 9.

Required:
1. Make `extras.py` report the visible area (all cells ≥ 0.05), not only its peak.
2. Correct the peninsula sentence and the attribution to R1.
3. Reword the headline along these lines: "16 of the 18 were invisible across the peninsula and at the Chinese
   capitals: predictions. G075 and G085 were visible in China (and, for G085, in northern Korea) and appear in the
   Chinese lists as eclipses, so they may be borrowed observations."

The core result (18 entries invisible from Kaesong; 15 robust over ±1 h) is unaffected. That is why this is MAJOR,
not FATAL.

### MAJOR 2: the Goryeosa names the calendar. The REPORT's candidate sources are contradicted by the book it audits
高麗史 卷50, 志4 曆1, preface (Chinese Wikisource revid 2153168):

> 高麗，不別治曆，承用唐宣明曆。… 至忠宣王，改用元授時曆。而開方之術，不傳，故交食一節，尙循宣明舊術，虧食加時，
> 不合於天。日官，率意先後，以相牽合，而復有不效者矣，而終麗之世，莫能改焉。

In English: Goryeo made no calendar of its own and used the Tang Xuanming calendar (宣明曆, 822). Under 忠宣王 it
switched to the Yuan Shoushi calendar (授時曆), but the method was not transmitted. For eclipses it therefore kept the
old Xuanming technique, whose eclipse times did not agree with the sky. The astronomers shifted times at will to force
agreement, and still failed, to the end of the dynasty.

**What this contradicts:**
- The REPORT, at line 14 and in Limits, gives the pre-1260 candidates as "Goryeo's own calendar, or the Liao calendar
  Goryeo used as a Liao tributary". The book says Goryeo did *not* make its own calendar (不別治曆) and used 宣明曆.
  "The Liao calendar Goryeo used" is an unsupported historical claim that this text contradicts.
- "FREEZE forbids naming a calendar without evidence" misstates the FREEZE. Its "Not claimed" section forbids naming a
  calendar "unless the text says so", and here the text says so.
- The post-1260 reading, "likely copied Yuan (Shoushi) predictions", must engage with 卷50. That chapter says Goryeo
  could *not* compute eclipses with Shoushi. This actually *strengthens* the transmission reading: Goryeo's own
  宣明-based predictions should not coincide with Shoushi ones. The REPORT should say so.
- **Compile-time copying is a second channel.** G107's own text quotes 《元史》云「是日日食」. That shows the 1451
  compilers had the 元史 at hand. So some shared entries may have been back-filled from the 元史 during compilation,
  rather than received from the Yuan court at the time. "Copied into the Goryeo record" should name both channels.
  Both are still "Yuan predictions", so the conclusion does not change, only its wording.

**My near-miss numbers fit 卷50.** Before 1260, 16 of the 25 Song/Jin list entries for eclipses invisible in both
places would have been visible at Kaesong or a Chinese capital with a ±2 h timing error. Only 3 of Goryeo's 12 plain
E entries would. Song/Jin predictions cluster on near misses; Goryeo's pre-1260 misfits mostly do not, which is what a
400-year-old 宣明 eclipse method ("不合於天") would produce.

The 宣明曆 is printed in full in 卷50, so the hypothesis can be tested. At minimum, cite the passage. Remove "Goryeo's
own calendar" and "the Liao calendar Goryeo used" as framed. Restate the Limits line.

### MINOR 3: the base-rate null assumes all invisible eclipses are equally likely to be predicted; the Yuan result survives, the p-values are too precise
The hypergeometric test (`hypergeom.sf(x-1, N, K, n)`, i.e. P(X ≥ x)) is parameterised correctly. The comparison set
(invisible at Kaesong *and* at every contemporaneous capital) is the right set for the question: Chinese entries in
it are themselves predictions. Matching Chinese entries within ±2 days of the Kaesong-local conjunction date is also
fair. Eclipse new moons are at least 29 days apart, the Chinese entries are civil 朔 dates within about 1 day of the
conjunction, and all four shared Yuan-era entries match on the same day with the same ganzhi.

**The uniform null is not realistic.** It treats all 206 (or 520) invisible eclipses as equally likely to be
predicted, but no East-Asian method predicts deep-southern eclipses. I restricted the null to eclipses whose shadow
axis passes north of the geocentre (Moon north of the Sun at greatest eclipse; `refcheck/gamma_null.py`):

| Era, north-only null | Plain entries | All types |
|---|---|---|
| 1260–1367 (N = 84, K = 4) | 2/2 shared, 0.095 expected, p = 1.7e-3 | 3/5 shared, p = 4e-4 |
| 1012–1259 (N = 228, K = 18) | 0/8 shared, 0.63 expected | — |

Restricting further to near misses (visible with a timing error of 1–4 h) leaves almost no Goryeo plain entries
(`near_miss.json`), so that null cannot be tested.

**Conclusion:**
- The Yuan-era enrichment is real and robust in direction, but "p = 6e-5" overstates its precision. Report a
  sensitivity range, for example "p between 6e-5 and 2e-3 depending on the null".
- Before 1260, "0 of 12 (0.6 expected)" has P = 0.55 under the null. On its own it is uninformative. The informative
  statistic is the **contrast between eras**: 0/12 against 3/4, Fisher p = 0.007. Report that.

### MINOR 4: the headline mixes denominators
"After 1260, 5 such entries. 3 of the 5 are … (0.12 expected, p = 6e-5)." The expectation and p-value are for 3 of
**4**: G085 is excluded from the test because it was visible at Dadu. Say "3 of the 4 that were also invisible at Dadu".
The fifth, G085, is covered by MAJOR 1.

### MINOR 5: pre-1260 shared prediction-type entries are misdescribed and read asymmetrically
"The Song or Jin lists also carry these as predictions" is wrong for two of the four:
- G032 (1113): the Song list has a plain 「壬子朔，日有食之」.
- G041 (1144): the Song list has 陰雲不見, but the Jin list has a plain 「癸未朔，日食」.

These entries share 4 against 1.0 expected (p = 0.014; 0.017 under the north-only null). Before 1260, Goryeo's
prediction-type entries share with the Song lists significantly more often than its plain E entries do: 4/9 against
0/12, Fisher p = 0.02. By the REPORT's own Yuan-era logic, that calls for comment: either a shared or transmitted Song
prediction, or a common method. The REPORT gives none. It also calls them "Goryeo's own prediction-type entries",
which reintroduces the "own" that R1 asked to drop. "The Goryeosa's prediction-type entries" is neutral.

### MINOR 6: the 元告 entries fit the pattern only in part, and one of them measures how complete the Yuan list is
- G118 (1353): invisible in both places and in the Yuan list. Fits.
- G107 (1320): visible at Dadu (0.137); in the Yuan list as an observation.
- G117 (1352): Yuan-announced, invisible in both places, **absent from the Yuan list**.

G117 is direct evidence that the 元史 list omits some Yuan predictions. That bears on how much "not in the list"
means, including the pre-1260 "0 of 12". Say "2 of 3 are in the Yuan list" and use G117 in the limitation about list
coverage.

### MINOR 7: the ganzhi-in-month check is partial
The new rule only flags a ganzhi that lands beyond the month's end (+1 day). R1 explicitly listed the Jin entry
大定23年11月壬午朔, which lands on **day 21**. It is still dated (1183-12-07, not a new moon), unflagged and kept in
`chinese_records.json`. Its eclipse, 1183-11-17, is in the Song list anyway, so nothing changes. Still, an entry
marked 朔 that is not on day 1 ± 1 should be flagged, and the flagged entries listed as R1 asked.

The two dropped Song entries are genuinely corrupt (乾興元年七月甲子: no 甲子 朔 in 1022), so dropping them is right.

### MINOR 8: post-hoc analyses in the headline are not labelled as post-freeze
FREEZE's list of later additions names the E-reason split, the century table, the misdate search and the Jeolla check.
It does not name:
- the 19% base rate and binomial p = 2e-11 (in the headline),
- the peninsula grid (in the headline),
- the Ganghwa comparison,
- the 既 analysis,
- the 1322 night detail.

They are harmless as analyses but should be labelled exploratory. Also, "Using Ganghwa Island instead … changes no
magnitude by more than 0.0064" was computed for the 31 E-class records only (`extras.py`, `gang`), not for all
records. Say so.

### MINOR 9: the shipped `sun_alt_at_max` column is meaningless for invisible eclipses
In `eclipse_engine.visibility`, when no visible magnitude exceeds 0, `argmax` returns sample 0, which is 8 hours
before conjunction. `sun_alt_at_max` is then the Sun's altitude at that sample. Examples from `summary.json`
`E_records`:

| Record | Shipped value | True Sun altitude at greatest eclipse |
|---|---|---|
| G060 | 56.99° | −25.5° |
| G065 | 29.67° | −47.9° |
| G041 | −70.4° | −14.3° |

The REPORT text does not use this column, and its night-time statements are right:
- G041: eclipse ends 07:10 local mean time with the Sun at −2°, so "just below the horizon" is fair.
- G065: Sun at −48°.
- G109: Sun at −19°.

A reader of `summary.json` would still be misled. Blank the column, or compute it at the time of greatest eclipse
ignoring the horizon.

### MINOR 10: reproducibility details
- `independent_check/indep.py` hard-codes the lane's absolute path (`HERE = "/Volumes/.../ancient_eclipse_dating_1215"`),
  and astropy is not in the install line, so it does not run from the bundle as shipped.
- `data/raw/jinshi_20.json` (the empty "missing page" response) is still in the bundle. RESPONSE_R1 says it was left out.
- `copy_baseline.py` peaked at about 1.8 GB RSS, mostly the memory-mapped 1.6 GB DE441 file. `audit.py` peaked at
  270 MB. Worth a note for users with limited memory.
- The FREEZE header still reads "~09:05Z". A7 discloses the correct time (13:52Z), which is acceptable.

### MINOR 11: prior art left unchecked
The G103 textual support (高麗史節要 and 世家 read 辛未) and Ahn (2008) are cited as "referee-reported, not read or
checked". That is honest, but both are one look-up away. KASI's database or the 世家 text would settle G103.

## Item 3: amendments A4–A7
- A4–A7 are present in both FREEZE.md and REPORT.md and match what the code does: the new type, the Path B fix and
  shared reign table, the Chinese-list parser changes, capitals and base rate, and the freeze time.
- The capitals in `CAPITALS` (Song Kaifeng/Lin'an; Jin Huining/Zhongdu/Kaifeng; Yuan Shangdu/Dadu) are acceptable.
  Lin'an from 1127 and Shangdu until 1266 are approximations that do not affect any E record.
- **I found no hidden change to frozen pipeline rules.** Matching window, bands, threshold and global criterion are
  as frozen.
- The undisclosed items are the post-hoc headline analyses (MINOR 8) and the misreading of the grid (MAJOR 1). That
  misreading is an error, not a concealed change.
- I could not inspect git history from this directory. My freeze check therefore relies on the code matching
  FREEZE.md's frozen rules.

## Item 4: new errors from the fixes
- **Types.** The `predicted` rule touches only G091. Type counts are unchanged otherwise; checked by test and by hand.
- **Month without 月.** One occurrence in all texts; correct.
- **Ganzhi check.** Correct where it acts, but partial (MINOR 7).
- **Capitals.** Fine.
- **The new error is the peninsula claim (MAJOR 1).** It comes from the new `extras.py` output being read as a
  footprint.

## Item 5: wording
Most of the REPORT now claims only what its numbers show. Era split, confounded Fisher test, base-rate table, A4–A7
and the limits are stated fairly. What still over-reaches:
1. "None of the 18 was visible anywhere else on the Korean peninsula", "So they are predictions" (for all 18), and
   "The referee found the same" (MAJOR 1).
2. The calendar-source sentence (MAJOR 2).
3. "3 of the 5 … p = 6e-5" (MINOR 4).
4. "also carry these as predictions" and "Goryeo's own" (MINOR 5).
5. "元告 … fit the same pattern" (MINOR 6).
6. A single exact p-value from a uniform null (MINOR 3).

## What holds
- Every shipped result reproduces byte for byte from the shipped code; 26/26 tests pass.
- These hold:
  - 115 plain entries;
  - 18 invisible from Kaesong across ±3σ;
  - 15 robust over ±1 h;
  - 18 of 20 dated misfits are real eclipses;
  - all 4 當食不食, the 1 當食 and the 3 元告 entries are E.
- The independent astropy re-implementation agrees 135/135.
- The Yuan-era result survives a stricter null: 3 of the 4 plain misfits invisible at Dadu are entries the Yuan list
  also records as eclipses. Before 1260, none of the 12 are in the Song/Jin lists, a significant contrast with the
  Yuan era (p = 0.007).
- "Predictions entered as eclipses" holds for at least 16 of the 18.

None of the findings overturns the main result. Both MAJOR findings require text corrections, a re-scoped headline,
one code change (`extras.py`) and one new citation (卷50).

VERDICT: PASS
