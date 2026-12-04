# -*- coding: utf-8 -*-
"""把「非平凡变换」全量列出来：双写、+es、y→ies、o→oes、f→ves、man→men。
这些是唯一会出错的地方，逐条核对即可；普通 +s/+ed 不需要看。
"""
import re, glob, collections

rows = []
for path in sorted(glob.glob(r"D:/软件实现/单词记忆软件/拓展/05_屈折变化/*.md")):
    txt = open(path, encoding="utf-8").read()
    for blk in re.split(r"^## ", txt, flags=re.M)[1:]:
        lines = blk.split("\n")
        head = lines[0].split("　")[0].strip()
        kind = flag = None
        for ln in lines[1:]:
            m = re.match(r"^\*\*(.+?)\*\*〔(.+?)〕", ln)
            if m:
                kind, flag = m.group(1).strip(), m.group(2).strip(); continue
            if not ln.startswith("|") or not kind:
                continue
            c = [x.strip() for x in ln.strip("|").split("|")]
            if set("".join(c)) <= set("-: ") or c[0] in ("单数", "原级", "原形"):
                continue
            rows.append((head, kind, flag, c)); kind = None

# ---------- 1 动词双写 ----------
print("=" * 68)
print("【1】动词发生「双写末字母」的（重音判断最易错）")
dbl = []
for w, k, f, c in rows:
    if k != "动词三态": continue
    lw = w.lower()
    for idx, nm in ((1, "过去式"), (2, "过去分词"), (3, "现在分词")):
        v = c[idx]
        if len(v) > len(w) + 2 and v[len(w)] == lw[-1] and v.startswith(lw):
            dbl.append((w, nm, v))
seen = set(); out = []
for x in dbl:
    if x[0] not in seen:
        seen.add(x[0]); out.append(x)
print("  共 %d 词：" % len(out))
print("  " + " ".join(x[2] for x in out))
print()

# ---------- 2 动词 y→ies ----------
print("【2】动词三单 y→ies")
print("  " + " ".join(c[4] for w, k, f, c in rows if k == "动词三态" and c[4].endswith("ies")))
print()

# ---------- 3 名词复数非平凡 ----------
print("【3】名词复数的非平凡变换")
groups = collections.defaultdict(list)
for w, k, f, c in rows:
    if k != "名词复数": continue
    lw, pl = w.lower(), c[1]
    if pl.startswith("—"):
        groups["不可数"].append(w); continue
    if pl.endswith("men") and lw.endswith("man"): groups["man→men"].append("%s→%s" % (w, pl))
    elif pl.endswith("ves"): groups["f→ves"].append("%s→%s" % (w, pl))
    elif pl.endswith("oes"): groups["o→oes"].append("%s→%s" % (w, pl))
    elif pl.endswith("ies") and not lw.endswith("ie"): groups["y→ies"].append("%s→%s" % (w, pl))
    elif pl.endswith("ses") and not lw.endswith("s"): groups["+es(s/x/z/ch/sh)"].append("%s→%s" % (w, pl))
    elif pl.endswith("a") and lw.endswith("um"): groups["um→a"].append("%s→%s" % (w, pl))
    elif pl.endswith("i") and lw.endswith("us"): groups["us→i"].append("%s→%s" % (w, pl))
    elif pl.endswith("es") and lw.endswith("is"): groups["is→es"].append("%s→%s" % (w, pl))
    elif pl == w: groups["单复同形"].append(w)
    elif pl.endswith("en") and not lw.endswith("en"): groups["特殊"].append("%s→%s" % (w, pl))
for g in ("man→men", "f→ves", "o→oes", "um→a", "us→i", "is→es", "特殊", "单复同形"):
    v = groups.get(g, [])
    print("  - %s (%d): %s" % (g, len(v), " ".join(v[:30]) + ("…" if len(v) > 30 else "")))
print()
print("  - 不可数 (%d): %s" % (len(groups["不可数"]), " ".join(groups["不可数"])))

# ---------- 4 比较级走 -er/-est ----------
print()
print("【4】比较级用 -er/-est 的（其余都是 more/most，风险低）")
er = [(w, c[1], c[2]) for w, k, f, c in rows
      if k == "比较级 · 最高级" and not c[1].startswith("more")]
print("  共 %d 词" % len(er))
print("  " + " ".join("%s→%s" % (w, c1) for w, c1, c2 in er))
