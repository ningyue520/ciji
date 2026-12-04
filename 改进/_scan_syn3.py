# -*- coding: utf-8 -*-
"""统计表格版近义词条目总量，并看看「辨析」文本里有哪些可用的语体线索词。
目的：评估 1464 词全量评档的工作量，以及能不能靠规则先打一批高置信度的。
"""
import os, re, glob, collections

D = r"D:/软件实现/单词记忆软件/拓展/03_近义词"
RE_HEAD = re.compile(r"^##\s+([A-Za-z][A-Za-z' \-]*?)\s*(?:　|$)")
RE_TBL = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*([^|]*?)\s*\|\s*(≈\?|≈|≠)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|")

rows = []
files = []
for f in sorted(glob.glob(os.path.join(D, "*.md"))):
    cur = None
    n0 = len(rows)
    for ln in open(f, encoding="utf-8"):
        ln = ln.rstrip("\n")
        m = RE_HEAD.match(ln)
        if m:
            cur = m.group(1).strip().lower()
            continue
        m = RE_TBL.match(ln.strip())
        if m and cur:
            rows.append({"f": os.path.basename(f), "main": cur, "syn": m.group(1).strip(),
                         "cn": m.group(2).strip(), "swap": m.group(3),
                         "note": m.group(4).strip(), "inbook": m.group(5).strip()})
    if len(rows) > n0:
        files.append((os.path.basename(f), len(rows) - n0))

print("表格版文件数:", len(files), " 条目总数:", len(rows))
print("每文件条目数: min=%d max=%d 平均=%.1f" % (
    min(c for _, c in files), max(c for _, c in files), len(rows) / len(files)))
print("主词去重:", len(set(r["main"] for r in rows)))
print("可替换分布:", collections.Counter(r["swap"] for r in rows))
print("在库分布:", collections.Counter(r["inbook"] for r in rows))

# 辨析文本里的语体线索
CUES = {
    "书面/正式": ["书面", "正式", "文雅", "庄重", "雅", "公文", "法律", "学术"],
    "口语/日常": ["口语", "日常", "随意", "通俗", "俚", "随便", "常用", "泛指"],
    "更强/更重": ["更重", "更强", "语气", "强烈", "激烈", "强硬", "严重"],
    "更轻/更弱": ["更轻", "较弱", "轻微", "缓和", "温和", "客气"],
    "搭配不同": ["搭配", "多用于", "常用于", "后接", "不与", "不能接"],
}
hit = collections.Counter()
for r in rows:
    for k, ws in CUES.items():
        if any(w in r["note"] for w in ws):
            hit[k] += 1
print("\n辨析文本线索命中（条数 / 占比）:")
for k, v in hit.most_common():
    print("  %-10s %4d  %.1f%%" % (k, v, 100.0 * v / len(rows)))
no_cue = sum(1 for r in rows if not any(any(w in r["note"] for w in ws) for ws in CUES.values()))
print("  完全没有线索词: %d  %.1f%%" % (no_cue, 100.0 * no_cue / len(rows)))

print("\n样例（前 8 条）:")
for r in rows[:8]:
    print("  %-8s <- %-14s %-10s %-4s %s" % (r["main"], r["syn"], r["cn"], r["swap"], r["note"][:52]))
