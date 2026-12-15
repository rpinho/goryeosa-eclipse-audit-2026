# PRIOR ART (checked 2026-12-15, before freezing)

## Delta-T and the eclipse method
- Stephenson F.R. 1997, *Historical Eclipses and Earth's Rotation*, CUP. Record-by-record critique of Babylonian,
  Chinese, Japanese, Korean, Arab and European eclipses.
- Stephenson, Morrison & Hohenkerk 2016, Proc R Soc A 472:20160404, doi:10.1098/rspa.2016.0404 (CC BY). Spline Delta-T
  720 BC-AD 2015; data tables on figshare doi:10.6084/m9.figshare.c.3579767. 111 timed Chinese records 434-1280.
- Morrison, Stephenson, Hohenkerk & Zawilski 2021, "Addendum 2020", Proc R Soc A 477:20200776,
  doi:10.1098/rspa.2020.0776. Table with UT1 uncertainty published by IERS/HMNAO as hmnao_a_2021 (used here):
  sigma ~180 s at 720 BC, 90 s at AD 0, 25 s at AD 800, 15 s for 1000-1600.
- Stephenson, Morrison & Hohenkerk 2018, J Hist Astron 49, doi:10.1177/0021828618789850: Chinese treatise eclipses
  mostly recorded at the capital; some annals entries came from remote regions.

## Chinese official histories (already done; this lane does not redo them)
- Dubs 1938-55 and Pankenier 2012 (JAHH 15:200-212): Han records mostly real observations, errors mostly scribal,
  some seen away from the capital.
- Liu Ciyuan 2004, Arch Hist Exact Sci 59:157, doi:10.1007/s00407-004-0079-4: computer-readable table of 938 Chinese
  records (paywalled). Han & Qiao 2009, Sci China G 52:1639.
- ayoblock/CalcEclipses (GitHub, MIT, Nov 2026, popular-science, asks not to be cited academically): Han, Jin, Tang,
  Song records vs NASA canon at one capital, one Delta-T, no uncertainty band, no cause labels, no Korea.
- Steele 1998, 2000 (predicted vs observed times).

## Korea and Japan
- Stephenson, "Eclipse records in early Korean history: the Koryosa" (Highlights of Astronomy; abstract only seen).
- Park Changbom & La Dai-Le 1994 (J Korean Hist Sci Soc 17:167): Samguk sagi eclipses fit best outside the
  peninsula; Lee Ki-Won 2008 (JKESS 29:408) re-test; Yang Hong-jin 2018-19.
- Yoshida 2020 (Time Studies 11:19): many Japanese eclipse records were predictions, accuracy fell after the
  Xuanming calendar. Tanikawa & Soma 2008; Soma, Ueda & Tanikawa 2012.
- Hayakawa, Soma & Li 2026 (arXiv:2604.06705, MNRAS): Ming local records, new Delta-T limits.
- Hayakawa et al. 2025 (ApJL 995:L1): 709 BC Lu eclipse with corrected Qufu coordinates.

## Babylonian
- Huber & De Meis 2004; Steele 2000; Pinheiro et al. Oct 2026 (arXiv:2610.34297, MIT code) automated dating of
  Astronomical Diaries. The specific tablet story trending on 2026-12-14/15 could not be identified by search.

## Tools used here
- sanmiao (D. P. Morgan, CNRS, MIT licence): CJK historical calendar tables and date interpreter.
- Skyfield (MIT), JPL DE441.

## Gap this lane aims at
No open, reproducible, per-record audit of the Goryeosa eclipse list was found: one with Delta-T uncertainty bands,
an explicit visibility rule, cause classes (misdate / seen elsewhere / no eclipse), the Goryeosa's own
"predicted, not seen" entries kept apart, and a same-day cross-match with the Song, Jin and Yuan lists to test
copying. Stephenson's Koryosa study exists (record-level comparison), so the novelty is the open audit, the
uncertainty treatment and the copy test, not the first look at the records.
