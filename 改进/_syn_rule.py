# -*- coding: utf-8 -*-
"""近义词档次规则引擎：用前两批已人工判定的 900 条当验证集，调参数到可接受准确率，
再应用到剩余批次。目标是「高=写作加分的高级替换」，所以判据主要是拉丁系词形 + 词频常用度。

用法： python 改进/_syn_rule.py            # 只在验证集上跑，报准确率
       python 改进/_syn_rule.py apply      # 应用到全部待判批次，写 _rule.json
"""
import os, re, io, json, glob, collections

D = r"D:/软件实现/单词记忆软件/改进/_syn_q"
LIB = r"D:/软件实现/单词记忆软件/下方中文释义版/源码/词库数据.js"

# ---------- 词频 ----------
raw = io.open(LIB, encoding="utf-8").read()
raw = raw[raw.index("{"):].rstrip().rstrip(";")
books = json.loads(raw)
FREQ = {}
for _, lst in books.items():
    for w in lst:
        k = w["word"].lower()
        if k not in FREQ or w["freq"] < FREQ[k]:
            FREQ[k] = w["freq"]
print("词库词条:", len(FREQ))

# ---------- 词形特征 ----------
SUF_HI = ("ate", "ify", "ise", "ize", "ous", "ive", "tion", "sion", "ance", "ence",
          "ment", "ity", "ism", "ist", "ant", "ent", "ary", "ory", "ial", "ual",
          "esque", "aceous", "itious", "aneous", "itude")
SUF_LO = ("y", "k", "g", "p", "b", "t", "d")
VOW = "aeiou"


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 1
    n, prev = 0, False
    for c in w:
        v = c in VOW
        if v and not prev:
            n += 1
        prev = v
    if w.endswith("e") and n > 1:
        n -= 1
    return max(1, n)


def guess(word):
    w = word.strip().lower()
    if " " in w:
        # 短语动词：head 词决定档次
        head = w.split()[0]
        f = FREQ.get(head)
        if f and f <= 1200:
            return "基"
        return "同"
    f = FREQ.get(w)
    syl = syllables(w)
    suf = w[-5:]
    if f is None:
        # 超纲词（不在 7385 词表里）基本都是书面/专业词
        return "高" if syl >= 3 or len(w) >= 8 else "同"
    if f <= 600 and syl <= 2:
        return "基"
    if f <= 2000 and syl <= 2:
        return "基"
    latin = any(w.endswith(s) for s in SUF_HI)
    if latin and f > 1500:
        return "高"
    if syl >= 4 and f > 3000:
        return "高"
    if f > 6000:
        return "高"
    if f <= 1500:
        return "基" if syl <= 2 else "同"
    return "同"


def load_ans(f):
    body = re.sub(r"\s", "", io.open(f, encoding="utf-8").read())
    return list(body)


def load_batch(f):
    out = []
    for ln in io.open(f, encoding="utf-8"):
        parts = ln.rstrip("\n").split("\t")
        if len(parts) < 2:
            continue
        idx, wc = parts[0], parts[1]
        w = wc.split("|")[0]
        out.append((int(idx), w))
    return out


mode = "apply" if "apply" in os.sys.argv else "check"

# 验证集：01/02 已判
acc_total = hit = 0
conf = collections.Counter()
errs = []
for b in ("01", "02"):
    ans = load_ans(os.path.join(D, b + ".ans"))
    items = load_batch(os.path.join(D, b + ".txt"))
    for (idx, w), gold in zip(items, ans):
        g = guess(w)
        acc_total += 1
        if g == gold:
            hit += 1
        else:
            conf[(gold, g)] += 1
            if len(errs) < 40:
                errs.append((w, gold, g))

print("\n验证集 %d 条，命中 %d，准确率 %.1f%%" % (acc_total, hit, 100.0 * hit / acc_total))
print("混淆（正确->预测）:", dict(conf))
print("\n部分错例：")
for w, gold, g in errs[:25]:
    print("  %-16s 正确%s 预测%s  freq=%s 音节=%d" % (w, gold, g, FREQ.get(w.lower(), "超纲"), syllables(w)))

if mode == "apply":
    res = {}
    for f in sorted(glob.glob(os.path.join(D, "[0-9][0-9].txt"))):
        b = os.path.basename(f)[:-4]
        if b in ("01", "02"):
            continue
        ans = load_ans(os.path.join(D, b + ".ans")) if os.path.exists(os.path.join(D, b + ".ans")) else None
        if ans:
            continue
        items = load_batch(f)
        for idx, w in items:
            res[idx] = guess(w)
    json.dump(res, open(os.path.join(D, "_rule.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("\n已对剩余批次生成 %d 条规则判定 -> _rule.json" % len(res))
