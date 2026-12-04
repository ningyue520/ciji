# -*- coding: utf-8 -*-
"""为 _chk_d2_inflect.tsv 的 1606 行生成带 WordNet 证据的判定建议表。

核心判据（沿用上一轮人工审查定下的口径）：
  「该形式在英语里有没有独立的定信用法」
  - 有独立词义（词典单列词条）→ 是分词形容词/名词化，留
  - 只是动词/名词的屈折，没有独立用法 → 纯屈折，该从派生表移除

信号：
  S1 WordNet 给 form 单列了与 head 无关的 synset（名词化 building / 形容词化 advanced）→ KEEP
  S2 WordNet 只有动词 synset 且释义与 head 同义 → 纯屈折 → DEL
  S3 词频排名进 5 万 → 有独立使用 → 需要看 S1/S2 再定
"""
import sys
from collections import Counter

sys.path.insert(0, r"D:/软件实现/单词记忆软件/改进")
import _authority as A

ROOT = r"D:/软件实现/单词记忆软件"


def load_d2():
    rows = []
    for line in open(ROOT + "/改进/_chk_d2_inflect.tsv", encoding="utf-8"):
        if line.startswith("#"):
            continue
        p = line.rstrip("\n").split("\t")
        if len(p) < 8:
            continue
        rows.append(p)
    return rows


def wn_info(w):
    """返回 [(pos, 该词在 synset 里的 lemma 名, 释义)]"""
    out = []
    try:
        from nltk.corpus import wordnet as wn
        for s in wn.synsets(w.lower()):
            names = [l.name().lower() for l in s.lemmas()]
            if w.lower() in names:
                out.append((s.pos(), s.name(), s.definition()))
    except Exception:
        pass
    return out


def main():
    rows = load_d2()
    out = []
    for r in rows:
        head, grp, form, pos, zh, aff, src, why = r[:8]
        # 只命中 A 槽的，AGID 机械 -er，直接判 AGID 错
        slots = {}
        for p in ("N", "V", "A"):
            fs = set()
            for allf, _ in A.agid_slots(head, p):
                fs |= {x.lower() for x in allf}
            slots[p] = fs
        f = form.lower()
        if f in slots["A"] and f not in slots["N"] and f not in slots["V"]:
            out.append((head, form, pos, zh, aff, why, "KEEP", "AGID形容词槽机械派生,非真屈折", ""))
            continue
        infos = wn_info(form)
        poss = Counter(p for p, _, _ in infos)
        # 独立词义：有 a/s（形容词/分词形容词）或 有与动词无关的 n
        has_adj = poss.get("a", 0) + poss.get("s", 0) > 0
        has_noun = poss.get("n", 0) > 0
        rank = A.freq_rank(form)
        desc = " | ".join("%s:%s" % (p, d[:44]) for p, _, d in infos[:3])
        if has_adj and not has_noun:
            v = ("KEEP", "WordNet单列形容词义(分词形容词)", desc)
        elif has_noun and has_adj:
            v = ("KEEP", "WordNet兼有名词/形容词独立义", desc)
        elif has_noun:
            v = ("KEEP", "WordNet单列名词义(名词化)", desc)
        elif poss.get("v", 0) > 0:
            v = ("DEL", "WordNet仅动词义,纯屈折", desc)
        elif not infos:
            v = ("DEL?", "WordNet无词义", desc)
        else:
            v = ("DEL?", "WordNet仅副词等", desc)
        out.append((head, form, pos, zh, aff, why, v[0], v[1], v[2]))

    with open(ROOT + "/改进/_d2_judge.tsv", "w", encoding="utf-8") as fh:
        fh.write("# 词头\t形式\t词性\t中文\t构词\t依据\t建议\t理由\tWordNet词义\n")
        for t in out:
            fh.write("\t".join(t) + "\n")

    print("写出", len(out), "行 → 改进/_d2_judge.tsv")
    print()
    for k, v in Counter(t[6] for t in out).most_common():
        print("  %-6s %5d" % (k, v))
    print()
    for k, v in Counter((t[6], t[4]) for t in out).most_common(20):
        print("  %-6s %-8s %5d" % (k[0], k[1], v))


if __name__ == "__main__":
    main()
