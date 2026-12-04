# -*- coding: utf-8 -*-
"""外部资料配对：拿外部「常见易混词」清单给本地挖不到的词补邻居。

源（都写在 _cf_ext_src_*.txt 里，可追溯）：
  * _cf_ext_src_zizzs.txt    高中英语140组最容易拼错的形近词（江苏学生圈/自主选拔在线）
  * _cf_ext_src_grammarly.txt Grammarly Commonly Confused Words（A–L，公开清单）
用法：先跑本脚本产出 改进/_外部配对候选.tsv，再由 _mk_cf_ext.py 建组落盘。
"""
import io, json, re, sys
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
from _func_words import FUNC
from _cf_pair_all import allow_pair, lev

SRC = {
    'zizzs': ROOT + r'/改进/_cf_ext_src_zizzs.txt',
    'grammarly': ROOT + r'/改进/_cf_ext_src_grammarly.txt',
}


def load_pairs():
    pairs = []   # (a, b, src)
    for tag, p in SRC.items():
        for line in io.open(p, encoding='utf-8'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if tag == 'grammarly':
                m = re.match(r'^([A-Za-z]+)\s+vs\.?\s+([A-Za-z]+)$', line)
                if m:
                    pairs.append((m.group(1).lower(), m.group(2).lower(), tag))
                continue
            # zizzs：一行一组，空格分隔的纯英文词
            ws = [w.lower() for w in line.split() if re.fullmatch(r'[a-z]{2,}', w.lower())]
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)):
                    pairs.append((ws[i], ws[j], tag))
    return pairs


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

    pairs = load_pairs()
    nb = defaultdict(set)
    src_of = defaultdict(set)
    for a, b, tag in pairs:
        if a == b:
            continue
        nb[a].add(b)
        nb[b].add(a)
        src_of[(a, b)].add(tag)
        src_of[(b, a)].add(tag)

    rows = []
    hit = 0
    for w in miss:
        cand = []
        for v in sorted(nb.get(w, ())):
            if v == w or v not in content or v in FUNC:
                continue
            if not allow_pair(w, v):
                continue
            cand.append(v)
        if cand:
            hit += 1
            cand = sorted(cand, key=lambda z: (0 if z not in IX else 1, lev(w, z)))[:3]
            tags = sorted({t for v in cand for t in src_of.get((w, v), ())})
            rows.append((w, cn_of.get(w, ''), '0', 'ext:' + '+'.join(tags), ' / '.join(cand),
                         'yes' if any(z in IX for z in cand) else 'no'))
    with io.open(ROOT + r'/改进/_外部配对候选.tsv', 'w', encoding='utf-8') as f:
        f.write('词\t中文\t已覆盖\t依据\t形近候选\t含已覆盖锚点\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')
    print('外部词对总数（去重前）: %d' % len(pairs))
    print('剩余未覆盖 %d 词中，外部资料能给邻居的: %d' % (len(miss), hit))
    print()
    for r in rows:
        print('  %-18s %-16s [%s] -> %s' % (r[0], r[1][:14], r[3], r[4]))


if __name__ == '__main__':
    main()
