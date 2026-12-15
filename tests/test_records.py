import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from parse_records import goryeosa_records, cn_int
from resolve import resolve_a, resolve_b, julian_year
from calendar_utils import julian_from_jdn

ROOT = os.path.join(os.path.dirname(__file__), "..")
RECS = goryeosa_records(os.path.join(ROOT, "data", "raw", "goryeosa_47.json"))


def test_cn_int():
    assert [cn_int(x) for x in ("元", "正", "九", "十", "十一", "二十", "二十三", "三十六")] == [1, 1, 9, 10, 11, 20, 23, 36]


def test_record_count_and_types():
    # the chapter says 132 eclipses in 475 years; the parser finds 135 dated eclipse events (incl. 'should have
    # eclipsed but did not' entries); regression-pin both the total and the type split
    assert len(RECS) == 135
    from collections import Counter
    assert Counter(r["type"] for r in RECS) == {"observed": 115, "clouded": 12, "failed": 4, "predicted": 1, "announced": 3}


def test_dang_shi_without_outcome_is_predicted():
    # regression (referee R1 MAJOR 2): 日官奏曰「日當食」停宴會 has no 日食; it is a prediction, not an observation
    g = [r for r in RECS if r["king"] == "忠烈王" and r["year"] == 9 and r["ganzhi"] == "丙辰"]
    assert len(g) == 1 and g[0]["type"] == "predicted"


def test_first_paragraph_after_heading_is_parsed():
    # regression: a heading and the king's first sentence share a paragraph (恭愍王元年 元告日食)
    assert any(r["king"] == "恭愍王" and r["year"] == 1 and r["type"] == "announced" for r in RECS)
    assert any(r["king"] == "文宗" and r["year"] == 1 and r["ganzhi"] == "乙亥" for r in RECS)


def test_seonjong_year_one_is_1084():
    # Goryeosa 卷10: 宣宗 (甲子)元年 = 1084, (辛未)八年 = 1091  (amendment A3)
    assert julian_year("宣宗", 1) == 1084 and julian_year("宣宗", 8) == 1091
    assert julian_year("顯宗", 1) == 1010


def test_paths_agree_and_shuo_on_day_one():
    agree = shuo = n_shuo = 0
    for r in RECS:
        a = resolve_a(r["king"], r["year"], r["month"], r["leap"], r["ganzhi"])
        b = resolve_b(r["king"], r["year"], r["month"], r["leap"], r["ganzhi"])
        agree += a is not None and b is not None and a["jdn"] == b["jdn"]
        if r["tag"] == "朔":
            n_shuo += 1
            shuo += a["day_in_month"] == 1 and a["month_offset"] == 0
    assert agree / len(RECS) >= 0.9          # FREEZE P2
    assert shuo / n_shuo >= 0.9              # FREEZE P2


def test_chinese_month_without_yue_and_ganzhi_check():
    # regression (referee R1 MAJOR 3): 金史「(正大)五年十二庚子朔，日食」 is month 12 (1228-12-28), not month 6
    import json
    from build_chinese import CFG
    from parse_records import chinese_records
    from resolve import dynasty_eras, resolve_chinese
    fn, src, mark, dyn, stream = CFG[1]
    recs = resolve_chinese(chinese_records(os.path.join(ROOT, "data", "raw", fn), src, mark,
                                           [r["era_name"] for r in dynasty_eras(dyn)]), dyn, stream)
    z = [r for r in recs if r["era"] == "正大" and r["year"] == 5 and r["ganzhi"] == "庚子"]
    assert len(z) == 1 and z[0]["month"] == 12 and julian_from_jdn(z[0]["jdn"]) == (1228, 12, 28)
    for r in recs:
        if r["jdn"] is not None:
            assert r["day_in_month"] <= 31
