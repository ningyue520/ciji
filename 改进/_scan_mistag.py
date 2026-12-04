# -*- coding: utf-8 -*-
"""扫出《04_易混词》里疑似「义近」但被标成含「形」的组。
判据：组内任意两词都谈不上形近（归一化编辑距离大）→ 纯义近，不该在易混词。
只出报告，不改数据。
"""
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
    """1 - 归一化编辑距离"""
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
    print('md 组头总数：%d' % len(groups))
    flagged = []
    for g in groups:
        ws = [w.lower() for w in g['words']]
        if len(ws) < 2:
            continue
        worst = 1.0
        pair = None
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                s = sim(ws[i], ws[j])
                if s < worst:
                    worst, pair = s, (ws[i], ws[j])
        g['worst_sim'] = round(worst, 3)
        g['worst_pair'] = pair
        # 标了「形」但两两都八竿子打不着 → 疑似义近误标
        if '形' in g['kind'] and worst < 0.34:
            flagged.append(g)
    print('\n=== 疑似义近误标（标签含形，但组内最像的一对词相似度<0.34）：%d 组 ===' % len(flagged))
    for g in sorted(flagged, key=lambda x: x['worst_sim']):
        print('%s\t%s\t%s\t最像一对 %.2f %s' % (g['gid'], g['kind'], ' / '.join(g['words']),
                                              g['worst_sim'], g['worst_pair']))
    io.open(os.path.join(ROOT, '改进', '_cf_mistag.json'), 'w', encoding='utf-8').write(
        json.dumps(flagged, ensure_ascii=False, indent=1))
    print('\n已写 改进/_cf_mistag.json')


if __name__ == '__main__':
    main()
