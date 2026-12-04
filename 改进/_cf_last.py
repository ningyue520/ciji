# -*- coding: utf-8 -*-
"""最后一轮本地放宽：不要求同首/同尾，直接按编辑距离找形近邻居。

前几轮要求「同首两字母或同尾两字母」，把 bottom/button、amateur/animate 这类
只差一两个字母却首尾不同的经典形近对漏掉了。本轮放开这条限制：
  * 短词（<=7 字母）lev<=2；长词（>=8）lev<=3
  * 同词干不算（allow_pair）；功能词不算
  * 长词额外要求共享 >=3 字母的连续片段，避免纯巧合
输出 改进/_放宽候选.tsv + 样例，供人工把关后落盘。
"""
import io, json, re, sys
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
from _func_words import FUNC
from _cf_pair_all import allow_pair, lev

MIN_SHARED = 3


def shared_run(a, b):
    """两词最长公共连续子串长度。"""
    best = 0
    la, lb = len(a), len(b)
    prev = [0] * (lb + 1)
    for i in range(1, la + 1):
        cur = [0] * (lb + 1)
        for j in range(1, lb + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                best = max(best, cur[j])
        prev = cur
    return best


def main():
    raw = io.open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read().strip()
    data = json.loads(raw[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
    core, cn_of, bk = set(), {}, {}
    for b in ('gk', 'cet4', 'cet6', 'ky'):
        for e in data[b]:
            w = e['word'].strip().lower()
            core.add(w)
            cn_of.setdefault(w, (e.get('meaning', '') or e.get('cn', ''))[:24])
            bk.setdefault(w, b)
    content = {w for w in core if w not in FUNC and w.isalpha()}
    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))
    miss = sorted(w for w in content if w not in IX)

    bylen = defaultdict(list)
    for w in content:
        bylen[len(w)].append(w)

    rows = []
    for w in miss:
        lim = 2 if len(w) <= 7 else 3
        hit = []
        for L in range(max(3, len(w) - 2), len(w) + 3):
            for v in bylen.get(L, ()):
                if v == w or not allow_pair(w, v):
                    continue
                d = lev(w, v)
                if d > lim:
                    continue
                if len(w) >= 8 and shared_run(w, v) < MIN_SHARED:
                    continue
                hit.append((d, v))
        if hit:
            hit.sort(key=lambda x: (x[0], 0 if x[1] in IX else 1, x[1]))
            cand = [v for _, v in hit[:3]]
            rows.append((w, cn_of.get(w, ''), '0', 'last%d' % lim, ' / '.join(cand),
                         'yes' if any(z in IX for z in cand) else 'no'))
    with io.open(ROOT + r'/改进/_放宽候选.tsv', 'w', encoding='utf-8') as f:
        f.write('词\t中文\t已覆盖\t依据\t形近候选\t含已覆盖锚点\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    print('剩余 %d 词；放宽轮能给邻居 %d 词' % (len(miss), len(rows)))
    print()
    for r in rows:
        print('  %-18s %-14s [%s] -> %s' % (r[0], r[1][:12], r[3], r[4]))


if __name__ == '__main__':
    main()
