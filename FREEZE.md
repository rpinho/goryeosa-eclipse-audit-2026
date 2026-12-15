# FREEZE — Goryeosa solar-eclipse records vs the sky over Kaesong

Frozen 2026-12-15 ~09:05Z, before any astronomical computation on the target records.
Disclosure: before freezing I read the raw Wikisource text of 高麗史 卷47 (format only, to design the parser) and
the prior-art reports (PRIOR_ART.md). No visibility, date or eclipse computation was run on any Goryeosa record.
Any later change to this file is an amendment, listed at the bottom with its reason.

## Question (one sentence)
Of the solar eclipses the Goryeosa (高麗史, 卷47 天文一) records for 918–1392, how many could not have been seen
from the capital Kaesong on their recorded date under any accepted Delta-T, and do the misfits look like
misdates (no eclipse at all), predictions/copies (a real eclipse visible elsewhere), or Delta-T error?

Target headline form: "N of M Goryeo eclipse records could not have been seen from Kaesong under any Delta-T within
+-3 sigma (and +-1 h) of the Morrison-Stephenson-Hohenkerk 2021 model; X of them were real eclipses seen only
elsewhere, Y had no eclipse anywhere on Earth."

## Data
- Records: 高麗史 卷四十七 志第一 天文一, section 日薄食、暈、珥及日變 only, Chinese Wikisource
  (revid 2150602, fetched 2026-12-15, CC BY-SA 4.0; text public domain). Every sentence containing 日食 or 日當食
  or 日有食 is a record. Comparison lists: 宋史 卷52 日食 (revid 14169776), 金史 卷20 (14171333),
  元史 卷48 (14171649), same licence.
- Ephemeris: JPL DE441 part-1 (NAIF). Delta-T: Stephenson-Morrison-Hohenkerk 2016 + 2020 addendum spline
  (Skyfield 1.55 bundled Table S15.2020; equals HMNAO hmnao_a_2021 within 5 s); sigma = HMNAO UT1-ERR column.
- Independent cross-check: NASA Five Millennium Canon (5MCSEcatalog.txt, Espenak & Meeus).

## Record types (from the text, before any computation)
- observed: 日食 / 日食旣 / 日有食之 with no qualifier below.
- clouded: 當食 + (陰雲|隂雲|密雲|天陰|天隂|雨) 不見, or 日食 ... 不見 — predicted, not seen because of weather.
- failed: 當食不食 / 不果食 / 不食 — predicted, did not occur.
- announced: 元告 / 元來告 — announced by the Yuan court (kept separate whatever else the sentence says).
The headline counts use observed records only. Other types are reported separately.

## Date conversion
- Path A (primary): sanmiao 0.2.12 (D. P. Morgan, MIT), cjk_date_interpreter on "高麗<king><year>年<month>月<ganzhi>",
  Goryeo calendar stream. King names exactly as the section headings (忠肅王後/忠惠王後 = second reigns; 辛禑 = 前廢王).
- Path B (cross-check): Goryeo reign year -> Julian year from sanmiao ruler_table (year 1 = emp_start_year), month
  from my own astronomical lunisolar reconstruction (true new moons, mean major terms, UTC+8 day), ganzhi
  located in the reconstructed month (+-1 month). Disagreements between A and B are listed, not silently resolved.
- Year numbering astronomical; JDN of the civil day; ganzhi index = (JDN + 49) mod 60.
- Sentence carrying: a record without a king name takes the king of its heading; a sentence without a year takes
  the previous year in the same paragraph; without a month, the previous month.

## Eclipse matching and visibility
- Conjunction: the geocentric new moon whose Kaesong local civil date is within record JDN -2 .. +2.
  None -> class D (date not at a new moon).
- Eclipse anywhere: min geocentric Sun-Moon separation < pi_moon - pi_sun + s_moon + s_sun (tested: 224 eclipses
  in 2001-2100, the NASA canon count). No -> class N.
- Place: Kaesong 37.97 N, 126.55 E (Manwoldae palace), height 0.
- Visible: maximum eclipse magnitude (fraction of the solar diameter covered, topocentric) over the times when the
  Sun's geometric centre altitude > -0.8333 deg, sampled every minute within +-8 h of conjunction, >= m_min.
  Primary m_min = 0.05 (lenient, so "invisible" is conservative). Sensitivity: m_min = 0 (any contact) and 0.15.
- Delta-T band: nominal +- 3 sigma (HMNAO); robustness band nominal +- 3600 s (grid every 5 s within 3 sigma,
  every 60 s within +-3600 s). A record is V if visible anywhere in the 3-sigma band; E if an eclipse occurred
  on Earth but it is invisible at Kaesong over the whole band. E records also reported for the +-1 h band.
- Classes: V visible at Kaesong; E real eclipse, not visible at Kaesong; N no eclipse anywhere; D date not at a
  new moon; U date not resolvable.
- Misfit = E, N or D among observed records.

## Copy / prediction test (descriptive, no threshold)
- For each observed record, does a record in the Chinese list of the overlapping dynasty (Song 960-1279, Jin
  1115-1234, Yuan 1260-1368) fall on the same JDN (+-1)? Compare the match rate of E records with V records
  (Fisher exact). Also: is each E record visible (m>=0.05) at the contemporary Chinese capital (Kaifeng
  34.79N 114.35E to 1127; Lin'an/Hangzhou 30.25N 120.17E 1127-1279; Jin Zhongdu/Yuan Dadu 39.90N 116.40E
  1153-1368)?
- For clouded/failed/announced entries: class (V/E/N/D) reported per type.

## Controls (must pass before the target results count)
- P1 engine: 2017-08-21 Madras OR total, 1999-08-11 Munich total, 2017 Sydney invisible, 224 eclipses 2001-2100.
  Historical: 763 BC Jun 15 at Assur (35.46N 43.26E) magnitude >= 0.95; 136 BC Apr 15 at Babylon
  (32.55N 44.42E) magnitude >= 0.99. 709 BC Jul 17 at Qufu reported, not required (disputed; Hayakawa et al. 2025).
- P2 calendar: Path A and Path B agree on >= 90% of records; records written with 朔 land on day 1 (+-1) of the
  reconstructed month in >= 90% of cases.
- P3 cross-engine: every class V/E conjunction is in the NASA canon on the same date (+-1 day), and every N
  conjunction is absent from it.
- N1 lunation shift: each observed record moved by a random non-zero whole number of lunations (|k| <= 120;
  20 draws per record, seed 1215). Their visible fraction must agree with the base rate (fraction of all new moons
  918-1392 visible at Kaesong) within 3 binomial sigma.
- N2 day shift: records moved by a random 3..14 days either way: visible fraction must be 0.
If a control fails, the target results are not reported as findings until the failure is explained and fixed
(disclosed as an amendment).

## Not claimed
- No claim about which calendar system produced a prediction, unless the text says so.
- No claim that an E record was copied from China unless the copy test shows a same-day Chinese record.

## Amendments (2026-12-15, after the first run; details in REPORT.md)
- A1: P1 Assur 763 BC magnitude 0.9498 < 0.95 (fail by 0.0002). Not retuned; disclosed. Totality passed north of
  Assur (Guzana 1.012). The required Babylon 136 BC anchor and all modern engine tests pass.
- A2: N2 as frozen failed 3/580 through the +-2 day matching window (record 1 day off its new moon shifted 3 days; a
  D record shifted onto its true new moon). Amended N2 = shifts of 5-14 days from the record's own new moon: 0/570.
- A3: sanmiao ruler_table puts 宣宗 year 1 in 1083; Goryeosa 卷10 gives (甲子)元年 = 1084. Overridden in
  src/resolve.py (YEAR1_OVERRIDE); G028 moves D -> V. Regression test added.
- Added after the freeze (exploratory, labelled as such): E-reason split, century table, misdate single-edit search,
  the 1358 Jeolla check.
- A4 (referee R1 MAJOR 2): G091 「日官奏曰：『日當食。』停宴會」 has no 日食; the frozen type list had no class for
  "當食, outcome not stated" and the parser defaulted it to observed. New type `predicted`; observed n = 115 (was 116),
  observed E = 18 (was 19). Regression test added.
- A5 (referee R1 MAJOR 5): after the freeze, Path B's `resolve_record` was fixed (months 11/12 were searched in the
  previous lunar year; regression test `test_resolve_month_11_12_belong_to_same_lunar_year`). P2's 135/135 depends on
  that fix; Path A (primary) does not. Also: Path A reads sanmiao's lunar_table_dump.csv and ruler_table.csv directly
  (with a +-1 month fallback) rather than calling cjk_date_interpreter as this file said; and Paths A and B share the
  reign-year table, so P2 does not test reign years (the 朔-on-day-1 rate and the Chinese same-day matches do).
- A6 (referee R1 MAJOR 3, MINOR 8): Chinese lists: a month written without 月 before a ganzhi is now read as a month
  (金史 正大五年十二庚子朔 -> 1228-12-28, which matches G075); ganzhi outside the stated month (+1 day) are flagged and
  not matched. Chinese capitals now follow each court (Song Kaifeng/Lin'an; Jin Huining/Zhongdu/Kaifeng; Yuan
  Shangdu/Dadu). The frozen copy test is still reported, but it is confounded (visible eclipses are shared because
  both courts saw them), so a post-freeze base-rate version (src/copy_baseline.py) split by era is the one interpreted.
- A7: the header time "~09:05Z" is wrong: FREEZE.md was committed 2026-12-15 08:52 -0500 = 13:52Z (8916715915); STATUS.md
  times before this note are US Eastern local time, not Z.
- A8 (referee R2): (1) the peninsula grid in src/extras.py reported only its peak cell; it now reports every cell
  >= 0.05 and eight named sites. G085 is visible over the north of the peninsula (116/260 cells, 38.5N and north), so
  the headline now says 16 of 18 are invisible across the peninsula and at Chinese capitals. (2) Goryeosa 卷50 names
  the calendar (宣明曆; 授時曆 eclipse method not transmitted), so the "Not claimed" exception applies and REPORT cites
  it; the Xuanming method itself is not tested. (3) Chinese entries marked 朔 that land off day 1 or 2 (or the last
  day / day after) of the month are flagged `shuo_not_at_month_start` and not matched (金 大定23年11月壬午, day 21);
  flagged and dropped: 宋 開寶3年4月辛酉, 乾興1年7月甲子 (ganzhi_not_in_month), 金 大定23年11月壬午. Copy-test numbers
  unchanged. (4) `sun_alt_at_max` is now the Sun's altitude at greatest eclipse ignoring the horizon when nothing is
  visible (was sample 0); no class changes. (5) Added after the freeze, exploratory: the 19% base rate and binomial,
  the peninsula grid, the Ganghwa comparison (E-class records only), the 既 analysis, the 1322 night detail, the
  north-only null and the era / type Fisher contrasts.
