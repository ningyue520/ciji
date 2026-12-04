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
                    if t:
                        tags.append(t)
            cur = {"word": mh.group(1), "tags": tags, "senses": []}
            continue
        ms = re.match(r'^\*\*义\s*(\d+)\*\*', l)
        if ms and cur is not None:
            lv = ""
            mlev = re.search(r'〔([^〕]+)〕', l)
            if mlev:
                lv = mlev.group(1).strip()
            cur["senses"].append({"idx": int(ms.group(1)), "level": lv, "en": 0, "zh": 0, "real": False, "srcs": []})
            continue
        st = l.strip()
        if st.startswith("- EN") or st.startswith("-EN"):
            if cur and cur["senses"]:
                cur["senses"][-1]["en"] += 1
            continue
        if st.startswith("- ZH") or st.startswith("-ZH"):
            if cur and cur["senses"]:
                cur["senses"][-1]["zh"] += 1
            continue
        if st.startswith("- 源") or st.startswith("-源"):
            msrc = re.search(r'[:：]\s*(.+)$', st)
            s = msrc.group(1).strip() if msrc else st[3:].strip()
            if cur and cur["senses"]:
                cur["senses"][-1]["srcs"].append(s)
                if any(s.startswith(p) for p in REAL):
                    cur["senses"][-1]["real"] = True
            continue
if cur:
    words[cur['word']] = cur

n_words = len(words)
n_senses = sum(len(w['senses']) for w in words.values())
n_en = sum(s['en'] for w in words.values() for s in w['senses'])
n_zh = sum(s['zh'] for w in words.values() for s in w['senses'])
n_sw_en = sum(1 for w in words.values() for s in w['senses'] if s['en'] > 0)
n_sw_zh = sum(1 for w in words.values() for s in w['senses'] if s['zh'] > 0)
n_sw_real = sum(1 for w in words.values() for s in w['senses'] if s['real'])
src_c = Counter()
for w in words.values():
    for s in w['senses']:
        for sc in s['srcs']:
            src_c[sc] += 1
print("=== 例句册总览 ===")
print("词数:", n_words, "| 义项数:", n_senses)
print("例句 EN 行:", n_en, "| ZH 行:", n_zh)
print("有例句(EN)的义项: %d/%d = %.1f%%" % (n_sw_en, n_senses, 100*n_sw_en/n_senses))
print("有中文(ZH)的义项: %d/%d = %.1f%%" % (n_sw_zh, n_senses, 100*n_sw_zh/n_senses))
print("有真实来源的义项: %d/%d = %.1f%%" % (n_sw_real, n_senses, 100*n_sw_real/n_senses))
real_total = sum(v for k,v in src_c.items() if any(k.startswith(p) for p in REAL))
ai_total = sum(v for k,v in src_c.items() if k.startswith("AI"))
print("来源分布:", dict(src_c))
print("真实源例句条数:", real_total, "| AI源例句条数:", ai_total,
      "| 真实占 %.1f%%" % (100*real_total/(real_total+ai_total) if (real_total+ai_total) else 0))

print("\n=== 按义项级别覆盖率 ===")
lev = defaultdict(lambda: [0,0,0,0])
for w in words.values():
    for s in w['senses']:
        k = s['level'] or '未标'
        lev[k][0] += 1
        if s['en'] > 0: lev[k][1] += 1
        if s['real']: lev[k][2] += 1
        if s['zh'] > 0: lev[k][3] += 1
for k,(t,he,r,z) in sorted(lev.items()):
    print("  %s: 义项%d | 有例句%d(%.0f%%) | 有真实%d(%.0f%%) | 有中文%d(%.0f%%)" %
          (k,t,he,100*he/t,r,100*r/t,z,100*z/t))

print("\n=== 按考试级别(词维度) ===")
bs = defaultdict(lambda: {"w":0,"yi1_real":0,"any_missing":0,"yi1_missing_zh":0})
for w in words.values():
    for b in w['tags']:
        if b in ("高考","四级","六级","考研"):
            s0 = bs[b]; s0["w"] += 1
            y1 = [s for s in w['senses'] if s['idx']==1]
            if y1 and y1[0]['real']: s0["yi1_real"] += 1
            if any(s['en']==0 for s in w['senses']): s0["any_missing"] += 1
            if y1 and y1[0]['zh']==0: s0["yi1_missing_zh"] += 1
for b,s0 in bs.items():
    print("  %s: 词%d | 义1有真实%d(%.0f%%) | 有任意义缺例句%d | 义1缺中文%d" %
          (b,s0["w"],s0["yi1_real"],100*s0["yi1_real"]/s0["w"],s0["any_missing"],s0["yi1_missing_zh"]))

print("\n=== 重要义(义1或high)缺真实例句 ===")
missing = []
for w in words.values():
    for s in w['senses']:
        if (s['idx']==1 or s['level']=='high') and not s['real']:
            missing.append((w['word'],s['idx'],s['level'],s['en'],w['tags']))
print("重要义缺真实:", len(missing),
      "| 义1缺真实:", sum(1 for m in missing if m[1]==1),
      "| high非义1缺真实:", sum(1 for m in missing if m[1]!=1 and m[2]=='high'))
print("样例(前15):")
for m in missing[:15]:
    print("   %s 义%d[%s] EN=%d %s" % (m[0],m[1],m[2],m[3],m[4]))
