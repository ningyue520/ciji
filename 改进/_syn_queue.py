# -*- coding: utf-8 -*-
"""把表格版近义词全部导成批次文件，供逐条判档。

表结构有两种（已有先例，不要发明新格式）：
  5 列：| **词** | 中文 | ≈/≈?/≠ | 辨析 | 在库 |
  6 列：| **词** | 中文 | ≈/≈?/≠ | 【同】 | 辨析 | 在库 |   ← 只做了 87 行，后面补齐成这个
输出到 改进/_syn_q/NN.txt，格式： 序号\t主词\t近义词\t中文\t辨析
"""
import os, re, glob, json

D = r"D:/软件实现/单词记忆软件/拓展/03_近义词"
OUT = r"D:/软件实现/单词记忆软件/改进/_syn_q"
BATCH = 400

os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.txt")):
    os.remove(f)

RE_HEAD = re.compile(r"^##\s+([A-Za-z][A-Za-z' \-]*?)\s*(?:　|$)")
RE_W = re.compile(r"^\*\*(.+?)\*\*$")

rows = []
for f in sorted(glob.glob(os.path.join(D, "*.md"))):
    cur = None
    for ln in open(f, encoding="utf-8"):
        s = ln.strip()
        m = RE_HEAD.match(s)
        if m:
            cur = m.group(1).strip()
            continue
        if not s.startswith("|") or "---" in s or "近义词" in s:
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) < 5:
            continue
        mw = RE_W.match(cols[0])
        if not mw or not cur:
            continue
        if len(cols) >= 6:
            rank_raw, note, inbook = cols[3], cols[4], cols[5]
        else:
            rank_raw, note, inbook = "", cols[3], cols[4]
        r = re.search(r"【(.)】", rank_raw)
        rows.append({
            "file": os.path.basename(f),
            "main": cur,
            "syn": mw.group(1),
            "cn": cols[1],
            "swap": cols[2],
            "rank": r.group(1) if r else "",
            "note": note,
            "inbook": inbook,
            "raw": s,
        })

print("总条目:", len(rows))
print("已有档次:", sum(1 for r in rows if r["rank"]), " 待判:", sum(1 for r in rows if not r["rank"]))

todo = [r for r in rows if not r["rank"]]
n = 0
for i in range(0, len(todo), BATCH):
    n += 1
    chunk = todo[i:i + BATCH]
    p = os.path.join(OUT, "%02d.txt" % n)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        for j, r in enumerate(chunk, 1):
            fh.write("%d\t%s ← %s\t%s\t%s\n" % (
                i + j, r["main"], r["syn"], r["cn"], r["note"][:46]))
    print("  批 %02d: %d 条  %s" % (n, len(chunk), p))
print("共 %d 批" % n)

# 完整数据留给回写用
json.dump(rows, open(os.path.join(OUT, "_all.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)
print("全量索引: _all.json")
