# -*- coding: utf-8 -*-
"""从 _cf_form_cands.json 里挑还没用过的候选（至少 1 个词未被 WN_CF_IX 覆盖），
按 freq 排序输出前 N 组供人工筛选"""
import io, json, re

txt = io.open(r'D:\软件实现\单词记忆软件\下方中文释义版\源码\wordnote_cf.js', encoding='utf-8').read()
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S).group(1))
cands = json.load(io.open(r'D:\软件实现\单词记忆软件\改进\_cf_form_cands.json', encoding='utf-8'))

# 已插入批次的词（b4-b12）从 builder 收集
import sys, glob
used = set()
for f in glob.glob(r'D:\软件实现\单词记忆软件\改进\_mk_cf_b*.py'):
    src = io.open(f, encoding='utf-8').read()
    for m in re.finditer(r"\('([a-z][a-z\- ]+)','([^']*)'", src):
        used.add(m.group(1).lower())

avail = []
for c in cands:
    ws = [w.lower() for w in c['words']]
    if any(w in used for w in ws):
        continue
    if not any(w not in IX for w in ws):
        continue
    avail.append(c)
avail.sort(key=lambda c: -c['freq'])
print('可用候选:', len(avail), '/', len(cands))
for c in avail:
    print('%-28s %-6s %s' % (' / '.join(c['words']), c['type'],
          ' | '.join('%s=%s' % (w, c['cn'].get(w, '')) for w in c['words'])))
