#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
义项顺序审计：判断「同一词性里，第一义项是不是被后面的义项反超」。

信号只用仓库里已有的、且是人工校对过的东西：
  · 该词的例句译文（02_例句 → WN_EG 的第 4 段）
  · 该词的常用搭配译文（01_短语 → WN_PH 第 3 列）
两者都按「义项文本是否出现在译文里」计数。第一个义项 0 次、后面某个义项 ≥1 次 → 疑似顺序错。
只读，输出样例与规模。
"""
import json, os, re
from collections import defaultdict

SRC = r"D:\软件实现\单词记忆软件\下方中文释义版\源码"
SENSE_SPLIT = re.compile(r"[；;]")


def load_js(name):
    raw = open(os.path.join(SRC, name), encoding="utf-8").read()
    return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])


def senses(text):
    return [s.strip() for s in SENSE_SPLIT.split(str(text or "")) if s.strip()]


def norm(s):
    return re.sub(r"[\s，,。.、（）()]", "", str(s or ""))


def main():
    eg = load_js("wordnote_eg.js")
    ph = load_js("wordnote_ph.js")

    suspects = []
    for wid, groups in eg.items():
        # 证据池：该词所有例句译文 + 搭配译文
        pool = []
        for g in groups:
            for e in (g[3] or []):
                if len(e) > 1 and e[1]:
                    pool.append(norm(e[1]))
        for row in ph.get(wid) or []:
            if len(row) > 2 and row[2]:
                pool.append(norm(row[2]))
        if not pool:
            continue
        joined = " || ".join(pool)

        for g in groups:
            lst = senses(g[1])
            if len(lst) < 2:
                continue
            cnt = [joined.count(norm(s)) for s in lst]
            if cnt[0] == 0 and max(cnt[1:]) >= 1:
                best = max(range(1, len(lst)), key=lambda i: cnt[i])
                suspects.append({
                    "word": wid, "pos": g[0], "senses": lst,
                    "cnt": cnt, "should_first": lst[best],
                })
                break

    print("同一词性里「首义项 0 证据、后义项有证据」：%d 词" % len(suspects))
    print("\n=== 前 40 ===")
    for s in suspects[:40]:
        print("%-16s %-4s %s   证据%s  → 建议首位: %s" % (
            s["word"], s["pos"], "；".join(s["senses"]), s["cnt"], s["should_first"]))

    # 分布：该词在多少词书里
    books = load_js("wordnote_books.js")
    tag = {}
    for w in books["top2w"]:
        tag.setdefault(w["id"], w.get("tags") or [])
    from collections import Counter
    c = Counter()
    for s in suspects:
        for t in tag.get(s["word"], []):
            c[t] += 1
    print("\n按词书：", dict(c))
    json.dump(suspects, open(r"D:\软件实现\单词记忆软件\改进\_audit_sense_order.json", "w",
                             encoding="utf-8"), ensure_ascii=False, indent=1)
    print("已写 改进/_audit_sense_order.json")


if __name__ == "__main__":
    main()
