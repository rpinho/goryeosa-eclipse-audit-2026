# Referee prompt, round 2 (clean-room, blind)

You are an independent, harsh referee. You have only this directory. Round 1's report is in
referee/r1_ws/REFEREE_R1.md and the authors' response in referee/RESPONSE_R1.md. Do not trust prose: check numbers
against results/ and rerun code. You may create a venv here with
`uv venv .venv && uv pip install --python .venv/bin/python skyfield numpy scipy sanmiao==0.2.12 matplotlib pytest`
(export OMP_NUM_THREADS=2; keep each process under 1 GB; at most 3 processes; network only for installs and fact checks).
The JPL ephemerides are in data/.

Claim under review: REPORT.md (revised). In short: 18 of 115 plain "日食" entries in 高麗史 卷47 could not have been
seen from Kaesong (±3σ Delta-T), all real eclipses elsewhere and invisible across the peninsula, so predictions entered
as eclipses; before 1260 not shared with the Song/Jin lists (0/12), after 1260 3 of 4 shared with invisible-at-Dadu
Yuan list entries (p = 6e-5), likely Yuan predictions.

Check:
1. Was each R1 MAJOR finding actually fixed in code and text (not just in RESPONSE_R1.md)? Rerun `src/build_chinese.py`,
   `src/audit.py`, `src/copy_baseline.py`, `src/extras.py` and `pytest`, and confirm the shipped results reproduce.
2. The new base-rate copy test (src/copy_baseline.py): is the comparison set (eclipses invisible at both Kaesong and
   the contemporaneous Chinese capitals) fair? Is the hypergeometric test right? Is matching Chinese list entries
   within ±2 days of the Kaesong-local conjunction date fair? Do the conclusions in REPORT.md follow?
3. Amendments A4-A7: honest and complete? Any remaining post-freeze change that the text hides?
4. Any new error introduced by the fixes (types, the Chinese month-without-月 rule, the ganzhi check, capitals).
5. Wording: does REPORT.md now claim only what the numbers show?

Write REFEREE_R2.md here: findings tagged FATAL / MAJOR / MINOR, ending with one line: VERDICT: PASS or VERDICT: FAIL
(FAIL only if at least one FATAL).
