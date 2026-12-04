# -*- coding: utf-8 -*-
"""
生成「派生词（同根词族）」md 数据（第二部分）。
思路：在 7181 词的语料库内做「前缀/派生后缀」交叉匹配，
候选必须真实存在于语料库中（即本词典的词条）才算数 → 零幻觉、释义直接取自语料。
再用「中文释义是否有共同字符」做语义相关性过滤，压掉 arctic←art / assist←ass 这类假派生。

用法：python _gen_derive.py 1     （1=前半，2=后半，all=全部）
      python _gen_derive.py 1 nostrict  （关闭语义过滤，用于对比）
"""
import re, os, sys

BASE = r"D:/软件实现/单词记忆软件/拓展/00_基础词条/00_基础词条_全量.md"
OUTDIR = r"D:/软件实现/单词记忆软件/拓展/06_派生词"

# ---------- 派生后缀 ----------
SUFFIXES = [
    "ability", "ibility", "ically", "ation", "ition", "ution", "fully", "lessly",
    "iveness", "lessness", "fulness", "wards", "ward", "wise", "ship", "hood",
    "ness", "ment", "tion", "sion", "ance", "ence", "ancy", "ency", "ible",
    "able", "ical", "ism", "ity", "ility", "ivity", "ize", "ise", "ify", "ate",
    "ative", "atory", "ious", "eous", "ish", "ern", "ary", "dom", "age", "ure",
    "ant", "ent", "eer", "ics", "ess", "let", "ling", "ually", "ual", "ally",
    "ion", "ive", "ous", "ful", "less", "ist",
    "er", "or", "al", "en", "th", "cy", "ry", "ly", "y", "fy", "an", "ese", "some", "ic",
]
SUFFIXES = list(dict.fromkeys(SUFFIXES))

# ---------- 前缀（排除 a-/be- 这类极易误判的） ----------
PREFIXES = [
    "re", "un", "in", "im", "il", "ir", "dis", "en", "em",
    "over", "under", "pre", "post", "anti", "non", "mis", "co",
    "de", "sub", "super", "inter", "trans", "semi", "multi", "bi",
    "micro", "macro", "out", "up", "down", "fore", "self", "cross",
    "mid", "ultra", "extra", "vice", "ex", "counter", "with",
]
PREFIXES = list(dict.fromkeys(PREFIXES))

# ---------- 跳过处理的词（粗俗/易生误判） ----------
BLOCK_BASES = {"ass", "arse", "damn", "hell", "arse", "fuck", "shit", "cock", "dick", "sex", "tit", "fag"}

VOWELS = set("aeiou")

def is_vowel(c):
    return c.lower() in VOWELS

def try_suffix_variants(base):
    out = []
    b = base.lower()
    for s in SUFFIXES:
        out.append((b + s, "后缀 -" + s))
        if b.endswith("e"):
            out.append((b[:-1] + s, "后缀 -" + s))
        if b.endswith("y") and len(b) > 1 and not is_vowel(b[-2]):
            out.append((b[:-1] + "i" + s, "后缀 -" + s))
        if len(b) >= 3 and b[-1] not in "wxy" and is_vowel(b[-2]) and not is_vowel(b[-1]) and not is_vowel(b[-3]):
            out.append((b + b[-1] + s, "后缀 -" + s))
    return out

# ---------- 词性 ----------
POS_RE = re.compile(r"\b(n|v|vi|vt|adj|a|adv|prep|pron|conj|int|num|art|abbr)\.", re.I)
POS_LABEL = {"n": "n.", "v": "v.", "adj": "adj.", "adv": "adv.", "prep": "prep.",
             "pron": "pron.", "conj": "conj.", "int": "int.", "num": "num.", "art": "art.", "abbr": "abbr."}
POS_ORDER = {"n": 0, "v": 1, "adj": 2, "adv": 3}

def detect_pos(meanings):
    poss = set()
    for seg in re.split(r"[；;]", meanings):
        for mm in POS_RE.findall(seg):
            g = mm.lower()
            if g in ("vi", "vt"):
                g = "v"
            elif g == "a":
                g = "adj"
            poss.add(g)
    return poss

def first_pos_of(meanings):
    """取第一义项的词性（比固定优先级更贴近词典呈现）。"""
    segs = [s.strip() for s in re.split(r"[；;]", meanings) if s.strip()]
    if not segs:
        return ""
    m = POS_RE.match(segs[0])
    if not m:
        return ""
    g = m.group(1).lower()
    if g in ("vi", "vt"):
        return "v"
    return "adj" if g == "a" else g

def first_pos(poss):
    for p in ("n", "v", "adj", "adv"):
        if p in poss:
            return p
    for p in poss:
        return p
    return ""

# 由后缀推断词性（语料未标词性时兜底）
SUFFIX_POS = {
    "ly": "adv.", "ally": "adv.", "ically": "adv.", "fully": "adv.", "lessly": "adv.",
    "wards": "adv.", "ward": "adv.", "wise": "adv.",
    "ible": "adj.", "able": "adj.", "ive": "adj.", "ative": "adj.", "atory": "adj.",
    "ous": "adj.", "ious": "adj.", "eous": "adj.", "ful": "adj.", "less": "adj.",
    "al": "adj.", "ic": "adj.", "ical": "adj.", "ual": "adj.", "ish": "adj.",
    "ern": "adj.", "ary": "adj.", "ant": "adj.", "ent": "adj.", "some": "adj.",
    "ion": "n.", "tion": "n.", "ation": "n.", "ition": "n.", "ution": "n.",
    "sion": "n.", "ment": "n.", "ance": "n.", "ence": "n.", "ancy": "n.", "ency": "n.",
    "ity": "n.", "ility": "n.", "ivity": "n.", "ness": "n.", "iveness": "n.",
    "lessness": "n.", "fulness": "n.", "ship": "n.", "hood": "n.", "dom": "n.",
    "ism": "n.", "ist": "n.", "er": "n.", "or": "n.", "age": "n.", "ure": "n.",
    "th": "n.", "cy": "n.", "ry": "n.", "ics": "n.", "ess": "n.", "eer": "n.",
    "ability": "n.", "ibility": "n.",
    "ize": "v.", "ise": "v.", "ify": "v.", "ate": "v.", "en": "v.",
}

def clean_mean(meanings):
    """取第一个义项，去掉词性前缀。"""
    segs = [s.strip() for s in re.split(r"[；;]", meanings) if s.strip()]
    if not segs:
        return ""
    s = re.sub(r"^[a-z]+\./", "", segs[0])
    s = re.sub(r"^[a-z]+\.", "", s).strip()
    return s

def short_zh(meanings, n=20):
    s = clean_mean(meanings)
    if len(s) > n:
        s = s[:n] + "…"
    return s

CJK = re.compile(r"[\u4e00-\u9fff]")

def accept_relation(word, rel, kind, zh_a, zh_b):
    """两级放行：语义相关直接过；不相关时按词缀强度放行。"""
    if related(zh_a, zh_b):
        return True
    if kind == "suffix":
        suf = rel[len("后缀 -"):]
        return len(suf) >= 3          # 短后缀（-y/-er/-or）易生巧合，不予放行
    return len(word) >= 3             # 前缀：词根太短（ad/bee）易生巧合

def related(zh_a, zh_b):
    """语义相关性：两个中文释义是否有共同汉字（粗筛）。"""
    sa = set(CJK.findall(zh_a))
    sb = set(CJK.findall(zh_b))
    if not sa or not sb:
        return True  # 无中文可比，放行
    return bool(sa & sb)

def parse_base(path):
    sections = {}
    cur = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("## "):
                m = re.match(r"##\s+(\S+)", line)
                if m:
                    cur = m.group(1)
                    sections[cur] = []
                continue
            if not cur or not line.strip() or line.startswith("#") or line.startswith(">"):
                continue
            parts = line.split("|")
            if len(parts) < 5:
                continue
            word = parts[0].strip()
            if not word or not re.match(r"^[A-Za-z]", word):
                continue
            phon = parts[1].strip()
            tags = parts[3].strip()
            meanings = parts[4].strip()
            poss = detect_pos(meanings)
            sections[cur].append((word, phon, tags, meanings, poss))
    return sections

def build_corpus(sections):
    corpus = {}
    for _, words in sections.items():
        for w, ph, tg, mn, ps in words:
            corpus.setdefault(w.lower(), (w, ph, tg, mn, ps))
    return corpus

def derivatives_for(word, zh_word, corpus, strict=True):
    wl = word.lower()
    if wl in BLOCK_BASES:
        return []
    found = {}
    for cand, rel in try_suffix_variants(wl):
        if cand == wl:
            continue
        if cand in corpus:
            found.setdefault(cand, (rel, "suffix"))
    for p in PREFIXES:
        cand = p + wl
        if cand != wl and cand in corpus:
            found.setdefault(cand, ("前缀 " + p + "-", "prefix"))
    items = []
    for c, (rel, kind) in found.items():
        w2, ph2, tg2, mn2, ps2 = corpus[c]
        zh2 = clean_mean(mn2)
        if strict and not accept_relation(word, rel, kind, zh_word, zh2):
            continue
        p = first_pos_of(mn2) or first_pos(ps2)
        label = POS_LABEL.get(p, "")
        if not label:
            # 由后缀兜底推断
            suf = rel[len("后缀 -"):] if rel.startswith("后缀 -") else ""
            label = SUFFIX_POS.get(suf, "")
        items.append((w2, label or p, short_zh(mn2), rel))
    items.sort(key=lambda x: (POS_ORDER.get(x[1].rstrip("."), 9), x[0]))
    return items

def main():
    half = sys.argv[1] if len(sys.argv) > 1 else "all"
    strict = "nostrict" not in sys.argv
    sections = parse_base(BASE)
    corpus = build_corpus(sections)

    names = list(sections.keys())
    total_words = sum(len(v) for v in sections.values())
    target = total_words // 2
    cum = 0
    split_at = len(names)
    for i, nm in enumerate(names):
        cum += len(sections[nm])
        if cum >= target:
            split_at = i + 1
            break
    sel = names[:split_at] if half == "1" else (names[split_at:] if half == "2" else names)

    os.makedirs(OUTDIR, exist_ok=True)
    hit = 0
    total_out = 0
    for name in sel:
        words = sections[name]
        lines = [f"# 派生词 · {name}\n",
                 f"> 生成日期：2026-10-24　词数：{len(words)}　说明：语料内同根交叉匹配；"
                 f"候选必须是本词典真实词条（零幻觉），并过语义相关性过滤\n",
                 "---\n"]
        cnt = 0
        for w, ph, tg, mn, ps in words:
            zh_w = clean_mean(mn)
            items = derivatives_for(w, zh_w, corpus, strict)
            if not items:
                continue
            cnt += 1
            total_out += len(items)
            lines.append(f"## {w}　{ph}　[{tg}]\n")
            lines.append("| 派生词 | 词性 | 中文 | 构词 | 来源 |")
            lines.append("|---|---|---|---|---|")
            for w2, pl, zh, rel in items:
                lines.append(f"| {w2} | {pl} | {zh} | {rel} | 库内 |")
            lines.append("")
        hit += cnt
        with open(os.path.join(OUTDIR, name + ".md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    n = sum(len(sections[x]) for x in sel)
    print(f"总词条 {total_words}｜本次分片 {len(sel)} 个（{n} 词）｜语义过滤：{'开' if strict else '关'}")
    print(f"有派生词族的词条：{hit}｜派生关系总条数：{total_out}｜覆盖率：{hit/max(1,n)*100:.1f}%")
    print(f"输出：{OUTDIR}")

if __name__ == "__main__":
    main()
