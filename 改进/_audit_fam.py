# -*- coding: utf-8 -*-
"""
派生词「同根 / 词根」关系合规审计。

用户要求：派生词应是「同根家族」，能说清构词方式。
但源数据里 `同根` / `词根` 两类混进了大量「语义联想」而非「构词关系」：
    Jupiter → Zeus      （同一神祇的两种语言称呼，毫无构词关系）
    owe     → debt      （日耳曼语 vs 拉丁语，互不相干）
    harness → hare      （拼写巧合）
    liberate → oppress  （反义词，不是同根）
这类行放进「派生词」表里，等于告诉用户 Zeus 是 Jupiter 派生出来的名词，是错的。

判据：共用可辨识词干才算词族成员。
  1) 最长公共连续子串（LCS）≥ 4 —— advise/advice、breath/breathe、develop/development
  2) 短词（≤5 字母）放宽到 ≥ 3 —— die/dead、sun/solar(否)
  3) 元音交替对（英语经典同族）：blood/bleed、food/feed、full/fill、gold/gild、
     strong/strength、long/length、broad/breadth、deep/depth、wide/width、
     high/height、warm/ warmth、choose/choice、lose/loss、speak/speech、
     believe/belief、give/gift、save/safe、halve/half、grieve/grief……
     这些靠「共同辅音骨架」判定。

输出三段：
  【A】需要剔除（无词干重合 + 无语义派生关系）
  【B】可疑但保留（有辅音骨架或部分重合）
  【C】统计
"""
import re, os, sys, glob

ROOT = r"D:/软件实现/单词记忆软件"
FAMDIR = os.path.join(ROOT, "改进/词族源数据")
SHORT2POS = {"n": "n", "v": "v", "a": "adj", "adj": "adj", "adv": "adv"}
CJK = re.compile(r"[\u4e00-\u9fff]")

# 元音交替词对（共同辅音骨架）：显式列出，避免误判
VOWEL_PAIRS = {
    ("blood", "bleed"), ("food", "feed"), ("full", "fill"), ("gold", "gild"),
    ("strong", "strength"), ("long", "length"), ("broad", "breadth"),
    ("deep", "depth"), ("wide", "width"), ("high", "height"), ("warm", "warmth"),
    ("choose", "choice"), ("lose", "loss"), ("speak", "speech"),
    ("believe", "belief"), ("give", "gift"), ("save", "safe"), ("halve", "half"),
    ("grieve", "grief"), ("thieve", "theft"), ("live", "life"), ("bathe", "bath"),
    ("breathe", "breath"), ("clothe", "cloth"), ("wreath", "wreathe"),
    ("advise", "advice"), ("device", "devise"), ("prophesy", "prophecy"),
    ("sing", "song"), ("bind", "bond"), ("bind", "bundle"), ("drink", "drunken"),
    ("sit", "seat"), ("fall", "fell"), ("lie", "lay"), ("rise", "raise"),
    ("bite", "bit"), ("drive", "drift"), ("strike", "stroke"),
    ("bear", "birth"), ("bear", "burden"), ("dead", "die"), ("dead", "death"),
    ("hot", "heat"), ("cool", "cold"), ("grow", "grass"), ("green", "grow"),
    ("drop", "drip"), ("suck", "suckle"), ("bake", "batch"),
    ("bath", "bath"), ("float", "fleet"), ("lie", "low"),
    ("children", "child"), ("brethren", "brother"),
}

# 允许的「不可拆」词源关系：形近但语义必须已被 accept（这里只做放行白名单）
KEEP_PAIR = {
    ("advise", "advice"), ("choose", "choice"), ("believe", "belief"),
    ("breathe", "breath"), ("bathe", "bath"), ("clothe", "cloth"),
    ("blood", "bleed"), ("dead", "die"), ("dead", "death"),
    ("deep", "depth"), ("wide", "width"), ("strong", "strength"),
    ("long", "length"), ("broad", "breadth"), ("high", "height"),
    ("hot", "heat"), ("full", "fill"), ("give", "gift"),
    ("save", "safe"), ("lose", "loss"), ("speak", "speech"),
    ("sing", "song"), ("bind", "bond"), ("drink", "drunk"),
}


def lcs(a, b):
    """最长公共连续子串长度"""
    a, b = a.lower(), b.lower()
    if not a or not b:
        return 0
    prev = [0] * (len(b) + 1)
    best = 0
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        ai = a[i - 1]
        for j in range(1, len(b) + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best = cur[j]
        prev = cur
    return best


def skeleton(w):
    """辅音骨架：去掉元音，去掉词尾 e"""
    s = re.sub(r"[aeiouy]", "", w.lower())
    return s


def pair_key(a, b):
    a, b = a.lower(), b.lower()
    return (a, b) if a <= b else (b, a)


# 归一化：集合里手写的顺序不可靠，统一按 pair_key 重建
VOWEL_PAIRS = {pair_key(a, b) for a, b in VOWEL_PAIRS}
KEEP_PAIR = {pair_key(a, b) for a, b in KEEP_PAIR}


def stem_ok(head, dw):
    """判断两词是否共用可辨识词干"""
    if pair_key(head, dw) in VOWEL_PAIRS or pair_key(head, dw) in KEEP_PAIR:
        return True, "元音交替"
    n = lcs(head, dw)
    need = 3 if min(len(head), len(dw)) <= 5 else 4
    if n >= need:
        return True, f"LCS{n}"
    # 辅音骨架完全相同（blood/bleed→bld, food/feed→fd）
    sa, sb = skeleton(head), skeleton(dw)
    if len(sa) >= 2 and sa == sb:
        return True, "同骨架"
    # 骨架包含 + 长度接近
    if len(sa) >= 3 and len(sb) >= 3 and (sa in sb or sb in sa) and abs(len(head) - len(dw)) <= 3:
        return True, "骨架包含"
    return False, f"LCS{n}/无"


def parse_fam_rows():
    """逐行解析源数据，保留文件来源便于回改"""
    rows = []
    for path in sorted(glob.glob(os.path.join(FAMDIR, "*.md"))):
        fname = os.path.basename(path)
        for ln, line in enumerate(open(path, encoding="utf-8"), 1):
            raw = line.rstrip("\n")
            s = raw.strip()
            if not s or s.startswith("#") or s.startswith(">") or ":" not in s:
                continue
            head, rest = s.split(":", 1)
            head = head.strip().lower()
            for seg in rest.split(";"):
                seg = seg.strip()
                if not seg:
                    continue
                parts = seg.split()
                if len(parts) < 3:
                    continue
                dw, dpk = parts[0].strip(), parts[1].strip().lower().rstrip(".")
                if dpk not in SHORT2POS:
                    continue
                zh = parts[2].strip()
                if re.fullmatch(r"[A-Za-z'.,!?]+", zh):
                    continue
                rel = parts[3].strip() if len(parts) > 3 else ""
                rows.append(dict(file=fname, line=ln, head=head, dw=dw.lower(),
                                 pos=SHORT2POS[dpk], zh=zh, rel=rel, seg=seg))
    return rows


def main():
    rows = parse_fam_rows()
    relset = {}
    for r in rows:
        relset[r["rel"]] = relset.get(r["rel"], 0) + 1
    print("=== 源数据构词关系分布（Top 30）===")
    for k, v in sorted(relset.items(), key=lambda x: -x[1])[:30]:
        print(f"  {k or '(空)':<14} {v}")

    suspect = [r for r in rows if "同根" in r["rel"] or "词根" in r["rel"]]
    print(f"\n同根/词根行合计：{len(suspect)}")

    bad, ok = [], []
    for r in suspect:
        fine, why = stem_ok(r["head"], r["dw"])
        (ok if fine else bad).append((r, why))

    print(f"  有词干重合（保留）：{len(ok)}")
    print(f"  无词干重合（待判定）：{len(bad)}")

    print("\n=== 【A】无词干重合 —— 逐条判定是否该剔除 ===")
    for r, why in sorted(bad, key=lambda x: (x[0]["head"], x[0]["dw"])):
        print(f"{r['file']}:{r['line']}  {r['head']} -> {r['dw']}  [{r['pos']}] {r['zh']}  rel={r['rel']!r}  ({why})")

    # 输出机器可读清单
    out = os.path.join(ROOT, "改进/_fam_suspect.tsv")
    with open(out, "w", encoding="utf-8") as f:
        for r, why in bad:
            f.write(f"{r['head']}\t{r['dw']}\t{r['pos']}\t{r['zh']}\t{r['rel']}\t{r['file']}\t{r['line']}\n")
    print(f"\n清单已写：{out}")


if __name__ == "__main__":
    main()
