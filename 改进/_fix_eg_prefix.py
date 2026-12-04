# -*- coding: utf-8 -*-
"""修复 18 个旧组「最小辨析例句」行前缀：| → - （生成器只解析 '- ' 开头的例句行）"""
import io, re, glob, os

# 先找出所有例句行以 | 开头的组
pat_gid = re.compile(r'^## \u7ec4 (\S+)\u3000(.+?)\u3000\u3014(.+?)\u3015$', re.M)
bad = {}
for f in sorted(glob.glob(r'D:\软件实现\单词记忆软件\拓展\04_易混词\*.md')):
    txt = io.open(f, encoding='utf-8').read()
    parts = re.split(r'(?m)^(## \u7ec4 .+)$', txt)
    for i in range(1, len(parts), 2):
        head, body = parts[i], parts[i + 1] if i + 1 < len(parts) else ''
        gid = pat_gid.match(head).group(1)
        lines = body.split('\n')
        in_eg = False
        n_bad = 0
        for j, l in enumerate(lines):
            if l.startswith('**最小辨析例句**'):
                in_eg = True
                continue
            if in_eg and (l.startswith('**') or l.strip() == ''):
                if l.startswith('**'):
                    in_eg = False
                continue
            if in_eg and l.startswith('|'):
                n_bad += 1
        if n_bad:
            bad.setdefault(f, {})[gid] = n_bad

print('待修组数:', sum(len(v) for v in bad.values()))
for f, d in bad.items():
    for gid, n in d.items():
        print(' ', os.path.basename(f), gid, n, '行')

# 执行修复
total = 0
for f, d in bad.items():
    txt = io.open(f, encoding='utf-8').read()
    out = []
    in_eg = False
    for l in txt.split('\n'):
        if l.startswith('**最小辨析例句**'):
            in_eg = True
            out.append(l)
            continue
        if in_eg and l.startswith('**'):
            in_eg = False
        if in_eg and l.startswith('|') and not l.rstrip().endswith('|'):
            l = '- ' + l[1:].lstrip()
            total += 1
        out.append(l)
    io.open(f, 'w', encoding='utf-8').write('\n'.join(out))
print('已修复行数:', total)
