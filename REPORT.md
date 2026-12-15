# Goryeo's eclipses that nobody in Kaesong could have seen

**Headline.** The Goryeosa (高麗史, 卷47) lists 115 solar eclipses for 1012–1391 written plainly as "日食" (an
eclipse). 18 of them could not have been seen from the capital, Kaesong, under the Morrison–Stephenson–Hohenkerk
Delta-T anywhere in its ±3σ band. 15 of the 18 stay invisible even if Delta-T is off by a full hour (about 240σ), so a
Delta-T error does not explain them. All 18 were real eclipses somewhere else on Earth that day. A random wrong date
hits a real eclipse only 19% of the time (exploratory, p = 2e-11), so they are not random misdates.

16 of the 18 were also invisible across the whole peninsula and at the Chinese capitals (exploratory grid). Those 16
are best read as predictions entered as eclipses. The other two may be borrowed observations:
- G075 (1228) was visible at the Jin capital Kaifeng (magnitude 0.37), and the Jin list records it.
- G085 (1301) was visible at the Yuan capital Dadu (0.12) and over the northern half of the peninsula, from 38.5 N
  north (Pyongyang 0.07, Hamhung 0.09, Uiju 0.11), but not at Kaesong (0.04). The Yuan list records it.

The Goryeosa says where its predictions came from. 卷50 (曆志 preface) says Goryeo made no calendar of its own and
used the Tang Xuanming calendar (宣明曆, 822). Under 忠宣王 it adopted the Yuan Shoushi calendar (授時曆), but the
method did not come with it, so for eclipses it kept the old Xuanming technique, whose eclipse times "did not agree
with the sky" (不合於天), to the end of the dynasty. The misfits fit that text, split by era:
- **Before 1260, 13 entries.** 12 of them were invisible at Chinese capitals too, and none of those 12 is in the Song
  or Jin lists (0.6 expected by chance). That fits Goryeo computing them with the Xuanming method rather than
  copying Song or Jin predictions. I have not tested the Xuanming method itself; 卷50 prints it, so that test is possible.
- **After 1260, under the Yuan, 5 entries.** 3 of the 4 that were also invisible at Dadu are the same eclipses the
  Yuan court put in its own list (0.12 expected; p from 6e-5 to 2e-3 depending on the null). Before 1260 the same
  share is 0 of 12 (Fisher p = 0.007 for the contrast). Since 卷50 says Goryeo could not compute eclipses with the
  Shoushi method, these look like Yuan predictions. They reached the Goryeosa either at the time, by announcement, or
  when the 1451 compilers filled gaps from the 元史 (G107 quotes 《元史》 directly). This test can't tell those apart.

The Goryeosa's own prediction entries show the same thing. These were all real eclipses that could not be seen from
Kaesong:
- every entry saying the Sun "should have been eclipsed but was not" (當食不食): 4 of 4;
- the one bare "an eclipse is due" (當食): 1 of 1;
- every Yuan announcement (元告): 3 of 3. 2 of the 3 are in the Yuan list; G117 (1352) is not, so the Yuan list
  misses some Yuan predictions.

Of the 11 eclipses excused by weather ("clouds" or "rain, not seen"), 4 could not have been seen from Kaesong at all.
2 of those 4 stay invisible even with a ±1 h Delta-T shift. One more entry says only "隱不見" ("hidden, not seen"); that
eclipse happened while the Sun was below Kaesong's horizon.

![timeline](results/goryeosa_eclipses.png)

## What was done
- **Records.** 高麗史 卷四十七 天文一, section 日薄食、暈、珥及日變, from Chinese Wikisource (revid 2150602, CC BY-SA 4.0;
  the text is public domain).
  - A regex parser (`src/parse_records.py`) finds 135 dated eclipse events. The referee checked them by eye against
    the raw text: none missed, none invented.
  - The chapter's own summary says "日食一百三十二" (132 eclipses in 475 years). That figure is the compilers'
    summary and is not reproduced exactly. 135 minus the 3 Yuan announcements gives 132.
  - Types (frozen, plus `predicted` from amendment A4):

    | Type | Entries | What the text says |
    |---|---|---|
    | observed | 115 | 日食, eclipse, with no qualifier |
    | clouded | 12 | not seen: 11 because of weather, 1 "hidden" |
    | failed | 4 | 當食不食, should have eclipsed but did not |
    | predicted | 1 | 當食, an eclipse is due, no outcome stated |
    | announced | 3 | 元告, announced by the Yuan court |
- **Dates.** Two independent paths:
  - Path A reads the Goryeo calendar tables of sanmiao 0.2.12 (D. P. Morgan, MIT licence) directly.
  - Path B is my own astronomical lunisolar reconstruction.

  They agree on 135 of 135 records, after the fix in A5. Both paths share one reign-year table, so that agreement
  does not test reign years. Two other checks do:
  - 127 of the 130 entries marked 朔 (first day of the month) land on day 1 of the stated month. A wrong year would do
    that about 1 time in 30.
  - Same-day matches with the Yuan list line up, for example 忠惠王後4年 = 至正3年 = 1343.

  A3 corrects sanmiao's first regnal year of 宣宗 to 1084. The Goryeosa (卷10) heads 1084 as (甲子)元年.
- **Sky.**
  - Ephemeris: JPL DE441 through Skyfield.
  - Delta-T: the S15.2020 spline (Stephenson, Morrison & Hohenkerk 2016 plus the 2020 addendum). It agrees with the
    HMNAO hmnao_a_2021 table within 10 s at the table nodes, and within about 16 s against a linear interpolation of
    the table between nodes.
  - σ: the table's UT1-ERR column, 15 s for 1000–1400.
  - Magnitude: topocentric, sampled every minute. "Visible" means magnitude ≥ 0.05 while the Sun's centre is above
    −0.8333°.
  - Place: Kaesong, 37.97 N 126.55 E. Using Ganghwa Island instead (the court's seat in 1232–70) changes no
    magnitude of an E-class record by more than 0.0064 (exploratory; computed for the 31 E-class records only).
- **Classes.**
  - V: visible from Kaesong.
  - E: a real eclipse on Earth, but not visible from Kaesong anywhere in the ±3σ Delta-T band.
  - N: no eclipse anywhere at that new moon.
  - D: the date is not within 2 days of a new moon.

## Results
Observed-type entries (n = 115), by visibility threshold m:

| Class | m ≥ 0 (any contact) | **m ≥ 0.05 (primary)** | m ≥ 0.15 |
|---|---|---|---|
| V: visible from Kaesong | 94 | **93** | 88 |
| E: real eclipse, not visible from Kaesong | 17 | **18** | 23 |
| N: no eclipse anywhere | 2 | **2** | 2 |
| D: date not at a new moon | 2 | **2** | 2 |

Other types (V / E):
- clouded: 7 V / 5 E. The 5 E are 4 of the 11 weather excuses plus G065, "hidden".
- failed: 0 / 4.
- predicted: 0 / 1.
- announced: 0 / 3.

- **E entries are real eclipses, not random misdates (exploratory, post-freeze).**
  - 1,141 of the 5,875 new moons between 918 and 1392 (19.4%) had an eclipse somewhere on Earth.
  - Of the 20 dated misfits (E + N), 18 are real eclipses: binomial p = 2e-11.
  - Each E date is also internally consistent: its ganzhi falls on day 1 of the stated month.
- **Why they were invisible.**
  - For 13 of the 18, Kaesong was outside the zone where the eclipse could be seen at all.
  - For the other 5, the eclipse happened while the Sun was below Kaesong's horizon. Example: 1322 Dec 9
    (忠肅王9年11月甲午; exploratory detail), magnitude 1.005 at Kaesong's position at 18:24 local mean time, with the Sun 19° below the
    horizon.
- **Elsewhere on the peninsula (exploratory, post-freeze).** On a grid over the whole peninsula (33.0–42.5 N,
  124.5–130.5 E, 0.5°, 260 cells), 16 of the 18 reach magnitude 0.05 nowhere. The other two:
  - G085 (1301) reaches 0.05 in 116 of 260 cells, all from 38.5 N north: Pyongyang 0.071, Hamhung 0.095, Uiju 0.108,
    Kaesong 0.039, Ganghwa 0.033. An observer in the north could have seen it.
  - G116 (1350) reaches 0.05 only in 7 cells at 33.0–33.5 N, at sea south-west of Jeju (Jeju itself 0.039).

  An earlier draft said G085 reached 0.05 only at a grid corner in Liaodong, and that referee R1 found the same. Both
  were wrong: the script kept only the peak cell. Referee R2 caught it; the script now reports the visible area and
  eight named sites (`results/extras.json`).
- **Copy test as frozen.**
  - E entries with a same-day entry in the Song, Jin or Yuan lists: 5 of 18. V entries: 79 of 84 (Fisher p = 6e-9).
  - This test is confounded. An eclipse visible at Kaesong is usually visible in north China too, so both courts
    recorded it: 91–95% of eclipses visible at both places are in a Chinese list.
  - So the contrast measures "visible in China", not copying.
- **Copy test with a base rate (post-freeze, `src/copy_baseline.py`).** The comparison set is all eclipses
  1012–1367 that were invisible both at Kaesong and at the contemporaneous Chinese capital(s). Chinese entries in this
  set are themselves predictions. The question is how many Goryeosa entries share a day with a Chinese list entry,
  against chance (hypergeometric).

  | Era | Eclipses invisible at both | In a Chinese list | Goryeosa, all types: shared / expected / p | Goryeosa, plain entries: shared / expected / p |
  |---|---|---|---|---|
  | 1012–1259 Song/Jin | 520 | 25 (4.8%) | 21 entries: 4 / 1.0 / 0.014 | 12 entries: 0 / 0.6 / 1.0 |
  | 1260–1367 Yuan | 206 | 6 (2.9%) | 7 entries: 4 / 0.20 / 7e-6 | 4 entries: 3 / 0.12 / 6e-5 |

  - The uniform null treats every invisible eclipse as equally likely to be predicted. No East-Asian method predicts
    deep-southern eclipses, so I also ran a north-only null (Moon north of the Sun at greatest eclipse; referee R2's
    suggestion). Yuan era, plain entries: 2 of 2 shared, 0.095 expected, p = 1.7e-3; all types 3 of 5, p = 4e-4.
    Song/Jin era, plain entries: 0 of 8, 0.63 expected. So the Yuan p-value lies between 6e-5 and 2e-3, depending on
    the null.
  - "0 of 12" before 1260 is uninformative on its own (P = 0.55 under the null). The informative number is the
    contrast between eras: plain entries shared 3 of 4 after 1260 against 0 of 12 before, Fisher p = 0.007.
  - Before 1260 the only shared entries are prediction-type entries in the Goryeosa: G007 and G041 (failed), G014
    and G032 (clouded). How the Chinese lists carry them varies: G032 is a plain 「壬子朔，日有食之」 in the Song list;
    G041 is 陰雲不見 in the Song list and a plain 「癸未朔，日食」 in the Jin list. Before 1260, prediction-type
    entries share with the Chinese lists more often than plain E entries do: 4 of 9 against 0 of 12, Fisher p = 0.02.
    That points to some Song prediction reaching Goryeo, or to methods that agreed on these four. The data can't tell
    which.   - After 1260, three plain misfits, G102 (1304), G109 (1322) and G116 (1350), are the same invisible-at-Dadu eclipses
    the Yuan list records.
  - The test covers only these treatise lists. G117, a Yuan announcement missing from the Yuan list, shows those lists
    are incomplete. It does not cover the Liao, or Chinese predictions that never reached these lists.
- **By century (exploratory).** E entries: 1000s 3 of 23 entries, 1100s 7 of 33, 1200s 5 of 30, 1300s 3 of 29.
- **Stories the sky confirms.**
  - 1144 Jan 7 (G041, "should have eclipsed, did not"): a magnitude 0.80 eclipse happened just below Kaesong's horizon.
  - 1320 Feb 10 (G107): the Yuan announced an eclipse, Goryeo's officials waited in plain robes, and "不食" (it did not
    come). At Kaesong it reached only magnitude 0.04.
  - 1358 (G122): an astronomer reported "overcast, not seen" and was nearly punished. He was spared because people in
    Jeolla had seen the eclipse. The sky agrees: magnitude 0.22 at Kaesong, 0.25 at Jeonju and 0.27 at Naju.
  - 1201 (G065), "hidden, not seen": magnitude 0.48 at Kaesong's position, with the Sun below the horizon.
- **Eclipses marked 既 (total; exploratory).** All 5 are V, with magnitudes 0.78–0.99 at Kaesong. None was total there. The
  referee reports that Ahn Sang-Hyun (2008, JAKO200805441021605) already found that 日食既 records are often not total.
  I have not read that paper.
- **Misdates (exploratory, not frozen; the search allowed ±1 year).** Three of the four N/D entries have a one-edit
  correction to an eclipse visible from Kaesong:
  - G004 (1019): 壬午 → 戊午, same month, magnitude 0.39.
  - G103 (1306): 癸未 → 辛未, same month, magnitude 0.40. The 世家 (高麗史 卷32, Wikisource revid 2150550) reads
    「三月，辛未朔，日食」, so the 天文志 entry has a copying error. Referee R1 reports 高麗史節要 also reads 辛未; I
    have not checked that.
  - G062 (1195): month 1 → month 3, same ganzhi, magnitude 0.43.

  G120 (1357) needs two edits (year 6 → 7 and 甲辰 → 戊辰), which would make it a duplicate of G121.

## Controls
| Control | Result |
|---|---|
| P1, modern engine: 2017 Oregon total at 17:20 UT; 1999 Munich total; 2017 invisible from Sydney and Beijing; 224 eclipses in 2001–2100 (the NASA canon count) | pass (pytest) |
| P1, historical: 136 BC Apr 15 total at Babylon | pass, magnitude 1.0105 |
| P1, historical: 763 BC Jun 15 at Assur, magnitude ≥ 0.95 | **fail by 0.0002**: 0.9498, and 0.970 within 3σ. Totality passed north of Assur: Nineveh 0.979, Guzana 1.012 (A1) |
| 709 BC at Qufu (not required) | 0.9935 |
| P2, calendar: Path A and Path B agree ≥ 90%; 朔 entries on day 1 ≥ 90% | 100% (after A5); 97.7% |
| P3, NASA Five Millennium Canon: every V/E new moon is in the canon, every N new moon is not | 133 of 133 agree |
| N1: records shifted by random whole lunations (2,260 draws), visible rate equals base rate | 2.61% vs 2.99%, z = −1.07, pass. Real records: 81% visible |
| N2 as frozen: shifts of 3–14 days give 0 visible | **fail, 3 of 575**: artefacts of the matching window (A2) |
| N2 amended: shifts of 5–14 days from the record's own new moon | 0 of 565, pass |
| Blind re-implementation 1 (lane subagent): astropy 8.0.3 + DE441, its own Delta-T reader and new-moon finder, given only the 135 dates | 135 of 135 classes agree at nominal Delta-T; largest magnitude difference 0.001 (`independent_check/`) |
| Blind re-implementation 2 (referee R1): jplephem + ERFA, its own light-time, aberration, horizon and global criterion | 135 of 135 classes agree; largest magnitude difference 0.0054 |
| Fresh checkout (`git archive`, new venv) | all 7 result files (audit CSV, summary, controls, copy baseline and its table, extras, Chinese records) reproduce byte for byte after the R1 fixes; 26 of 26 tests pass |

The two blind re-implementations are the real cross-engine checks. P1 has no dated anchor in 1000–1400, and N1 mostly
confirms that the engine reproduces its own base rate.

## Amendments (post-freeze, disclosed; full text in FREEZE.md)
- **A1.** P1 at Assur missed by 0.0002; not retuned.
- **A2.** N2 interacted with the matching window; amended to shift from each record's own new moon.
- **A3.** sanmiao's first regnal year of 宣宗 corrected to 1084, following the Goryeosa (卷10).
- **A4.** G091, which says only that an eclipse is due (當食), is typed `predicted`, not observed.
- **A5.** A Path B fix after the freeze (months 11 and 12); the Path A implementation detail; the reign-year table
  shared by both paths.
- **A6.** Chinese lists: a month written without 月; a check that each ganzhi falls in its month; the capital of each
  court; the copy test rerun against a base rate.
- **A7.** The freeze timestamp: 13:52Z, commit 8916715915.
- **A8.** Referee R2 fixes: the peninsula grid now reports visible area (G085 corrected); Chinese entries marked 朔
  that land off day 1 ± 1 are flagged and dropped (金 大定23年11月壬午, day 21); `sun_alt_at_max` is now at greatest
  eclipse ignoring the horizon; post-hoc analyses labelled exploratory; north-only null and era contrasts added.

## Limits
- "Observed" is a category of the text, an entry with no qualifier. The Goryeosa does not say who saw what.
- Magnitude 0.05 is a lenient limit. It may count tiny eclipses as V, so the E count errs low.
- The calendar attribution comes from the Goryeosa's own 卷50, not from a test of the Xuanming method. That test is
  the obvious next step. The Liao calendar is not tested either.
- Shared entries after 1260 could be contemporaneous transmission or compile-time back-fill from the 元史; this audit
  can't separate the two.
- The dates rely on sanmiao's Goryeo calendar stream, checked against my reconstruction. Both could share errors where
  the historical calendar differed from astronomy.
- Ahn Sang-Hyun (2008) on 日食既 is cited from referee R1; I have not read it.
- Prior art is in PRIOR_ART.md. I saw Stephenson's Koryosa paper (Highlights of Astronomy) as an abstract only.
  Nothing here claims to be the first look at these records. What is new is the open, reproducible audit: Delta-T
  bands, explicit classes, the text's own prediction entries, a copy test against a base rate split by era, and two
  independent re-implementations.

## Reproduce
```
uv venv .venv && uv pip install --python .venv/bin/python skyfield numpy scipy sanmiao==0.2.12 matplotlib pytest astropy
./fetch_data.sh   # DE441 part 1 and DE440s (NAIF), hmnao_a_2021 (IERS/HMNAO), 5MCSEcatalog.txt (NASA); data/raw/*.json (Wikisource) are bundled
export OMP_NUM_THREADS=2
.venv/bin/python -m pytest -q tests
.venv/bin/python src/build_chinese.py && .venv/bin/python src/audit.py && .venv/bin/python src/controls.py all
.venv/bin/python src/copy_baseline.py && .venv/bin/python src/extras.py && .venv/bin/python src/figure.py
.venv/bin/python independent_check/indep.py   # optional blind cross-check
```
`copy_baseline.py` peaks near 1.8 GB resident memory, mostly the memory-mapped 1.6 GB DE441 file; `audit.py` about
270 MB.

## Sources
- Chinese Wikisource (zh.wikisource.org), CC BY-SA 4.0; the classical texts are public domain. Revisions used:
  高麗史/卷四十七 (2150602), 卷十 (2150588), 卷三十二 (2150550), 卷五十 (2153168); 宋史 (維基文庫點校本)/卷052
  (14169776); 金史 (維基文庫點校本)/卷20 (14171333); 元史 (維基文庫點校本)/卷048 (14171649).
- JPL DE441 (Park et al. 2021, AJ 161:105). Skyfield (Rhodes).
- Stephenson, Morrison & Hohenkerk 2016, Proc R Soc A 472:20160404; Morrison et al. 2021, Proc R Soc A 477:20200776;
  HMNAO/IERS hmnao_a_2021.
- NASA Five Millennium Canon of Solar Eclipses (Espenak & Meeus 2006).
- sanmiao (D. P. Morgan, MIT).
