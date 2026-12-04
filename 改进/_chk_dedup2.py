# -*- coding: utf-8 -*-
"""对齐模拟去重与真实编译：找出差 1 的那个组"""
import io, re, glob, os, json

CF_H = re.compile(r'^## \u7ec4 (\S+)\u3000(.+?)\u3000\u3014(.+?)\u3015$', re.M)
raw = []
for f in sorted(glob.glob(r'D:\软件实现\单词记忆软件\拓展\04_易混词\*.md')):
    for m in CF_H.finditer(io.open(f, encoding='utf-8').read()):
        gid = m.group(1)
        words = frozenset(w.strip() for w in m.group(2).split('/'))
        raw.append((len(words), os.path.splitext(os.path.basename(f))[0], gid, words))
raw.sort(key=lambda x: -x[0])
seen, kept = [], []
for n, pref, gid, ws in raw:
    if any(ws <= s for s in seen):
        continue
    seen.append(ws)
    kept.append((pref, gid, sorted(ws)))

txt = io.open(r'D:\软件实现\单词记忆软件\下方中文释义版\源码\wordnote_cf.js', encoding='utf-8').read()
m = re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S)
CF = json.loads(m.group(1))
comp_keys = set(CF.keys())
sim_keys = {f'{p}#{g}' for p, g, _ in kept}
print('sim kept:', len(sim_keys), 'compiled:', len(comp_keys))
only_sim = sim_keys - comp_keys
only_comp = comp_keys - sim_keys
print('只在模拟:', only_sim)
print('只在编译:', only_comp)
for k in only_sim:
    for p, g, ws in kept:
        if f'{p}#{g}' == k:
            print('  内容:', ws)
for k in only_comp:
    print('  编译内容:', CF[k][0], CF[k][2][:2])
