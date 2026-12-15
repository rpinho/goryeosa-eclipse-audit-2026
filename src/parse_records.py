"""Parse solar-eclipse records from Wikisource wikitext (Goryeosa 卷47; Song/Jin/Yuan lists for the copy test)."""
from __future__ import annotations

import json
import re

NUM = {"元": 1, "正": 1, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
       "冬": 11, "臘": 12}
STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
GZ_RE = f"[{STEMS}][{BRANCHES}]"


def cn_int(s: str) -> int:
    """Chinese numerals up to 99 (元=1, 正=1, 十一=11, 二十三=23, 廿=20)."""
    s = s.replace("廿", "二十").replace("卅", "三十")
    if s in ("元", "正"):
        return 1
    if s == "冬":
        return 11
    if s == "臘":
        return 12
    if "十" in s:
        a, b = s.split("十", 1)
        return (NUM[a] if a else 1) * 10 + (NUM[b] if b else 0)
    return NUM[s]


def wikitext(path):
    d = json.load(open(path))
    p = list(d["query"]["pages"].values())[0]
    rev = p["revisions"][0]
    return rev["slots"]["main"]["*"], rev.get("revid")


def clean(t: str) -> str:
    t = re.sub(r"<ref[^>]*/>", "", t)
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    t = re.sub(r"\{\{\*\|.*?\}\}", "", t)
    t = re.sub(r"-\{(.*?)\}-", r"\1", t)
    t = t.replace("隂", "陰").replace("旣", "既")
    return t


ECLIPSE_RE = re.compile(r"日(有)?[食蝕蚀]|當食|日當食")
YEAR_RE = re.compile(r"((?:[元一二三四五六七八九十廿]+))年")
MONTH_RE = re.compile(r"(閏)?((?:[正一二三四五六七八九十冬臘]+|閏月))月")
DAY_RE = re.compile(f"({GZ_RE})")


def _season_strip(core):
    """'冬十月' -> '十月' core '十'; a bare '冬' (11th month) is kept."""
    if len(core) > 1 and core[0] in "春夏秋冬":
        return core[1:]
    return core


def classify_type(s: str) -> str:
    if "元告" in s or "元來告" in s:
        return "announced"
    if re.search(r"不果食|當食[，、]?不食|當食不食|[，。]不食", s):
        return "failed"
    if "不見" in s:
        return "clouded"
    # Amendment A4: "當食" (an eclipse is due) with no statement that one was seen or failed: a prediction whose
    # outcome the text does not give (G091: 日官奏曰「日當食」停宴會). Not "written plainly as 日食".
    if "當食" in s and not re.search(r"日(有)?[食蝕蚀]", s.replace("日當食", "").replace("當食", "")):
        return "predicted"
    return "observed"


TOKEN_RE = re.compile(
    rf"(?P<year>(?<![\u4e00-\u9fff百])(?:後)?[元一二三四五六七八九十廿]+年)"
    rf"|(?P<month>(?:閏)?[正一二三四五六七八九十冬臘]*月(?!食))"
    rf"|(?P<gz>{GZ_RE})"
    rf"|(?P<ecl>日有[食蝕蚀]之|日食|日當食|當食)")


def _date_events(para, king):
    """Walk the tokens of one paragraph; return one record per dated eclipse event."""
    year = month = None
    leap = False
    last = None      # (year, month, leap, gz, pos) of the latest ganzhi / 月朔 date token
    events = {}      # keyed by the date token position
    for m in TOKEN_RE.finditer(para):
        if m.group("year"):
            y = m.group("year").lstrip("後").rstrip("年")
            year = cn_int(y)
        elif m.group("month"):
            tok = m.group("month")
            leap = tok.startswith("閏")
            core = _season_strip(tok.lstrip("閏").rstrip("月"))
            if core:
                month = cn_int(core)
            # "四月朔" with no ganzhi: a date by itself
            if para[m.end():m.end() + 1] == "朔":
                last = (year, month, leap, None, m.start(), m.end())
        elif m.group("gz"):
            last = (year, month, leap, m.group("gz"), m.start(), m.end())
        elif m.group("ecl") and last is not None:
            ev = events.setdefault(last[4], dict(date=last, kpos=[]))
            ev["kpos"].append(m.start())
    out = []
    for pos, ev in sorted(events.items()):
        y, mo, lp, gz, a, b = ev["date"]
        k_end = max(ev["kpos"])
        stop = para.find("。", k_end)
        # include the closing quote / following clause up to the end of the sentence
        if stop < 0:
            stop = len(para)
        txt = para[a:stop + 1]
        nxt = para[b:b + 3]
        if nxt.startswith("朔"):
            tag = "朔"
        elif nxt.startswith("晦") or nxt.startswith("，晦"):
            tag = "晦"
        else:
            tag = ""
        first_k = min(ev["kpos"])
        out.append(dict(king=king, year=y, month=mo, leap=lp, ganzhi=gz, tag=tag, type=classify_type(txt),
                        total=("既" in para[first_k:first_k + 6]), text=txt))
    return out


def goryeosa_records(path):
    raw, revid = wikitext(path)
    t = clean(raw)
    a = t.index("=== 日薄食")
    b = t.index("\n=== ", a + 5)
    sec = t[a:b]
    recs = []
    king = None
    for para in re.split(r"\n\s*\n", sec):
        para = para.strip()
        m = re.match(r"==== (.+?) ====", para)
        if m:
            king = m.group(1).strip()
            para = para[m.end():].strip()
        if king is None or not para:
            continue
        para = para.lstrip("○")
        if para.startswith(king):
            para = para[len(king):]
        for r in _date_events(para, king):
            r.update(source="goryeosa", revid=revid)
            recs.append(r)
    for i, r in enumerate(recs):
        r["rid"] = f"G{i + 1:03d}"
    return recs


def chinese_records(path, source, start_marker, eras):
    """Eclipse entries of a Chinese treatise list. `eras` = iterable of era names (carried forward)."""
    raw, revid = wikitext(path)
    t = clean(raw).replace("甯", "寧")
    a = t.index(start_marker)
    b = t.find("\n==", a + len(start_marker))
    sec = t[a + len(start_marker):b if b > 0 else None]
    # R1 MAJOR 3: a month number written without 月 directly before a ganzhi ("五年十二庚子朔") is still a month
    sec = re.sub(rf"年(閏?)([正一二三四五六七八九十]{{1,3}})(?={GZ_RE})", r"年\1\2月", sec)
    era_alt = "|".join(sorted(set(eras), key=len, reverse=True))
    tok = re.compile(rf"(?P<era>{era_alt})|" + TOKEN_RE.pattern.replace("(?<![\\u4e00-\\u9fff百])", ""))
    out = []
    era = None
    year = month = None
    leap = False
    last = None
    events = {}
    for m in tok.finditer(sec):
        if m.group("era"):
            era = m.group("era")
            year = None
        elif m.group("year"):
            year = cn_int(m.group("year").lstrip("後").rstrip("年"))
        elif m.group("month"):
            tk = m.group("month")
            leap = tk.startswith("閏")
            core = _season_strip(tk.lstrip("閏").rstrip("月"))
            if core:
                month = cn_int(core)
        elif m.group("gz"):
            last = (era, year, month, leap, m.group("gz"), m.start(), m.end())
        elif m.group("ecl") and last is not None:
            ev = events.setdefault(last[5], dict(date=last, kpos=[]))
            ev["kpos"].append(m.start())
    for pos, ev in sorted(events.items()):
        e, y, mo, lp, gz, a0, b0 = ev["date"]
        stop = sec.find("。", max(ev["kpos"]))
        txt = sec[a0:stop + 1 if stop > 0 else None]
        out.append(dict(source=source, era=e, year=y, month=mo, leap=lp, ganzhi=gz, type=classify_type(txt),
                        text=txt, revid=revid))
    return out
