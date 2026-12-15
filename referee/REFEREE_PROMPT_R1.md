# Referee prompt (clean-room, blind)

You are an independent, harsh referee for a short open-science analysis. You have only this directory. Do not trust prose:
check numbers against results/ and rerun code where you can. You may create a Python venv here with
`uv venv .venv && uv pip install --python .venv/bin/python skyfield numpy scipy sanmiao==0.2.12 matplotlib pytest`
(network allowed for package installs and for spot-checking facts; keep each process under 1 GB; at most 3 processes).
The JPL ephemerides are already in data/.

Claim under review (REPORT.md): of 116 solar eclipses written plainly as "日食" in the Goryeosa (高麗史 卷47, 1012-1392),
19 could not have been seen from Kaesong under the Morrison-Stephenson-Hohenkerk Delta-T (+-3 sigma); all 19 were real
eclipses elsewhere; only 4 of 19 match a same-day record in the Song/Jin/Yuan official lists (vs 79/84 visible ones),
so they are most simply read as Goryeo's own predictions entered as eclipses. Also: all 4 "should have eclipsed but
did not" entries and all 3 Yuan announcements were real eclipses invisible from Kaesong; 5 of 12 "clouded" excuses
concern eclipses invisible from Kaesong.

Check, at minimum:
1. Freeze discipline: was FREEZE.md written before the target computation (the lane says it was committed before any
   record computation; amendments A1-A3 are listed)? Does any conclusion hide a dependence on a post-freeze change?
2. Parsing (src/parse_records.py) of data/raw/goryeosa_47.json: spot-check at least 15 records against the raw text,
   including the record types (observed / clouded / failed / announced). Are any eclipse entries missed or invented?
   The chapter says 132 eclipses; the parser finds 135 events: is that discrepancy explained, or a parser error?
3. Dates (src/resolve.py, src/lunisolar.py, sanmiao tables): are reign years right (incl. 忠肅王後, 忠惠王後, 辛禑,
   amendment A3 for 宣宗)? Spot-check several Julian dates and ganzhi independently.
4. Astronomy (src/eclipse_engine.py, src/audit.py): sign of the Delta-T rotation shift, topocentric parallax, horizon
   rule, magnitude definition, the new-moon matching window, the global-eclipse criterion. Recompute a few E and V
   records independently if you can.
5. Controls (results/controls.json, src/controls.py): P1, P3, N1 base rate and z, N2 and amended N2. Are they fair and
   do they test what they claim?
6. Copy test: is matching Chinese list records within +-1 day fair? Are the Chinese lists parsed and dated correctly
   (results/chinese_records.json)? Is the Fisher test meaningful given that visible eclipses are naturally shared
   between Korea and China? Is "most simply read as Goryeo's own predictions" justified, overstated, or should it be
   weaker?
7. Wording: does REPORT.md claim more than the numbers show? Any wrong historical or astronomical statement?

Write your report to REFEREE_R1.md in this directory: a list of findings, each tagged FATAL (the conclusion does not
follow / a result is wrong), MAJOR (must fix or disclose), or MINOR. End with one line: VERDICT: PASS or VERDICT: FAIL
(FAIL only if at least one FATAL).
