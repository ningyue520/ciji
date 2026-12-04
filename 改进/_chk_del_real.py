# -*- coding: utf-8 -*-
"""只读排查 2：被删条目里，成员其实「在主词库中」的矛盾项（= 疑似真误删）。

逻辑：删除原因 X=英语里不存在 / M=纯机械无独立用法 / P / D …
若该派生形式在主词库 词库数据.js 里有独立词条，说明它其实是真词，
那么以「不存在/生造」为由删除就很可能是误删。
"""
import os, re, sys, json, collections

BASE = r"D:/软件实现/单词记忆软件"
sys.path.insert(0, os.path.join(BASE, "改进"))
from _fam_level import relation

# ---- 加载主词库词表 ----
def load_corpus():
    p = os.path.join(BASE, "下方中文释义版", "源码", "词库数据.js")
    txt = open(p, encoding="utf-8").read()
    words = set()
    # 结构：window.WORD_BOOKS = {"gk":[{"id":"the","word":"the", ...}]}
    for m in re.finditer(r'"word"\s*:\s*"([^"]+)"', txt):
        words.add(m.group(1).lower())
    return words

# ---- 解析已删除（复用 _chk_del_audit 的解析）----
sys.path.insert(0, os.path.join(BASE, "改进"))
from _chk_del_audit import parse

def main():
    corpus = load_corpus()
    print("主词库词条数（解析到）:", len(corpus))
    entries = parse()
    print("删除条目:", len(entries))

    # 关注：删了但成员在主词库里
    rows = []
    for h, d, code, grp, fn in entries:
        dl = d.lower()
        if dl in corpus:
            rows.append((h, d, code, grp, fn))
    print()
    print("=== 被删、但该形式在主词库里有独立词条：%d 条 ===" % len(rows))
    print("按原因代码分布：")
    for c, n in collections.Counter(r[2] for r in rows).most_common():
        print("   %-6s %d" % (c or "(无)", n))
    print()
    print("按来源文件：")
    for f, n in collections.Counter(r[4] for r in rows).most_common():
        print("   %-62s %d" % (f[:62], n))
    print()

    # 重点：以「不存在/生造/机械」为由删的（X/M/P/NOTIN）
    RISK = {"X", "M", "P", "NOTIN"}
    risky = [r for r in rows if r[2] in RISK]
    print("=== 高风险：以 不存在(X)/机械(M)/P/NOTIN 为由删，但词库里有 → %d 条 ===" % len(risky))
    out = os.path.join(BASE, "改进", "_chk_del_real_suspect.tsv")
    with open(out, "w", encoding="utf-8") as f:
        f.write("head\tmember\tcode\tgroup\tsrcfile\trelation\n")
        for h, d, c, g, fn in risky:
            try:
                r = relation(h, d)
            except Exception:
                r = "?"
            f.write("%s\t%s\t%s\t%s\t%s\t%s\n" % (h, d, c, g, fn, r))
    print("明细已写:", out)
    print()
    print("=== 前 50 条示例 ===")
    for h, d, c, g, fn in risky[:50]:
        print("   %-16s → %-18s [%s] 组:%s" % (h, d, c, g))

if __name__ == "__main__":
    main()
