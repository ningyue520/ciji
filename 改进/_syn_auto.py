# -*- coding: utf-8 -*-
"""给表格版近义词分档（同/高/基）的第 1 步：用辨析文本自带的语体判断先定档。

为什么能自动：这批辨析里本来就写着「更正式」「口语化」「最泛」「档次相当」这类判断
（是采集时写下的，不是我现在编），直接映射成 高/基/同 即可。
抽不出明确线索的，留空，后面交给人判（导出成精简清单）。

输出：
  改进/_syn_q/_auto.json   {序号: "高"|"同"|"基"}   规则定档结果
  改进/_syn_q/NN.txt       剩余待判条目（只给 近义词|中文，省上下文）
"""
import os, re, glob, json

D = r"D:/软件实现/单词记忆软件/拓展/03_近义词"
OUT = r"D:/软件实现/单词记忆软件/改进/_syn_q"
BATCH = 450

os.makedirs(OUT, exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.txt")):
    os.remove(f)

RE_HEAD = re.compile(r"^##\s+([A-Za-z][A-Za-z' \-]*?)\s*(?:　|$)")
RE_W = re.compile(r"^\*\*(.+?)\*\*$")

# 语体线索：出现即说明「近义词相对主词」的档次
HI = ["更正式", "更书面", "书面色彩", "书面语", "书面且", "偏正式", "语域偏正式",
      "庄重", "文雅", "文学", "学术", "多见于书面", "官方文件", "法律用语", "法律用语",
      "术语", "专业", "正式文体", "正式说法", "委婉", "雅语", "旧语", "古旧", "文语"]
LO = ["口语化", "口语色彩", "更口语", "最口语", "最泛", "更泛", "最通用", "更通用",
      "更常用", "最常用", "更基础", "日常", "通俗", "俚", "随便", "大白话", "口语说法", "口语搭配"]
SAME = ["档次相当", "同义", "基本同义", "可互换", "同义反复"]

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
        rows.append({"file": os.path.basename(f), "main": cur, "syn": mw.group(1),
                     "cn": cols[1], "swap": cols[2], "rank": r.group(1) if r else "",
                     "note": note, "inbook": inbook})

auto = {}
for i, r in enumerate(rows, 1):
    if r["rank"]:
        continue
    n = r["note"]
    # 「X 比 Y 更正式」这种句式方向相反，先跳过交给人判
    if re.search(r"比.{1,12}更(正式|书面|口语)", n):
        continue
    if any(w in n for w in SAME):
        auto[i] = "同"
    elif any(w in n for w in HI):
        auto[i] = "高"
    elif any(w in n for w in LO):
        auto[i] = "基"

todo = [(i, r) for i, r in enumerate(rows, 1) if not r["rank"] and i not in auto]
print("总条目 %d | 原有档次 %d | 规则定档 %d | 待判 %d" % (
    len(rows), sum(1 for r in rows if r["rank"]), len(auto), len(todo)))
import collections
print("规则定档分布:", collections.Counter(auto.values()))

n = 0
for k in range(0, len(todo), BATCH):
    n += 1
    chunk = todo[k:k + BATCH]
    with open(os.path.join(OUT, "%02d.txt" % n), "w", encoding="utf-8", newline="\n") as fh:
        for idx, r in chunk:
            fh.write("%d\t%s|%s\n" % (idx, r["syn"], r["cn"]))
    print("  批 %02d: %d 条" % (n, len(chunk)))

json.dump(rows, open(os.path.join(OUT, "_all.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)
json.dump(auto, open(os.path.join(OUT, "_auto.json"), "w", encoding="utf-8"),
          ensure_ascii=False)
print("共 %d 批精简清单（只含 近义词|中文）" % n)
