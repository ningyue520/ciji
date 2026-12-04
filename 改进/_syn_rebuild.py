# -*- coding: utf-8 -*-
"""从《拓展/03_近义词/*.md》重建 _all_ranked.json —— md 是唯一真相源。

库里有两套写法，都要吃：
  表格版  | **deed** | 行为；事迹 | 【高】 | deed 偏重… | ✓ |
  行版    - house【基】房子|house 指供人居住的建筑物本身…

早先的流水线是 md→队列→人工判档→回写 md，判档结果只存在批次文件里，
md 一改 json 就脱节。改成每次都从 md 重建，改 md 就等于改数据。

用法： python _syn_rebuild.py
"""
import io
import os
import re
import glob
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QB = os.path.join(ROOT, "拓展", "03_近义词")
OUT = os.path.join(ROOT, "改进", "_syn_q", "_all_ranked.json")

RE_H = re.compile(r"^##\s+(.+?)\s*$")
RE_TBL = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|(.+)$")
RE_BUL = re.compile(r"^-\s*(.+?)【(.)】(.+)$")
RANKS = set("同高基反")

recs = []
stat = {"tbl": 0, "bul": 0, "skip": 0}

for f in sorted(glob.glob(os.path.join(QB, "*.md"))):
    name = os.path.basename(f)
    if name == "说明.md":
        continue
    main = None
    for ln, l in enumerate(io.open(f, encoding="utf-8").read().split("\n"), 1):
        m = RE_H.match(l)
        if m:
            main = m.group(1).strip()
            continue
        if not main:
            continue

        m = RE_TBL.match(l)
        if m:
            syn = m.group(1).strip()
            cells = [c.strip() for c in m.group(2).split("|")]
            # cells: 中文 | 级别 | 辨析 | 在库 (可能多出尾空)
            if len(cells) < 3:
                stat["skip"] += 1
                continue
            cn, rk, note = cells[0], cells[1], cells[2]
            inbook = cells[3] if len(cells) > 3 else ""
            rk = rk.strip("【】").strip()
            if rk not in RANKS:
                stat["skip"] += 1
                continue
            recs.append({"file": name, "main": main, "syn": syn, "cn": cn,
                         "swap": rk, "rank": rk, "note": note, "inbook": inbook})
            stat["tbl"] += 1
            continue

        m = RE_BUL.match(l)
        if m:
            syn = m.group(1).strip()
            rk = m.group(2).strip()
            rest = m.group(3)
            if rk not in RANKS:
                stat["skip"] += 1
                continue
            if "|" in rest:
                cn, note = rest.split("|", 1)
            else:
                cn, note = rest, ""
            # 超纲标记常写在辨析里，inbook 从中文尾部取
            inbook = "（超纲）" if "超纲" in cn else "✓"
            cn = cn.replace("（超纲）", "").strip()
            note = note.strip()
            if "（超纲）" in note or "超纲" in note:
                inbook = "（超纲）"
            recs.append({"file": name, "main": main, "syn": syn, "cn": cn,
                         "swap": rk, "rank": rk, "note": note, "inbook": inbook})
            stat["bul"] += 1
            continue

os.makedirs(os.path.dirname(OUT), exist_ok=True)
io.open(OUT, "w", encoding="utf-8", newline="").write(json.dumps(recs, ensure_ascii=False))
print("表格 %d + 行版 %d = %d 条（跳过 %d）" % (stat["tbl"], stat["bul"], len(recs), stat["skip"]))
print("主词 %d 个" % len(set(r["main"].lower() for r in recs)))
print("写出 %s  %d 字节" % (OUT, os.path.getsize(OUT)))
