# -*- coding: utf-8 -*-
import re, glob, json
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
            if cur: words[cur['word']] = cur
            tags=[]
            for br in re.findall(r'\[([^\]]+)\]', l):
                for t in re.split(r'[·/]', br):
                    t=t.strip()
                    if t: tags.append(t)
            cur={"word":mh.group(1),"tags":tags,"senses":[]}
            continue
        ms=re.match(r'^\*\*义\s*(\d+)\*\*', l)
        if ms and cur is not None:
            lv=""
            mlev=re.search(r'〔([^〕]+)〕', l)
            if mlev: lv=mlev.group(1).strip()
            defi=re.sub(r'^\*\*义\s*\d+\*\*','',l[:mlev.start()] if mlev else l).strip()
            cur["senses"].append({"idx":int(ms.group(1)),"level":lv,"en":0,"real":False,"def":defi,"file":f})
            continue
        st=l.strip()
        if st.startswith("- EN") or st.startswith("-EN"):
            if cur and cur["senses"]: cur["senses"][-1]["en"]+=1
            continue
        if st.startswith("- 源") or st.startswith("-源"):
            msrc=re.search(r'[:：]\s*(.+)$', st)
            s=msrc.group(1).strip() if msrc else st[3:].strip()
            if cur and cur["senses"] and any(s.startswith(p) for p in REAL):
                cur["senses"][-1]["real"]=True
            continue
if cur: words[cur['word']]=cur

# 候选
cand={}
for x in json.load(open(r'D:/软件实现/单词记忆软件/改进/_supp_candidates.json',encoding='utf-8')):
    w=(x.get('word') or '').lower()
    if w: cand[w]=x

# 2495: 重要义(义1或high) 且无真实
imp=[]
for w in words.values():
    for s in w['senses']:
        if (s['idx']==1 or s['level']=='high') and not s['real']:
            imp.append((w['word'],s['idx'],s['level'],s['def'],' '.join(w['tags']),s['file']))

y1=[r for r in imp if r[1]==1]
high=[r for r in imp if r[1]!=1 and r[2]=='high']
print("重要义无真实 总计:",len(imp))
print("  └ 义1无真实:",len(y1))
print("  └ high非义1无真实:",len(high))

# 义1无真实 中, 有多少已有候选
y1_has_ok=0; y1_has_rev=0; y1_none=0
for r in y1:
    c=cand.get(r[0].lower())
    if not c or not c.get('en') or c.get('skip'):
        y1_none+=1
    elif c.get('need_review'):
        y1_has_rev+=1
    else:
        y1_has_ok+=1
print("\n义1无真实 候选匹配:")
print("  已有OK候选(可直接加):",y1_has_ok)
print("  已有review候选(需判断):",y1_has_rev)
print("  无任何候选(需重抓/放弃):",y1_none)

# 输出义1有OK候选的清单(待插)
ok_list=[]
for r in y1:
    c=cand.get(r[0].lower())
    if c and c.get('en') and not c.get('skip') and not c.get('need_review'):
        ok_list.append((r[0],r[4],c.get('en'),c.get('src'),r[5]))
L=["# 义1可直接插入真实例句清单（OK候选，additive 不删AI）",""]
L.append("> 共 %d 条。每条：词 / 考试书 / 真实英文例句 / 来源。中文(ZH)由我逐条翻译后插入。"%len(ok_list))
L.append("")
L.append("| 词 | 考试书 | 真实例句(英文) | 源 |")
L.append("|----|--------|----------------|----|")
for r in sorted(ok_list,key=lambda x:(x[1],x[0])):
    L.append("| %s | %s | %s | %s |"%(r[0],r[1],(r[2] or '').replace('|','/'),r[3]))
open(r'D:/软件实现/单词记忆软件/改进/_ins_ok_780.md','w',encoding='utf-8').write("\n".join(L))

# 输出 high非义1 无真实清单(需新抓)
hh=[(r[0],r[1],r[2],r[3],r[4]) for r in high]
H=["# high非义1 无真实例句清单（需新抓，共 %d 条）"%len(hh),""]
H.append("| 词 | 义 | 级别 | 释义 | 考试书 |")
H.append("|----|----|------|------|--------|")
for r in sorted(hh,key=lambda x:(x[4],x[0],x[1])):
    H.append("| %s | 义%d | %s | %s | %s |"%(r[0],r[1],r[2],r[3][:40],r[4]))
open(r'D:/软件实现/单词记忆软件/改进/_high_norealfetch.md','w',encoding='utf-8').write("\n".join(H))
print("\n已写出 _ins_ok_780.md 和 _high_norealfetch.md")
