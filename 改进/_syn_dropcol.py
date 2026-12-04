# -*- coding: utf-8 -*-
"""把 8 个文件的冗余「写作替换」列删掉，统一成 5 列格式。

原本这两列：| 可替换 | 写作替换 |
  可替换 = ≈/≈?/≠（旧符号）
  写作替换 = 【同/高/基】（较早的同高基尝试）
回写成 级别 后两列值几乎完全重复（82 相同 / 5 行是「—」），
统一不留重复列，只保留 级别。
"""
import io
import os
import glob

QB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '拓展', '03_近义词')

OLD_HDR = '| 近义词 | 中文 | 级别 | 写作替换 | 辨析 | 在库 |'
NEW_HDR = '| 近义词 | 中文 | 级别 | 辨析 | 在库 |'
OLD_SEP = '|---|---|---|---|---|---|'
NEW_SEP = '|---|---|---|---|---|'

targets = sorted(glob.glob(os.path.join(QB, '*.md')))
files = 0
hdr_n = 0
row_n = 0
drop_n = 0

for f in targets:
    txt = io.open(f, encoding='utf-8').read()
    if '写作替换' not in txt:
        continue
    out = []
    changed = False
    for l in txt.split('\n'):
        if l.strip() == OLD_HDR:
            out.append(NEW_HDR)
            hdr_n += 1
            changed = True
        elif l.strip() == OLD_SEP:
            out.append(NEW_SEP)
            changed = True
        elif l.startswith('| **'):
            cells = l.split('|')
            if len(cells) == 8:
                dropped = cells[4].strip()
                if dropped and dropped != '—':
                    drop_n += 1
                del cells[4]
                out.append('|'.join(cells))
                row_n += 1
                changed = True
            else:
                out.append(l)
        else:
            out.append(l)
    if changed:
        io.open(f, 'w', encoding='utf-8').write('\n'.join(out))
        files += 1

print('处理文件 %d，改表头 %d，改数据行 %d（其中丢弃非「—」值 %d）' % (files, hdr_n, row_n, drop_n))
