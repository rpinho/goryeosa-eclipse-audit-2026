"""Build results/chinese_records.json (Song/Jin/Yuan treatise eclipse lists, dated with sanmiao tables)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_records import chinese_records
from resolve import dynasty_eras, resolve_chinese

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = [  # file, source tag, section heading, sanmiao dynasty id, sanmiao calendar stream
    ("songshi_52.json", "songshi", "==日食==", 119, 3),
    ("jinshi_20b.json", "jinshi", "==日薄食煇珥雲氣==", 121, 1),
    ("yuanshi_48.json", "yuanshi", "==日薄食暈珥及日變==", 124, 3),
]


def main():
    out = []
    for fn, src, mark, dyn, stream in CFG:
        eras = [r["era_name"] for r in dynasty_eras(dyn)]
        recs = resolve_chinese(chinese_records(os.path.join(ROOT, "data", "raw", fn), src, mark, eras), dyn, stream)
        print(src, len(recs), "unresolved", sum(r["jdn"] is None for r in recs),
              "day1", sum(r.get("day_in_month") == 1 for r in recs))
        out += recs
    json.dump(out, open(os.path.join(ROOT, "results", "chinese_records.json"), "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    main()
