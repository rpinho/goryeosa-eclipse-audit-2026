# REFEREE R1: Goryeosa solar-eclipse audit (clean-room, blind)

Referee: independent, working only from this directory (plus the lane's git history for the freeze check, and two
web searches for prior art). Date 2026-12-15.

## What I re-ran
- `pytest tests`: 24/24 pass. I had to run them with `OMP_NUM_THREADS=1`; unthrottled numpy used about 11 cores.
- `src/audit.py`: `results/goryeosa_audit.csv` and `results/summary.json` reproduce exactly.
- **Independent engine** (referee code, shares nothing with `src/`). It uses jplephem on DE441, ERFA
  (pnm06a/gst06a/ab/gd2gc) and Delta-T and sigma read directly from `hmnao_a_2021.eop`. It applies its own light-time
  and aberration, its own topocentric and geodetic horizon, its own minimum-separation global criterion and its own
  +-2-day conjunction match. All 135 records come out in **the same class as the lane's (0 disagreements)**. Nominal
  magnitudes differ by at most 0.0054 (median 0.0002). Max magnitudes over the +-1 h band agree, and 16 of 19 observed
  E records stay E over +-1 h.
- **Independent parse check.** I read the whole section (日薄食、暈、珥及日變, 7,119 characters) by eye and also with
  a separate regex. All 135 dated eclipse events are captured, none is invented, and the dates, months and leap
  months are carried correctly.
- **Dates.** For all 135 records I recomputed the JDN from the Julian date and the ganzhi from the JDN with my own
  code: 0 mismatches. sanmiao's own `cjk_date_interpreter` independently gives 1012-08-20 (G001), 1228-12-28 (G075)
  and 1357-06-18 (G120). It reports a "phase-gz mismatch" for 宣宗8年5月己未朔, because it puts year 8 in 庚午 = 1090,
  which confirms the A3 bug. It does the same for G062 and G103, as expected. The reign-year table (year 1 of every
  king) matches standard Goryeo chronology: 顯宗 1010 … 忠肅王後 1332, 忠惠王後 1340, 忠穆王 1345, 恭愍王 1352,
  辛禑 1375, 恭讓王 1389. Many Yuan-list same-day matches (for example 忠惠王後4年 = 至正3年 = 1343) confirm the
  second-reign rows. I verified A3 in `data/raw/goryeosa_10.json`: (甲子)元年 … (辛未)八年.
- **Visibility elsewhere in Korea.** I checked Ganghwa, Pyongyang, Uiju, Hamhung, Gyeongju, Naju, Jeju and Ulleung.
  None of the 19 observed E eclipses reaches magnitude 0.05 at Ganghwa or anywhere in the south. Three reach it only
  at northern sites:
  - G085 (1270): 0.07 at Pyongyang, up to 0.11 at Uiju.
  - G091 and G116: at most 0.04.

  So "invisible from Kaesong" is not a capital-only artefact. Other checks:
  - The 1358 Jeolla story checks out: 0.27 at Naju against 0.22 at Kaesong.
  - G109 (1322) reaches its maximum of 1.005 at 18:24 local mean time with the Sun at −19°. "At night" is correct.
- **Baseline of all eclipses.** I computed every global eclipse from 1012 to 1367 (870 events). For each, I computed
  visibility (+-3 sigma) at Kaesong and at the actual Chinese capitals:
  - Kaifeng, then Lin'an, for the Song.
  - Huining, then Zhongdu, then Kaifeng (from 1214), for the Jin.
  - Dadu for the Yuan.

  I then checked membership in the Chinese lists and in the Goryeosa. Results are in finding 1.

## Findings

### MAJOR 1: the copy test is heterogeneous by era; "Goryeo's own predictions" is not supported for the Yuan period
The aggregate "4 of 19 E records match a Chinese list" hides a split:

| period | observed E (lane) | matched in a Chinese list | matched entries visible at that dynasty's capital? |
|---|---|---|---|
| 1012–1259 (Song/Jin) | 13 | 0 (1 after the Jin parse fix in MAJOR 3: G075) | G075 was visible at the Jin capital Kaifeng (0.37), so the Jin entry is likely an observation |
| 1260–1367 (Yuan) | 6 (5 without G091, see MAJOR 2) | **4** (G085, G102, G109, G116) | G102, G109 and G116 were **invisible at Dadu** (magnitude 0): the Yuan list entries are themselves predictions |

My baseline puts this in numbers. Over 1260–1367 there were 206 eclipses invisible from both Kaesong and Dadu. The
Yuan list contains 6 of them, the Goryeosa 7 (counting all types), and **4 are shared**. Chance alone would give
about 0.2 shared (hypergeometric p ≈ 7e-6). For plain entries only, 3 are shared where about 0.15 would be expected
(p ≈ 1e-4). Over 1012–1259, 520 eclipses were invisible at both sites. The Song/Jin lists contain 25, the Goryeosa
21, and 4 are shared, where about 1.0 would be expected. All 4 shared ones are Goryeo prediction-type entries:
G007 failed, G014 and G032 clouded, G041 failed. The plain E entries share 0 of 11.

So the Yuan-era plain E entries are, beyond chance, the *same* invisible eclipses that the Yuan court put in its
own list. Taken together with the 3 "元告" entries (all E), the simplest reading for 1260–1367 is "Yuan (Shoushi)
predictions entered in Goryeo", not "Goryeo's own predictions". For 1012–1259 the lane's reading (not taken from
the Song/Jin lists) holds. Even there, "Goryeo's own" is not established: the Liao calendar, which Goryeo used as a
Liao tributary, is untested, and FREEZE's "Not claimed" section forbids naming the calendar source.

Required:
- Report the copy test split by era.
- Reword the headline and the copy-test bullet along these lines: "predictions rather than observations. Before
  1260 not found in the Song/Jin lists. After 1260 most coincide with invisible-at-Dadu entries in the Yuan list,
  i.e. likely shared Yuan predictions."
- Drop "Goryeo's own" unless it is qualified.

### MAJOR 2: G091 is a prediction entry, not an entry "written plainly as 日食"
G091 (忠烈王9年正月丙辰朔) reads 「日官奏曰：『日當食。』停宴會。」: the astronomers announced that an eclipse was due
and the banquets were stopped. It contains no 日食 at all. The parser's `classify_type` falls through to "observed"
because the frozen type list has no category for "當食, outcome not stated". FREEZE defines observed as
"日食 / 日食旣 / 日有食之 with no qualifier", so 日當食 does not qualify.

The headline therefore over-counts by one: plain entries 115, not 116; E 18, not 19; robust over +-1 h 15, not 16.
Copy test: E 4/18 (or 5/18 with MAJOR 3). G091 actually *strengthens* the prediction story, so it should be reported
with the text-flagged prediction entries, and the change disclosed as an amendment.

### MAJOR 3: the Chinese lists cannot be reproduced from the shipped code, and one Jin entry is misdated onto an E record
- No script in `src/` calls `chinese_records()` or `resolve_chinese()`. The start markers, era lists, dynasty ids
  and calendar streams that produced `results/chinese_records.json` are not shipped, so the copy-test input cannot
  be regenerated. `data/raw/jinshi_20.json` is an empty "missing page" response; only `jinshi_20b.json` holds the text.
- 金史 has 「(正大)五年十二庚子朔，日食。」, where the text drops 月. The parser carried month 6 from the preceding
  六月丙辰 and dated the entry 1228-08-30 (day_in_month 59). The correct date is 1228-12-28, which is G075, an
  **observed E record**. With the fix, E matches become 5/19 (or 5/18 with MAJOR 2).
- `resolve_chinese` never checks that the ganzhi falls inside the month. Four entries land on impossible
  day-of-month values (51, 56, 59 and 21) and three more land on day 2 or 30: 開寶3, 乾興1, 大定23 and others.
  None of these other errors touches a Goryeo record, but the check should be added and the bad entries listed.

### MAJOR 4: the Fisher test is confounded and does not test copying
V records match Chinese lists (79/84) mainly because an eclipse visible at Kaesong is usually visible in north
China too, so both courts observed it. In my baseline, eclipses visible at both sites are in a Chinese list 91–95% of
the time. Eclipses invisible at both are in a Chinese list 3–5% of the time. 17 of 19 E records were invisible at the
Chinese capital, so the E-vs-V contrast mostly measures "visible in China", not "copied". p = 1.2e-10 should not be
presented as evidence against copying.

The meaningful comparison is between the E match rate and the Chinese lists' inclusion rate for eclipses invisible
in China (the base rates above). Against that, the E records are *enriched* in the lists (5/19 against about 1
expected), and the enrichment comes entirely from the Yuan era and G075 (see MAJOR 1). Keep the frozen Fisher number,
but add this base-rate comparison and say what each test can and cannot show.

### MAJOR 5: an undisclosed post-freeze change to Path B (the P2 cross-check)
`git diff 8916715915 7986f4a96d -- src/lunisolar.py` shows that `resolve_record` was changed after the freeze: the
month search now uses the current lunar year only. A regression test,
`test_resolve_month_11_12_belong_to_same_lunar_year`, was added at the same time. This fixes a real month-11/12 bug,
but P2 ("Path A and Path B agree ≥ 90%", reported as 135/135) is a frozen pass/fail control, and its pass depends on
this change. It is not among A1–A3. Path A, the primary path, is unaffected, so no headline number changes. It must
still be disclosed as an amendment.

Two related deviations should also be disclosed:
- FREEZE says Path A uses sanmiao's `cjk_date_interpreter`. The code reads `lunar_table_dump.csv` directly, with its
  own reign-year table and a ±1-month fallback.
- Path A and Path B share the same reign-year table (`julian_year`), so their "agreement" does not check reign years
  independently. The 朔-on-day-1 statistic and the Chinese same-day matches do check them.

### MAJOR 6: the REPORT cites a section that does not exist
The controls table lists "Independent blind re-implementation (astropy, not Skyfield) | see the section below".
There is no such section, and no such code or result is in this directory. Either add it or remove the row. My own
re-implementation (above) does in fact confirm every class, so the claim can be stated truthfully once its content
is supplied.

### MINOR 7: the 132-versus-135 discrepancy is not explained
The parser is right: there are 135 dated events. The chapter's "日食一百三十二" in 475 years is a compilers' summary
and need not count the same things. 135 − 3 Yuan announcements = 132 is one candidate reconciliation; a count that
excludes the 4 "did not occur" entries is another. The REPORT should say that the parser count was checked by hand
and that the 132 is not reproduced exactly.

### MINOR 8: text and translation details
- G065 「日食，隱不見」 says "hidden, not seen". It does not mention clouds. At Kaesong the eclipse peaked at
  magnitude 0.48 with the Sun *below the horizon*. "12 eclipses excused as not seen because of clouds" should read
  "11 citing weather, 1 'hidden'". G065 is also a nice case where "not seen" matches the sky.
- "Each of the four N/D records has a single-edit correction": G120 needs two edits (year 6→7 and 甲辰→戊辰). The
  search code allows a ±1-year mismatch. Say so.
- G103 (癸未→辛未): the KASI historical-records database notes that 高麗史節要 and the 世家 have 辛未, so the correction
  has independent textual support. Cite it.
- Date span: the records run 1012–1391, not 1012–1392.
- "σ … 15–25 s for 1000–1400": the table gives 15.0 s throughout 1000–1400. "±1 h ≈ 150σ" should read "≈ 240σ".
- "matches HMNAO within 5 s": spline against the linearly interpolated table differs by up to 16 s (for example
  1050: 1418.9 against 1435.1 s). The test itself uses a 10 s tolerance, at nodes only. Restate.
- "Chinese capital of the day": the code uses Zhongdu for all of 1153–1368. That ignores the Southern Song capital
  Lin'an (1153–1279) and the Jin move to Kaifeng (1214). With the correct capitals the count of E records visible at
  a Chinese capital is still 2 (G075 at Kaifeng 0.37, G085 at Dadu 0.12), so the number survives, but the code and
  the text should match.

### MINOR 9: numbers in the text without shipped code
The following are given without code in `src/`:
- the Jeolla 1358 magnitudes (0.25–0.27),
- the Nineveh and Guzana magnitudes (A1),
- the "no difference" claim for Ganghwa,
- the 1322 "at night" detail.

I reproduced the Jeolla, Ganghwa and 1322 numbers independently (Naju 0.27; Ganghwa within 0.01; 18:24, Sun at −19°).
Ship the code anyway.

### MINOR 10: controls are weak tests of the target era
- P1 has no timed or located historical eclipse in 1000–1400. The nearest anchor is 136 BC.
- N1 essentially checks that the engine reproduces its own base rate.
- N2 was redesigned after it failed (disclosed as A2; the redesign is reasonable).

The P1 Assur failure is disclosed honestly and does not bear on the medieval results. My independent engine is a
stronger check than P1 and P3 combined. If the referee's re-implementation, or the lane's own missing one, is
included, say that it is the real cross-engine control.

### MINOR 11: prior art
- PRIOR_ART says Stephenson's Koryosa paper was seen as an abstract only, yet REPORT states he "discussed the
  Koryosa eclipses record by record". Either read the paper (Cambridge, Highlights of Astronomy, open PDF) or soften
  the wording.
- Ahn Sang-Hyun (2008, koreascience JAKO200805441021605) already showed that many 日食既 records are not total, and
  that Joseon astronomers used about ≥0.8 for 既. The REPORT's "既 seems to mean a large eclipse" should cite this.
- KASI's 고천문 database cross-lists 高麗史, 節要 and 世家 eclipse entries, which is relevant both to the dating
  disagreements and to whether 卷47 is complete.

### Freeze discipline (item 1 of the brief): mostly sound
- FREEZE.md was committed in 8916715915 with the engine and tests only. No parser, no raw data, no results.
- FREEZE.md in the working tree is identical to commit 7986f4a96d. Its only changes are the appended amendments.
- A1–A3 are disclosed. A3 was triggered by a misfit, but it is independently justified by 卷10 (verified).
- The exceptions are MAJOR 5 (an undisclosed Path B change) and MAJOR 2 (a type rule applied by default rather than
  by the frozen definition).
- The FREEZE timestamp "~09:05Z" does not match the commit time (08:52 −0500 = 13:52Z) in any obvious way. Clarify.

### What holds
- The astronomy is right: Delta-T sign, topocentric parallax, the horizon rule, the magnitude definition, the ±2-day
  window and the global criterion. Every class was reproduced by an independent engine.
- The 19 (really 18) plain-entry misfits are real eclipses invisible from Kaesong and from all of Goryeo. They are
  not artefacts of Delta-T (16, or 15, robust over ±1 h).
- The odds of being a real eclipse by chance are tiny (p ≈ 4e-12; conditioning on non-visibility makes it smaller).
- All 4 "當食不食" entries and all 3 元告 entries are E. Of the 12 "不見" entries, 5 are E.
- Dates, reign years and parsing are reliable.
- The conclusion "predictions entered as eclipses, not observations" follows. Only the attribution ("Goryeo's own",
  "mostly not copies") must be weakened and split by era. That is why these are MAJOR findings and not FATAL ones.

VERDICT: PASS
