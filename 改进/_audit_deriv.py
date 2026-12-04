# -*- coding: utf-8 -*-
"""派生词合规审计：
  1 后缀 ↔ 词性 矛盾（-ly 标成 n.、-ness 标成 adj 之类）
  2 形态异常（不是合法英文单词形状）
  3 自指 / 重复
  4 词头不在基础库
  5 来源标注一致性（库内有该词就该标「词典」）
"""
import re, glob, collections

BASE = r"D:/软件实现/单词记忆软件/拓展/00_基础词条/00_基础词条_全量.md"
DER = r"D:/软件实现/单词记忆软件/拓展/06_派生词/*.md"

corpus = {}
for line in open(BASE, encoding="utf-8"):
    p = line.rstrip("\n").split("|")
    if len(p) >= 5:
        corpus.setdefault(p[0].strip().lower(), p[4].strip())

# 2026-10-26：库口径跟随生成器 —— 生成器判定「这个词是不是已知真词」时用的是
# 基础词条 ∪ App 词库（19582），审计若还只用基础词条（7178），会把 App 词库里的
# 真词误报成「库外词却标词典」。这里并入 App 词库，保持两边口径一致。
import re as _re
_app = r"D:/软件实现/单词记忆软件/下方中文释义版/源码/词库数据.js"
if __import__("os").path.exists(_app):
    _n = 0
    for m in _re.finditer(r'"word"\s*:\s*"([^"]+)"\s*,\s*"phonetic"\s*:\s*"[^"]*"\s*,'
                          r'\s*"meanings"\s*:\s*\[\s*\{\s*"pos"\s*:\s*"([^"]*)"',
                          open(_app, encoding="utf-8").read()):
        w = m.group(1).strip().lower()
        if w not in corpus:
            corpus[w] = m.group(2)
            _n += 1
    print("  审计词库并入 App 词库：+%d 词（共 %d）" % (_n, len(corpus)))

GRP = {0: "名词", 1: "动词", 2: "形容词", 3: "副词", 4: "否定反义"}
POSNAME = {"n.": 0, "v.": 1, "adj.": 2, "adv.": 3}

# 后缀 → 必然词性（只收确定性高的）
SUF_POS = {
    "-ly": {3}, "-ness": {0}, "-tion": {0}, "-sion": {0}, "-ment": {0}, "-ity": {0},
    "-ance": {0}, "-ence": {0}, "-ship": {0}, "-hood": {0}, "-ism": {0}, "-ist": {0},
    "-er": {0}, "-or": {0}, "-ee": {0}, "-age": {0}, "-ure": {0}, "-al": {0, 2},
    "-less": {2}, "-ful": {2}, "-ous": {2}, "-ive": {2}, "-able": {2}, "-ible": {2},
    "-ic": {2}, "-ish": {2}, "-ary": {0, 2}, "-ory": {0, 2}, "-like": {2},
    "-ize": {1}, "-ise": {1}, "-ify": {1}, "-en": {1, 2},
    "-ward": {3}, "-wise": {3},
}

rows = []
for path in sorted(glob.glob(DER)):
    txt = open(path, encoding="utf-8").read()
    for blk in re.split(r"^## ", txt, flags=re.M)[1:]:
        lines = blk.split("\n")
        head = lines[0].split("　")[0].strip()
        cur = -1
        for ln in lines[1:]:
            m = re.match(r"^\*\*(.+?)\*\*", ln)
            if m:
                g = m.group(1).strip()
                cur = next((k for k, v in GRP.items() if v == g), -1)
                continue
            if ln.startswith("|") and cur >= 0:
                c = [x.strip() for x in ln.strip("|").split("|")]
                if len(c) != 5 or c[0] in ("派生词", "") or set("".join(c)) <= set("-: "):
                    continue
                rows.append((head, cur, c[0], c[1], c[2], c[3], c[4]))

print("派生关系行 %d｜词条 %d" % (
    len(rows), len(set(r[0] for r in rows))))

# ---- 1 后缀 ↔ 词性 ----
print("\n【1】后缀与标注词性矛盾")
bad = []
for head, grp, w, pos, zh, rel, src in rows:
    pi = POSNAME.get(pos)
    if pi is None:
        bad.append((head, w, pos, rel, "词性列不是 n./v./adj./adv."))
        continue
    if grp in (0, 1, 2, 3) and pi != grp:
        bad.append((head, w, pos, rel, "分组是%s却标 %s" % (GRP[grp], pos)))
        continue
    for suf, ok in SUF_POS.items():
        if w.lower().endswith(suf) and pi not in ok:
            bad.append((head, w, pos, rel, "%s 通常不是 %s" % (suf, pos)))
            break
print("  %d 条" % len(bad))
cnt = collections.Counter(x[4] for x in bad)
for k, v in cnt.most_common(12):
    print("   %-28s %d" % (k, v))
for x in bad[:18]:
    print("     ", x[:4], x[4])

# ---- 2 形态异常 ----
print("\n【2】形态异常")
weird = []
for head, grp, w, pos, zh, rel, src in rows:
    lw = w.lower()
    if not re.fullmatch(r"[a-z][a-z\-]{1,}", lw):
        weird.append((head, w, "非法字符")); continue
    if len(lw) < 3:
        weird.append((head, w, "太短")); continue
    if re.search(r"(.)\1\1", lw):
        weird.append((head, w, "三连字母"))
    # 阈值 5：4 个连续辅音在英语里极常见（abstract 的 bstr、length 的 ngth、
    # background 的 ckgr、blacksmith 的 cksm），原先按 4 判会产出 608 条假报
    if re.search(r"[bcdfghjklmnpqrstvwxz]{5,}", lw):
        weird.append((head, w, "五连辅音"))
print("  %d 条" % len(weird))
for x in weird[:25]:
    print("     ", x)

# ---- 3 自指 / 重复 ----
self_ = [(h, w) for h, g, w, p, z, r, s in rows if w.lower() == h.lower()]
dup = collections.Counter((r[0].lower(), r[2].lower()) for r in rows)
dups = [k for k, v in dup.items() if v > 1]
print("\n【3】自指 %d｜重复(词头,派生词)对 %d" % (len(self_), len(dups)))
print("     ", dups[:8])

# ---- 4 来源标注 ----
print("\n【4】来源标注抽查（库内应标词典）")
wrong_src = [(h, w, s) for h, g, w, p, z, r, s in rows
             if w.lower() in corpus and s == "AI整理"]
print("  库内词却标 AI整理：%d" % len(wrong_src), wrong_src[:8])
wrong_src2 = [(h, w, s) for h, g, w, p, z, r, s in rows
              if w.lower() not in corpus and s == "词典"]
print("  库外词却标 词典：%d" % len(wrong_src2), wrong_src2[:8])

# ---- 5 词头在不在基础库 ----
miss_head = sorted(set(h for h, g, w, p, z, r, s in rows if h.lower() not in corpus))
print("\n【5】词头不在基础库：%d %s" % (len(miss_head), " ".join(miss_head[:20])))
