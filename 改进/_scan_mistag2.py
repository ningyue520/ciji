# -*- coding: utf-8 -*-
"""v2：抓「最像的一对都不像」的组 —— 组内 MAX 两两相似度都很低 → 纯义近，没有形近关系。
在 _scan_mistag.py 基础上把指标从 worst 改成 best（组内最大相似度）。"""
import os, re, io, glob, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF_H = re.compile(r'^## 组 (\S+)\u3000(.+?)\u3000〔(.+?)〕$')
ROW = re.compile(r'^\| (.*) \|$')


def lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def sim(a, b):
    m = max(len(a), len(b))
    return 1.0 - lev(a, b) / m if m else 1.0


def load_groups():
    groups = []
    for f in sorted(glob.glob(os.path.join(ROOT, '拓展', '04_易混词', '*.md'))):
        base = os.path.basename(f)
        if base in ('说明.md', 'README.md') or base.startswith('_'):
            continue
        prefix = os.path.splitext(base)[0]
        gid = cur = None
        rows = []

        def flush():
            if gid and cur:
                groups.append({'file': base, 'gid': prefix + '#' + gid,
                               'title': cur[0], 'kind': cur[1],
                               'words': [r[0] for r in rows]})
        for l in io.open(f, encoding='utf-8').read().splitlines():
            l = l.rstrip()
            m = CF_H.match(l)
            if m:
                flush()
                gid, cur, rows = m.group(1), [m.group(2).strip(), m.group(3).strip()], []
                continue
            if not gid:
                continue
            m = ROW.match(l)
            if m:
                cells = [c.strip() for c in m.group(1).split('|')]
                if len(cells) >= 3 and cells[0] != '词' and not set(cells[0]) <= set('-: '):
                    w = cells[0].replace('**', '').strip()
                    if w:
                        rows.append([w, cells[1], cells[2]])
        flush()
    return groups


def main():
    groups = load_groups()
    for g in groups:
        ws = [w.lower() for w in g['words']]
        best, pair = 0.0, None
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                s = sim(ws[i], ws[j])
                if s > best:
                    best, pair = s, (ws[i], ws[j])
        g['best_sim'] = round(best, 3)
        g['best_pair'] = pair
    # 只保留「最像的一对也不像」的：best < 0.5
    flagged = [g for g in groups if len(g['words']) >= 2 and g['best_sim'] < 0.5]
    print('=== 最像的一对都不像（best_sim<0.5）：%d 组 ===' % len(flagged))
    for g in sorted(flagged, key=lambda x: x['best_sim']):
        print('%s\t%s\t%s\t最像 %.2f %s' % (g['gid'], g['kind'], ' / '.join(g['words']),
                                         g['best_sim'], g['best_pair']))
    # 分布：这些组都分布在哪些标签下
    from collections import Counter
    print('\n标签分布：', dict(Counter(g['kind'] for g in flagged)))
    print('其中标签含形的：%d 组' % sum(1 for g in flagged if '形' in g['kind']))
    io.open(os.path.join(ROOT, '改进', '_cf_mistag2.json'), 'w', encoding='utf-8').write(
        json.dumps(flagged, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
