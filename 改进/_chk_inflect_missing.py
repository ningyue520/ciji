# -*- coding: utf-8 -*-
"""反向缺失检查：我们的基础词库里，哪些词 AGID 有屈折记录、但我们没生成屈折表。

05_屈折变化 由 _gen_inflect.py 规则生成。本脚本找出「词在基础库、AGID 有屈折、
但 05_屈折变化没有对应表」的词，作为潜在缺失。"""
import sys, glob, os, re

sys.path.insert(0, r"D:/软件实现/单词记忆软件/改进")
import _authority as A

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "拓展/05_屈折变化")

# 我们已有的屈折表词头
ours = {}
for p in sorted(glob.glob(os.path.join(SRC, "*.md"))):
    for line in open(p, encoding="utf-8"):
        m = re.match(r"##\s+(\S+)", line)
        if m:
            ours[m.group(1).lower()] = True

# 基础词库词头
heads = set()
for p in sorted(glob.glob(os.path.join(ROOT, "拓展/00_基础词条", "*.md"))):
    if "全量" not in p:
        continue
    for line in open(p, encoding="utf-8"):
        if line.startswith("## "):
            continue
        c = line.split("|")
        if len(c) >= 2 and re.match(r"^[A-Za-z]", c[0].strip()):
            heads.add(c[0].strip().lower())

agid = A.load_agid()
missing = {"V": [], "N": [], "A": []}
for h in heads:
    e = agid.get(h)
    if not e:
        continue
    for pos in ("V", "N", "A"):
        if pos in e and h not in ours:
            missing[pos].append(h)

print("基础词库词头数:", len(heads))
print("AGID 收录:", len(agid))
print("我们已有屈折表:", len(ours))
print()
print("缺失（AGID 有屈折、我们没表）:")
for pos, lst in missing.items():
    print("  %s: %d 条" % (pos, len(lst)))
    print("    样例:", ", ".join(lst[:15]))

# 输出文件供后续补
with open(os.path.join(ROOT, "改进/_inflect_missing.tsv"), "w", encoding="utf-8") as f:
    f.write("# 词头\t词性\tAGID值\n")
    for pos, lst in missing.items():
        for h in lst:
            slots = A.agid_slots(h, pos)
            f.write("%s\t%s\t%s\n" % (h, pos, " | ".join("/".join(x) for x, _ in slots)))
print("\n写出 改进/_inflect_missing.tsv")
