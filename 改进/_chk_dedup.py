# -*- coding: utf-8 -*-
"""模拟生成器去重，列出被丢弃的组，确认无「我的新组被丢」或「旧组被吞」"""
import io, re, glob, os

CF_H = re.compile(r'^## \u7ec4 (\S+)\u3000(.+?)\u3000\u3014(.+?)\u3015$', re.M)
raw = []
for f in sorted(glob.glob(r'D:\软件实现\单词记忆软件\拓展\04_易混词\*.md')):
    for m in CF_H.finditer(io.open(f, encoding='utf-8').read()):
        gid = m.group(1)
        title = m.group(2)
        words = frozenset(w.strip() for w in title.split('/'))
        raw.append((len(words), gid, words, os.path.basename(f)))

raw.sort(key=lambda x: -x[0])
seen, dropped = [], []
for n, gid, ws, fn in raw:
    if any(ws <= s for s in seen):
        dropped.append((gid, fn, sorted(ws)))
    else:
        seen.append(ws)
print('总组数', len(raw), 'kept', len(seen), 'dropped', len(dropped))
mine = [d for d in dropped if re.match(r'^[A-Z]_\d+-\d+$', d[0])]
print('dropped 中本会话新组:', len(mine))
for d in mine:
    print('  NEW-DROPPED', d)
old = [d for d in dropped if d not in mine]
print('dropped 中旧组:', len(old))
for d in old[:12]:
    print('  OLD', d)
