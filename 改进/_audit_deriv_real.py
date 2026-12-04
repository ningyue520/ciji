# -*- coding: utf-8 -*-
"""派生词真实性核查：哪些派生词无法用「词头 + 常见后缀」解释，也不是明显复合词。
这些是唯一可能生造或误判的地方，逐条看。"""
import re, glob, collections

BASE = r"D:/软件实现/单词记忆软件/拓展/00_基础词条/00_基础词条_全量.md"
DER = r"D:/软件实现/单词记忆软件/拓展/06_派生词/*.md"

corpus = set()
for line in open(BASE, encoding="utf-8"):
    p = line.rstrip("\n").split("|")
    if len(p) >= 5:
        w = p[0].strip().lower()
        if re.fullmatch(r"[a-z\-]+", w):
            corpus.add(w)

SUF = sorted("""s es ed ing er est ly ness tion sion ation ition ment ity ty ance ence ant ent
able ible al ial ical ous ious eous ive ative itive ful less ish ist ism ize ise ify fy
en ate ate ward wards wise hood ship age ure ry ary ory ery ee eer er or ar y ic ac
ally ically ively ously fully lessly ly""".split(), key=len, reverse=True)
PRE = sorted("""un in im il ir dis non mis anti de re pre pro over under sub super inter trans
co con com ex extra semi multi bi tri mono uni auto self out up down fore after post
counter contra hyper hypo ultra micro macro mega neo pan para peri proto pseudo quasi
retro syn sym""".split(), key=len, reverse=True)

rows = []
for path in sorted(glob.glob(DER)):
    txt = open(path, encoding="utf-8").read()
    for blk in re.split(r"^## ", txt, flags=re.M)[1:]:
        lines = blk.split("\n")
        head = lines[0].split("　")[0].strip()
        cur = None
        for ln in lines[1:]:
            m = re.match(r"^\*\*(.+?)\*\*", ln)
            if m:
                cur = m.group(1).strip(); continue
            if ln.startswith("|") and cur:
                c = [x.strip() for x in ln.strip("|").split("|")]
                if len(c) != 5 or c[0] in ("派生词", "") or set("".join(c)) <= set("-: "):
                    continue
                rows.append((head, c[0], c[3], c[4]))


def explainable(h, d):
    """d 能否由 h 加常见词缀解释（含拼写调整）"""
    h, d = h.lower(), d.lower()
    if d == h:
        return "同形"
    # 复合词：h 是 d 的子串（archway / background / birthday）
    if h in d and len(h) >= 3:
        return "复合"
    for p in PRE:
        if d.startswith(p) and (d[len(p):] == h or d[len(p):].startswith(h[:max(3, len(h) - 2)])):
            return "前缀"
    stem = h
    for suf in SUF:
        if not d.endswith(suf):
            continue
        base = d[:len(d) - len(suf)]
        # 常见拼写调整
        cands = {stem, stem.rstrip("e"), stem[:-1] if stem.endswith("y") else stem,
                 stem[:-1] + "i" if stem.endswith("y") else stem,
                 stem + stem[-1] if len(stem) > 1 else stem,
                 stem[:-1] if len(stem) > 3 else stem}
        if base in cands or base.startswith(stem[:max(3, len(stem) - 2)]) \
                or stem.startswith(base[:max(3, len(base) - 1)]):
            return "后缀"
    return None


sus = collections.defaultdict(list)
for h, d, zh, rel in rows:
    if d.lower() in corpus:
        continue  # 库内词，真实性有保证
    k = explainable(h, d)
    if k is None:
        sus[(h, d, zh, rel)].append(1)

print("库外派生词 %d 个；无法用词头+常见词缀解释的：%d 组" % (
    len(set(d.lower() for h, d, z, r in rows if d.lower() not in corpus)), len(sus)))
items = sorted(sus)
print()
for h, d, zh, rel in items[:120]:
    print("  %-14s → %-18s %-14s %s" % (h, d, zh[:12], rel))
