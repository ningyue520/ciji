# -*- coding: utf-8 -*-
"""从 _syn_q/_all_ranked.json 生成详情页用的近义词数据 wordnote_syn.js（WN_SYN）。
结构： { 主词小写: [ [近义词, 中文, 档次, 辨析], ... ] }
用法: python _gen_syn_js.py
"""
import io, os, json
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "下方中文释义版", "源码")
ASSET = os.path.join(ROOT, "下方中文释义版", "壳工程", "app", "src", "main", "assets")

recs = json.load(io.open(os.path.join(ROOT, "改进", "_syn_q", "_all_ranked.json"), encoding="utf-8"))

g = OrderedDict()
seen = {}          # (主词, 近义词) -> 已存入的那条
conflicts = []     # 同一对词档次打架，留档待复核
for r in recs:
    main = r["main"].strip().lower()
    syn = r["syn"].strip()
    if not main or not syn:
        continue
    cn = r["cn"].strip()
    rank = r["rank"].strip()
    key = (main, syn)
    if key in seen:
        # 详情页是平铺列表，同一对词只留一条；不同义项的中文并进去
        e = seen[key]
        if cn and cn not in e[1].split("；"):
            e[1] = (e[1] + "；" + cn) if e[1] else cn
        if rank and rank != e[2]:
            # 同一对词在不同义项被判了不同档次，保留首个义项的判定，冲突留档
            conflicts.append((main, syn, e[2], rank, e[1]))
        if len(e) == 3 and r["note"].strip():
            e.append(r["note"].strip())
        continue
    e = [syn, cn, rank]
    n = r["note"].strip()
    if n:
        e.append(n)
    seen[key] = e
    g.setdefault(main, []).append(e)

# 主词排序，避免 diff 抖动
g = OrderedDict((k, g[k]) for k in sorted(g))
body = json.dumps(g, ensure_ascii=False, separators=(",", ":"))
js = ("/* 近义词档次数据 · 由 改进/_gen_syn_js.py 从《03_近义词》生成，勿手改\n"
      "   [近义词, 中文, 档次, 辨析]  档次：同=同级 / 高=书面·高级替换 / 基=最基础 */\n"
      "const WN_SYN=%s;\n" % body)

n_syn = sum(len(v) for v in g.values())
for d in (SRC, ASSET):
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "wordnote_syn.js")
    io.open(p, "w", encoding="utf-8", newline="").write(js)
    print("写出 %s  %d 字节" % (p, len(js.encode("utf-8"))))
print("主词 %d 个 / 近义词 %d 条" % (len(g), n_syn))

# 档次冲突留档，便于人工复核
rep = os.path.join(ROOT, "改进", "_syn_conflicts.tsv")
io.open(rep, "w", encoding="utf-8", newline="").write(
    "主词\t近义词\t采用档次\t另一义项档次\t合并后中文\n"
    + "\n".join("\t".join(c) for c in conflicts) + "\n")
print("档次冲突 %d 组，已写入 %s" % (len(conflicts), rep))
