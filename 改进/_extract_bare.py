# -*- coding: utf-8 -*-
import re, glob
from collections import Counter, defaultdict
BASE = r"D:\软件实现\单词记忆软件\拓展\02_例句"
REAL = ("词典","真题","朗文","牛津","柯林斯")
files = sorted(glob.glob(BASE + "/*.md"))
words = {}
for f in files:
    if f.endswith("说明.md"):
        continue
    cur = None
    for l in open(f, encoding="utf-8"):
        l = l.rstrip("\n")
        mh = re.match(r'^##\s+(\S+)', l)
        if mh:
            if cur:
                words[cur['word']] = cur
            tags = []
            for br in re.findall(r'\[([^\]]+)\]', l):
                for t in re.split(r'[·/]', br):
                    t = t.strip()
                    if t: tags.append(t)
            cur = {"word": mh.group(1), "tags": tags, "senses": []}
            continue
        ms = re.match(r'^\*\*义\s*(\d+)\*\*', l)
        if ms and cur is not None:
            lv = ""
            mlev = re.search(r'〔([^〕]+)〕', l)
            if mlev: lv = mlev.group(1).strip()
            # 释义：义 N ** 与 〔级别〕 之间的文字
            defi = l
            if mlev: defi = l[:mlev.start()]
            defi = re.sub(r'^\*\*义\s*\d+\*\*', '', defi).strip()
            cur["senses"].append({"idx": int(ms.group(1)), "level": lv,
                                  "en": 0, "zh": 0, "real": False,
                                  "def": defi})
            continue
        st = l.strip()
        if st.startswith("- EN") or st.startswith("-EN"):
            if cur and cur["senses"]: cur["senses"][-1]["en"] += 1
            continue
        if st.startswith("- ZH") or st.startswith("-ZH"):
            if cur and cur["senses"]: cur["senses"][-1]["zh"] += 1
            continue
        if st.startswith("- 源") or st.startswith("-源"):
            msrc = re.search(r'[:：]\s*(.+)$', st)
            s = msrc.group(1).strip() if msrc else st[3:].strip()
            if cur and cur["senses"]:
                if any(s.startswith(p) for p in REAL):
                    cur["senses"][-1]["real"] = True
            continue
if cur:
    words[cur['word']] = cur

# ---- 找出"有裸义"的词 ----
bare_words = []   # 任一义无例句
for w in words.values():
    if any(s['en']==0 for s in w['senses']):
        bare_words.append(w)

# 把"裸义"拆成：重要裸义(high/mid) vs 罕用裸义(low)
imp_bare = []   # 重要义且无例句 -> 必补
low_bare = []   # low 且无例句 -> 可不补
for w in bare_words:
    for s in w['senses']:
        if s['en']==0:
            rec = (w['word'], s['idx'], s['level'] or '未标', s['def'], ' '.join(w['tags']))
            if s['level'] in ('high','mid') or (s['level']=='' and s['idx']==1):
                # 未标级别且是义1，按惯例视为重要
                imp_bare.append(rec)
            elif s['level']=='low':
                low_bare.append(rec)
            else:
                # 未标且非义1：归入重要(保守)
                imp_bare.append(rec)

uniq_bare_words = len(bare_words)
uniq_words_with_imp = len({r[0] for r in imp_bare})

print("=== 精确拆分 ===")
print("含任一裸义的词(去重):", uniq_bare_words)
print("  └ 其中有重要裸义(high/mid/义1)的词(去重):", uniq_words_with_imp)
print("重要裸义条数(必补):", len(imp_bare))
print("罕用裸义(low,可不补):", len(low_bare))

# 重要裸义按级别分布
ibc = Counter(r[2] for r in imp_bare)
print("重要裸义级别分布:", dict(ibc))
# 重要裸义按考试书(词维度,去重)
ibbook = Counter()
for r in imp_bare:
    for b in r[4].split():
        if b in ("高考","四级","六级","考研"):
            ibbook[b]+=1
print("重要裸义词-考试书(去重计数,重叠):", dict(ibbook))

# ---- 输出清单 ----
def row(r):
    return "| %s | 义%d | %s | %s | %s |" % (r[0], r[1], r[2], r[3][:40], r[4])

L = ["# 重要裸义清单（必补：high/mid/义1 且无任何例句）", ""]
L.append("> 共 %d 条，涉及 %d 个词。这些才是真正【完全没例句且按规矩必须有】的缺口。" % (len(imp_bare), uniq_words_with_imp))
L.append("")
L.append("| 词 | 义 | 级别 | 释义(截取) | 考试书 |")
L.append("|----|----|------|-----------|--------|")
for r in sorted(imp_bare, key=lambda x:(x[4],x[0],x[1])):
    L.append(row(r))
open(r"D:\软件实现\单词记忆软件\改进\_bare_important.md","w",encoding="utf-8").write("\n".join(L))

L2 = ["# 罕用裸义清单（low，按规定可不补）", ""]
L2.append("> 共 %d 条。这些义项级别标为 low（罕用义），按约定可不配例句，列出供参考。" % len(low_bare))
L2.append("")
L2.append("| 词 | 义 | 级别 | 释义(截取) | 考试书 |")
L2.append("|----|----|------|-----------|--------|")
for r in sorted(low_bare, key=lambda x:(x[0],x[1])):
    L2.append(row(r))
open(r"D:\软件实现\单词记忆软件\改进\_bare_low.md","w",encoding="utf-8").write("\n".join(L2))
print("\n已写出 _bare_important.md 和 _bare_low.md")
