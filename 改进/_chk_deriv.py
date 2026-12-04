# -*- coding: utf-8 -*-
"""用 WordNet + nltk 词表 + AGID 三份外部数据核对 拓展/06_派生词。

三条独立判据：
  1. 存在性 —— 派生词在不在英语里（234377 词表 / WordNet / AGID 任一命中即算存在）
  2. 屈折性 —— 这个形式是不是 head 自己的屈折变化（AGID 的槽位判定）
  3. 派生关系 —— WordNet 登记的 head 派生相关词里有没有它

输出四份清单到 改进/：
  _chk_d1_notword.tsv   不在任何词表里（疑似生造）
  _chk_d2_inflect.tsv   其实是 head 的屈折形式（和屈折表重复）
  _chk_d3_relation.tsv  WordNet 有 head 的派生记录、但不含这个词
  _chk_d4_summary.txt   各分组统计

⚠ 这三条都只作「否证线索」：WordNet 派生关系覆盖不全，不在里面
  不代表关系是假的（很多合法派生 WordNet 没收）。所以清单要人工过。
"""

import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _authority as A  # noqa: E402

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "拓展/06_派生词")

GRP = re.compile(r"^\*\*([^*]+)\*\*")
HEAD = re.compile(r"^## (.+?)(?:　|$)")
ROW = re.compile(
    r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$"
)


def rows():
    for p in sorted(glob.glob(os.path.join(SRC, "*.md"))):
        head, grp = None, None
        for line in open(p, encoding="utf-8"):
            line = line.rstrip("\n")
            m = HEAD.match(line)
            if m:
                head, grp = m.group(1).strip(), None
                continue
            m = GRP.match(line)
            if m:
                grp = m.group(1).strip()
                continue
            m = ROW.match(line)
            if not m or not head:
                continue
            form, pos, zh, affix, src = [x.strip() for x in m.groups()]
            if form == "派生词" or set(form) <= set("-: "):
                continue
            yield head, grp, form, pos, zh, affix, src


def main():
    total = 0
    n1 = n2 = n3 = 0
    f1 = open(os.path.join(ROOT, "改进/_chk_d1_notword.tsv"), "w", encoding="utf-8")
    f2 = open(os.path.join(ROOT, "改进/_chk_d2_inflect.tsv"), "w", encoding="utf-8")
    f3 = open(os.path.join(ROOT, "改进/_chk_d3_relation.tsv"), "w", encoding="utf-8")
    for f in (f1, f2, f3):
        f.write("# 词头\t分组\t派生词\t词性\t中文\t构词\t来源\n")

    import collections
    stat = collections.Counter()
    grp_stat = collections.defaultdict(collections.Counter)

    for head, grp, form, pos, zh, affix, src in rows():
        total += 1
        fl = form.lower()
        grp_stat[grp]["总行"] += 1

        # 1 存在性
        exists = A.in_wordlist(fl) or A.wn_exists(fl) or (fl in A.load_agid())
        if not exists:
            n1 += 1
            grp_stat[grp]["不在词表"] += 1
            f1.write("\t".join([head, grp or "", form, pos, zh, affix, src]) + "\n")

        # 2 屈折性
        isinf, why = A.is_inflection_of(head, form)
        if isinf and why != "同形":
            n2 += 1
            grp_stat[grp]["实为屈折"] += 1
            f2.write("\t".join([head, grp or "", form, pos, zh, affix, src, why]) + "\n")

        # 3 派生关系（仅当 WordNet 对 head 有派生记录时才判）
        der = A.wn_derived(head)
        if der and fl not in der and not isinf:
            n3 += 1
            grp_stat[grp]["关系存疑"] += 1
            f3.write("\t".join([head, grp or "", form, pos, zh, affix, src]) + "\n")

    for f in (f1, f2, f3):
        f.close()

    print("派生总行数", total)
    print("  不在任何权威词表 :", n1)
    print("  实为屈折形式     :", n2)
    print("  WordNet 关系存疑 :", n3)
    print()
    print("按分组：")
    for g, c in sorted(grp_stat.items(), key=lambda x: -x[1]["总行"]):
        print("  %-12s 总%6d  不在词表%5d  实为屈折%5d  关系存疑%5d"
              % (g, c["总行"], c["不在词表"], c["实为屈折"], c["关系存疑"]))


if __name__ == "__main__":
    main()
