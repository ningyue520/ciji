# -*- coding: utf-8 -*-
"""共享长部件档：lev 太大但明显同根/同部件的词族（circumference/circumstance、
hydrocarbon/hydrogen、bibliography/biography、-ology/-graphy 家族）。

判据：共享前缀 >=5 或共享后缀 >=5（该部件不在粘着后缀黑名单里），非同词干。
输出 改进/_词族候选.tsv。
"""
import io, json, re, sys
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
from _func_words import FUNC
from _cf_pair_all import allow_pair, lev

MINPART = 5
BAN = set("""ation tion sion ion ally ically ically ament ment ence ance ences ances ivity ities
ities ations tions ness fully lessly ously ably ibly ively ative itive ized ized izing ating ently
antly ial ically""".split())


def main():
    raw = io.open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read().strip()
    data = json.loads(raw[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
    core, cn_of = set(), {}
    for b in ('gk', 'cet4', 'cet6', 'ky'):
        for e in data[b]:
            w = e['word'].strip().lower()
            core.add(w)
            cn_of.setdefault(w, (e.get('meaning', '') or e.get('cn', ''))[:24])
    content = {w for w in core if w not in FUNC and w.isalpha()}
    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))
    miss = sorted(w for w in content if w not in IX)

    pre = defaultdict(list)
    suf = defaultdict(list)
    for w in content:
        for n in range(MINPART, len(w)):
            pre[w[:n]].append(w)
            suf[w[-n:]].append(w)

    rows = []
    for w in miss:
        cand = {}
        for n in range(MINPART, len(w)):
            for p in (w[:n],):
                if p in BAN:
                    continue
                for v in pre.get(p, ()):
                    if v != w and allow_pair(w, v):
                        cand.setdefault(v, p)
            for s in (w[-n:],):
                if s in BAN:
                    continue
                for v in suf.get(s, ()):
                    if v != w and allow_pair(w, v):
                        cand.setdefault(v, s)
        if cand:
            items = sorted(cand.items(), key=lambda x: (0 if x[0] not in IX else 1, lev(w, x[0]), x[0]))[:3]
            # 只保留部件长度最大的一批，避免 -ly 这类短部件混进来
            rows.append((w, cn_of.get(w, ''), '0', 'affix', ' / '.join(v for v, _ in items),
                         'yes' if any(v in IX for v, _ in items) else 'no',
                         '/'.join(sorted({p for _, p in items}))))
    with io.open(ROOT + r'/改进/_词族候选.tsv', 'w', encoding='utf-8') as f:
        f.write('词\t中文\t已覆盖\t依据\t形近候选\t含已覆盖锚点\t共享部件\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    print('剩余 %d 词；长部件档能给邻居 %d 词' % (len(miss), len(rows)))
    for r in rows:
        print('  %-18s %-14s [%s] -> %s' % (r[0], r[1][:12], r[6], r[4]))


if __name__ == '__main__':
    main()
