# -*- coding: utf-8 -*-
"""找出 md 里「表格行解析为空」的组（会被生成器静默丢弃）"""
import io, re, glob, os

CF_H = re.compile(r'^## \u7ec4 (\S+)\u3000(.+?)\u3000\u3014(.+?)\u3015$', re.M)
ROW = re.compile(r'^\|(.+)\|\s*$')

empty = []
for f in sorted(glob.glob(r'D:\软件实现\单词记忆软件\拓展\04_易混词\*.md')):
    txt = io.open(f, encoding='utf-8').read()
    # 按组切块
    parts = re.split(r'(?m)^(## \u7ec4 .+)$', txt)
    # parts: [前言, header1, body1, header2, body2, ...]
    for i in range(1, len(parts), 2):
        head = parts[i]
        body = parts[i + 1] if i + 1 < len(parts) else ''
        gid = CF_H.match(head).group(1)
        rows = []
        for l in body.splitlines():
            m = ROW.match(l)
            if not m:
                continue
            cells = [c.strip() for c in m.group(1).split('|')]
            if len(cells) < 3 or cells[0] == '词' or set(cells[0]) <= set('-: '):
                continue
            w = cells[0].replace('**', '').strip()
            if w:
                rows.append(w)
        if not rows:
            empty.append((os.path.basename(f), gid, head[:50]))
print('空表组数:', len(empty))
for e in empty:
    print(e)
