# Which eclipses in the Goryeosa could nobody in Kaesong have seen?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25245090.svg)](https://doi.org/10.5281/zenodo.25245090)

The question: the Goryeosa (高麗史, 卷47, compiled 1451) lists the solar eclipses of the Goryeo kingdom, 1012–1391. Which
of them don't match the sky that was actually visible from the capital, Kaesong, on that date? And what do the misfits
say: misdated records, a wrong Delta-T, or predictions copied from somewhere else?

I parsed 135 dated eclipse entries from the text, converted their lunisolar dates in two independent ways, and
computed the local eclipse for each with JPL DE441 and the Stephenson–Morrison–Hohenkerk Delta-T across its ±3σ band.
`FREEZE.md` fixed the visibility rule, the classes and the controls before any record was computed. Changes after
that are amendments A1–A8 in the same file.

![timeline](results/goryeosa_eclipses.png)

## What we found

**18 of the 115 entries written as a plain "日食" (an eclipse) could not have been seen from Kaesong.**

- That holds anywhere in the ±3σ Delta-T band. 15 of the 18 stay invisible even with a Delta-T error of a full hour.
- All 18 were real eclipses somewhere else on Earth that day. A random wrong date hits a real eclipse only 19% of the
  time (p = 2e-11, exploratory), so these are not random misdates.
- 16 of the 18 were also invisible over the whole peninsula and at the Chinese capitals. I read those as predictions
  entered as eclipses.
- Exploratory: the other two may be borrowed observations. G075 (1228) was visible at the Jin capital Kaifeng.
  G085 (1301) was visible at the Yuan capital Dadu and over northern Korea, but not at Kaesong.
- The Goryeosa itself says why (卷50): Goryeo computed eclipses with the old Tang Xuanming calendar to the end of the
  dynasty, and its eclipse times "did not agree with the sky" (不合於天).
- By era:

  | Era | Plain misfits also invisible in China | Same eclipse in the Chinese court's list | Expected by chance |
  |---|---|---|---|
  | 1012–1259, Song and Jin | 12 | 0 | 0.6 |
  | 1260–1367, Yuan | 4 | 3 | 0.12 (p 6e-5 to 2e-3, depending on the null) |

  The difference between the eras has Fisher p = 0.007. So the late misfits look like Yuan predictions, sent at the
  time or filled in from the 元史 when the Goryeosa was compiled. This test can't tell those two apart.
- The entries the text itself marks as predictions are all real eclipses invisible from Kaesong: "should have
  eclipsed but did not" (當食不食) 4 of 4, "an eclipse is due" (當食) 1 of 1, Yuan announcements (元告) 3 of 3.
- Exploratory: three of the four entries with no eclipse near their date have a one-character fix. One, G103, is
  confirmed by the Goryeosa's own annals (卷32 reads 辛未).

## What this is and isn't

- "Observed" is a category of the text, an entry with no qualifier. The Goryeosa doesn't say who saw what.
- The calendar attribution comes from the Goryeosa's own words, not from a test of the Xuanming method. That method is
  printed in 卷50, so the test can be done. The Liao calendar is not tested.
- The copy test covers only the Song, Jin and Yuan treatise lists, and those lists miss some predictions.
- Controls, including two that failed and are disclosed:
  - Babylon 136 BC total eclipse: pass. Assur 763 BC: magnitude 0.9498 against the frozen 0.95, a fail by 0.0002 (A1).
    Totality passed just north of Assur.
  - Day-shifted records as frozen: 3 of 575 visible, a fail caused by the date-matching window (A2). Amended version:
    0 of 565.
  - Lunation-shifted records: pass. NASA Five Millennium Canon: 133 of 133 agree.
  - Two blind re-implementations (astropy; the first referee's own ERFA engine): 135 of 135 classes agree.
- It is not peer-reviewed. A blind AI referee (Claude, clean room) checked it in two rounds: PASS with 6 major
  findings, then PASS with 2 major and 9 minor findings. All are fixed and disclosed. Its reports and my responses are
  in `referee/`.
- Prior work is in `PRIOR_ART.md`. Nothing here claims to be the first look at these records.

All numbers, the method and the controls are in `REPORT.md`.

## Reproduce

```
uv venv .venv && uv pip install --python .venv/bin/python skyfield numpy scipy sanmiao==0.2.12 matplotlib pytest astropy
./fetch_data.sh
export OMP_NUM_THREADS=2
.venv/bin/python -m pytest -q tests
.venv/bin/python src/build_chinese.py && .venv/bin/python src/audit.py && .venv/bin/python src/controls.py all
.venv/bin/python src/copy_baseline.py && .venv/bin/python src/extras.py && .venv/bin/python src/figure.py
```

A fresh checkout reproduces every file in `results/` byte for byte, and all 26 tests pass. `copy_baseline.py` peaks near
1.8 GB of memory, mostly the memory-mapped DE441 file.

## Files

`REPORT.md` (method, results, controls, amendments, limits), `FREEZE.md` (the frozen plan and amendments A1–A8),
`PRIOR_ART.md`, `src/`, `tests/`, `results/`, `independent_check/` (the blind astropy re-implementation),
`data/raw/` (the Wikisource pages used), `referee/`.

## Credits

AI agents (Claude) did the analysis; I directed it. Texts: Chinese Wikisource (CC BY-SA 4.0) for the 高麗史, 宋史, 金史
and 元史. Calendar tables: sanmiao (D. P. Morgan). Ephemeris: JPL DE441 (Park et al. 2021) via Skyfield. Delta-T:
Stephenson, Morrison & Hohenkerk 2016 and Morrison et al. 2021; HMNAO hmnao_a_2021. NASA Five Millennium Canon
(Espenak & Meeus 2006).
