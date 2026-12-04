# -*- coding: utf-8 -*-
"""摸清近义词/短语数据的三层覆盖关系：
  1) 03_近义词/*.md 新格式（- 词【同|高|基】中文|辨析）
  2) 03_近义词/*.md 旧表格（| **词** | 中文 | ≈/≈?/≠ | 辨析 |）
  3) 08_第一梯队/05_json/第一批971_汇总.json（syns.swap = ≈/≈?/≠）
再看短语有没有例证字段。
"""
import os, re, glob, json, collections

ROOT = r"D:/软件实现/单词记忆软件/拓展"
SYN = os.path.join(ROOT, "03_近义词")
PHR = os.path.join(ROOT, "01_短语")
JSN = os.path.join(ROOT, "08_第一梯队_971词", "05_json", "第一批971_汇总.json")

RE_HEAD = re.compile(r"^##\s+([A-Za-z][A-Za-z' \-]*?)\s*(?:　|$|\s)")
RE_NEW = re.compile(r"^-\s*([A-Za-z][A-Za-z' \-]*?)【([同高基反])】(.+?)(?:\|(.*))?$")
RE_TBL = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*([^|]*?)\s*\|\s*(≈\?|≈|≠)?\s*\|\s*([^|]*?)\s*\|")

new_words, tbl_words = set(), set()
new_ranks = collections.Counter()
per_word_new = {}
per_word_tbl = {}

for f in sorted(glob.glob(os.path.join(SYN, "*.md"))):
    cur = None
    for ln in open(f, encoding="utf-8"):
        ln = ln.rstrip("\n")
        m = RE_HEAD.match(ln)
        if m:
            cur = m.group(1).strip().lower()
            continue
        if not cur:
            continue
        m = RE_NEW.match(ln.strip())
        if m:
            new_words.add(cur)
            new_ranks[m.group(2)] += 1
            per_word_new.setdefault(cur, []).append((m.group(1), m.group(2)))
            continue
        m = RE_TBL.match(ln.strip())
        if m and m.group(3):
            tbl_words.add(cur)
            per_word_tbl.setdefault(cur, []).append((m.group(1), m.group(3)))

js = json.load(open(JSN, encoding="utf-8"))
js_words = set(w["word"].lower() for w in js)

print("=== 词头覆盖 ===")
print("新格式 md 覆盖词数 :", len(new_words))
print("旧表格 md 覆盖词数 :", len(tbl_words))
print("两者都有           :", len(new_words & tbl_words))
print("只有旧表格         :", len(tbl_words - new_words))
print("汇总 JSON 词数      :", len(js_words))
print("JSON 有、新格式没有 :", len(js_words - new_words))
print("新格式有、JSON 没有 :", len(new_words - js_words))

print("\n=== 新格式级别分布（条目数） ===")
for k, v in new_ranks.most_common():
    print("  【%s】 %d 条" % (k, v))

print("\n=== 只有旧表格、没有新格式的词（前 12 个） ===")
only = sorted(tbl_words - new_words)
print("  ", ", ".join(only[:12]), "…" if len(only) > 12 else "")

print("\n=== 同一词两套都有、条目对不上的例子 ===")
shown = 0
for w in sorted(new_words & tbl_words):
    if shown >= 4:
        break
    print("  %s  新: %s" % (w, per_word_new[w]))
    print("  %s  旧: %s" % (" " * len(w), per_word_tbl[w]))
    shown += 1

# 短语：有没有例证
print("\n=== 短语数据 ===")
p_new = collections.Counter()
sample = []
for f in sorted(glob.glob(os.path.join(PHR, "*.md")))[:40]:
    for ln in open(f, encoding="utf-8"):
        if ln.startswith("|") and "---" not in ln and "短语" not in ln:
            cols = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cols) >= 4:
                p_new["行数"] += 1
                if len(sample) < 3:
                    sample.append(cols)
print("短语行数(前40文件):", p_new["行数"])
for s in sample:
    print("  列:", s)

# JSON 里 phrases 有没有例证
print("\nJSON phrases 字段样例:")
for w in js[:2]:
    print(" ", w["word"], json.dumps(w.get("phrases", [])[:2], ensure_ascii=False))
