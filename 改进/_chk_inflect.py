# -*- coding: utf-8 -*-
"""用 AGID 逐条核对 拓展/05_屈折变化 的每一张表。

判据来源：改进/_authority.py（AGID 101497 词条）
输出：改进/_chk_inflect_report.tsv

判定结果：
  OK        与 AGID 主形式一致
  CONFLICT  与 AGID 主形式不符（AGID 对此确定）
  UNCOVER   AGID 没有这个词 / 没有这个块，无法判定
  AGID-UNC AGID 自己标了 ? < ~ ! 或只有次选形式，不作为否证依据
"""

import glob
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _authority as A  # noqa: E402

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "拓展/05_屈折变化")
OUT = os.path.join(ROOT, "改进/_chk_inflect_report.tsv")

HEAD = re.compile(r"^## (.+?)　(.*)$")
BLK = re.compile(r"^\*\*(名词复数|动词三态|比较级 · 最高级)\*\*(?:〔(.+?)〕)?")
ROW = re.compile(r"^\|")


def clean(s):
    """剥掉中文括注，只留词形。"""
    s = s.strip()
    s = re.sub(r"（[^）]*）", "", s)
    s = re.sub(r"\([^)]*\)", "", s)
    s = s.replace("**", "").strip()
    return s


def parse(path):
    """返回 [(词头, 块名, 档, [单元格...])]"""
    out = []
    head, blk, kind = None, None, None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = HEAD.match(line)
        if m:
            head = m.group(1).strip()
            blk, kind = None, None
            continue
        m = BLK.match(line)
        if m:
            blk, kind = m.group(1), (m.group(2) or "")
            continue
        if not blk or not ROW.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or set("".join(cells)) <= set("-: "):
            continue
        if cells[0] in ("原形", "单数", "原级"):
            continue
        out.append((head, blk, kind, cells))
    return out


def split_forms(s):
    """一格内常写英美双式（got/gotten、bureaus/bureaux），拆成小写列表。

    不可数名词的复数列写的是「—」，必须当空处理——否则会被当成
    「我们给了个叫 — 的复数」而全线误报。
    """
    s = clean(s)
    if not s:
        return []
    out = [x.strip().lower() for x in s.split("/") if x.strip()]
    return [x for x in out if x not in ("—", "-", "无", "同形", "单复同形")]


def _verdict(ours, allf, sure):
    """我们的形式集合与 AGID 全部形式有交集即通过。"""
    if not ours:
        return "OK"
    if set(ours) & {x.lower() for x in allf}:
        return "OK"
    return "CONFLICT" if sure else "AGID-UNC"


def cmp_noun(head, cells):
    """| 单数 | 复数 |"""
    if len(cells) < 2:
        return "UNCOVER", "", ""
    ours = split_forms(cells[1])
    slots = A.agid_slots(head, "N")
    if not ours:
        return "OK", "", "我们标了无复数"
    if not slots:
        return "UNCOVER", "/".join(ours), "AGID 无该名词"
    allf, sure = slots[0]
    return _verdict(ours, allf, sure), "/".join(ours), "/".join(allf)


def cmp_verb(head, cells):
    """| 原形 | 过去式 | 过去分词 | 现在分词 | 三单 |"""
    if len(cells) < 5:
        return "UNCOVER", "", ""
    ours = [split_forms(x) for x in cells[1:5]]
    slots = A.agid_slots(head, "V")
    if not slots:
        return "UNCOVER", "/".join("|".join(o) for o in ours), "AGID 无该动词"
    if len(slots) >= 4:
        want = [slots[0], slots[1], slots[2], slots[3]]
    elif len(slots) == 3:
        want = [slots[0], slots[0], slots[1], slots[2]]
    else:
        return "UNCOVER", "/".join("|".join(o) for o in ours), "AGID 槽位不足"
    sure = all(s[1] for s in want)
    bad = []
    for i, (got, (allf, _)) in enumerate(zip(ours, want)):
        if not got:
            continue
        if not (set(got) & {x.lower() for x in allf}):
            bad.append("%s≠%s" % ("/".join(got), "/".join(allf)))
    lvl = ["过去式", "过去分词", "现在分词", "三单"]
    if not bad:
        return "OK", "|".join("/".join(o) for o in ours), "一致"
    return ("CONFLICT" if sure else "AGID-UNC"), \
        "|".join("/".join(o) for o in ours), "; ".join(bad)


def cmp_adj(head, cells):
    """| 原级 | 比较级 | 最高级 |"""
    if len(cells) < 3:
        return "UNCOVER", "", ""
    ours = [split_forms(x) for x in cells[1:3]]
    slots = A.agid_slots(head, "A")
    if not slots:
        return "UNCOVER", "/".join("|".join(o) for o in ours), "AGID 无该形容词"
    want = slots[:2] if len(slots) >= 2 else [slots[0], ([], slots[0][1])]
    sure = all(s[1] for s in want)
    bad = []
    for got, (allf, _) in zip(ours, want):
        if not got:
            continue
        if not (set(got) & {x.lower() for x in allf}):
            bad.append("%s≠%s" % ("/".join(got), "/".join(allf)))
    if not bad:
        return "OK", "|".join("/".join(o) for o in ours), "一致"
    return ("CONFLICT" if sure else "AGID-UNC"), \
        "|".join("/".join(o) for o in ours), "; ".join(bad)



def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(SRC, "*.md"))):
        for head, blk, kind, cells in parse(p):
            if blk == "名词复数":
                st, ours, auth = cmp_noun(head, cells)
            elif blk == "动词三态":
                st, ours, auth = cmp_verb(head, cells)
            else:
                st, ours, auth = cmp_adj(head, cells)
            rows.append((st, head, blk, kind, ours, auth))

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("# AGID 核对报告 · 由 _chk_inflect.py 生成\n")
        f.write("# 判定\t词头\t块\t档\t我们的值\tAGID值\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")

    import collections
    c = collections.Counter(r[0] for r in rows)
    print("总表数", len(rows))
    for k, v in c.most_common():
        print("  %-10s %5d" % (k, v))
    print()
    print("冲突按块分布:")
    c2 = collections.Counter(r[2] for r in rows if r[0] == "CONFLICT")
    for k, v in c2.most_common():
        print("  %-14s %4d" % (k, v))
    print("未覆盖按块分布:")
    c3 = collections.Counter(r[2] for r in rows if r[0] == "UNCOVER")
    for k, v in c3.most_common():
        print("  %-14s %4d" % (k, v))


if __name__ == "__main__":
    main()
