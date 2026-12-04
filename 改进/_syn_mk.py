# -*- coding: utf-8 -*-
"""把 _syn_q/NN.raw（每行 10 个字，可带空格）拼成 NN.ans（9 行 x50 字）并校验。
用法: python _syn_mk.py 04 [05 ...]
"""
import io, os, sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_syn_q")
OK = set("同高基反")

def build(nb):
    raw = os.path.join(BASE, nb + ".raw")
    txt = os.path.join(BASE, nb + ".txt")
    lines = [l for l in io.open(raw, encoding="utf-8").read().splitlines() if l.strip()]
    chars = []
    bad = []
    last = len(lines)
    for i, l in enumerate(lines, 1):
        s = "".join(l.split())
        # 末行允许不满 10 个（批次总量不一定是 10 的整数倍）
        if len(s) > 10 or len(s) == 0 or (len(s) < 10 and i != last) or any(c not in OK for c in s):
            bad.append((i, len(s), s))
        chars.append(s)
    s = "".join(chars)
    n = len([l for l in io.open(txt, encoding="utf-8").read().splitlines() if l.strip()])
    if bad:
        print("[%s] 行有误:" % nb)
        for b in bad:
            print("   line %d 长%d  %s" % b)
    if len(s) != n:
        print("[%s] 字数不符: 答案 %d / 待判 %d，差 %d" % (nb, len(s), n, n - len(s)))
        return False
    out = [s[i:i + 50] for i in range(0, len(s), 50)]
    io.open(os.path.join(BASE, nb + ".ans"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    from collections import Counter
    c = Counter(s)
    dist = " ".join("%s%d" % (k, c[k]) for k in "同高基反" if c[k])
    print("[%s] OK  %d 条  %s" % (nb, len(s), dist))
    return not bad

if __name__ == "__main__":
    allok = True
    for nb in sys.argv[1:]:
        allok = build(nb) and allok
    sys.exit(0 if allok else 1)
