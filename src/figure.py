"""Figure: every Goryeosa eclipse entry on a timeline, by what the sky over Kaesong allowed."""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "goryeosa_audit.csv"))))

TYPES = [("observed", "Written as an eclipse"), ("clouded", "'Eclipse, not seen (clouds)'"),
         ("failed", "'Should have eclipsed, did not'"), ("predicted", "'An eclipse is due' (no outcome)"),
         ("announced", "Announced by the Yuan court")]
COL = {"V": "#2a7ab9", "E": "#d1495b", "N": "#3d3d3d", "D": "#3d3d3d"}
LAB = {"V": "Visible from Kaesong", "E": "Real eclipse, not visible from Kaesong",
       "N": "No eclipse anywhere / date not at a new moon", "D": None}

fig, ax = plt.subplots(figsize=(11, 4.0), dpi=150)
seen = set()
for i, (t, name) in enumerate(TYPES):
    for r in rows:
        if r["type"] != t or not r.get("julian_date"):
            continue
        y = int(r["julian_date"][:4]) + (int(r["julian_date"][5:7]) - 0.5) / 12
        c = r["cls"]
        lab = LAB[c] if c not in seen and LAB[c] else None
        seen.add(c)
        if c == "D":
            seen.add("D")
        ax.scatter(y, len(TYPES) - 1 - i, s=38, color=COL[c], marker="o" if c in "VE" else "x",
                   label=lab, zorder=3, linewidths=1.5)
ax.set_yticks(range(len(TYPES)))
ax.set_yticklabels([n for _, n in TYPES][::-1])
ax.set_xlim(1005, 1395)
ax.set_ylim(-0.6, len(TYPES) - 0.4)
ax.grid(axis="x", color="#ddd", zorder=0)
ax.set_xlabel("Year (AD)")
ax.set_title("Solar eclipses in the Goryeosa (Koryo-sa, ch. 47), checked against JPL DE441 + Morrison-Stephenson-Hohenkerk ΔT",
             fontsize=9.5)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False, fontsize=8.5)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, "results", "goryeosa_eclipses.png"))
print("saved")
