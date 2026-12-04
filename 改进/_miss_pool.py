# -*- coding: utf-8 -*-
"""未覆盖词盘点：7226 内容词里还没进易混词的那些，逐个判断有没有形近邻居。

分档（按「学生真会混的概率」，与交接文档 13/14 方法论一致）：
  T1  lev==1 且非同词干（只差一个字母）   —— 必配，性价比最高
  T2  异序词（字母多重集相同）             —— 用户已认可
  T3  lev<=2 且（同首字母 或 同末两字母）—— 机筛池，噪声高须人工过
  S   只有同词干邻居（派生/屈折，铁律枪毙，不该配形近）
  N   完全无邻居
邻居可以是全库任意词（不局限于四书），但统计/展示优先给出四书内的邻居。
输出：改进/_miss_tiers.tsv（全量）+ 控制台统计。
"""
import io, json, re
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
LIB = ROOT + r'/下方中文释义版/源码/词库数据.js'
AL = 'abcdefghijklmnopqrstuvwxyz'

from _func_words import FUNC  # 功能词黑名单统一口径，勿各自复制

SUFFIXES = ['s', 'es', 'ed', 'ing', 'ly', 'er', 'est', 'al', 'ic', 'ity', 'ness', 'tion',
            'sion', 'ation', 'ment', 'able', 'ible', 'ous', 'ive', 'y', 'en', 'ful', 'less', 'ish']


def lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 3
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def same_stem(a, b):
    """同词干（派生/屈折）判定：后缀剥离 + 公共前缀占比。"""
    if a == b:
        return True
    lo, hi = (a, b) if len(a) < len(b) else (b, a)
    if hi.startswith(lo):
        return True
    for suf in SUFFIXES:
        if hi.endswith(suf) and hi[:-len(suf)] == lo:
            return True
    # accommodation/accommodating、administration/administrative 这类
    if lcp(a, b) >= max(5, 0.6 * min(len(a), len(b))):
        return True
    return False


def lev1_variants(w):
    L = len(w)
    out = set()
    for i in range(L):
        out.add(w[:i] + w[i + 1:])
        for c in AL:
            if c != w[i]:
                out.add(w[:i] + c + w[i + 1:])
    for i in range(L + 1):
        for c in AL:
            out.add(w[:i] + c + w[i:])
    return out


def main():
    raw = io.open(LIB, encoding='utf-8').read().strip()
    data = json.loads(raw[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
    core, cn_of, allw = set(), {}, set()
    for tag, entries in data.items():
        for e in entries:
            w = e['word'].strip().lower()
            if not w.isalpha():
                continue
            allw.add(w)
            if tag in ('gk', 'cet4', 'cet6', 'ky'):
                core.add(w)
                ms = [m.get('text', '') for m in e.get('meanings', [])]
                c = re.split(r'[,;；]', ms[0])[0].strip() if ms and ms[0] else ''
                if w not in cn_of or not cn_of[w]:
                    cn_of[w] = c
    content = {w for w in core if w not in FUNC}

    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))
    covered = {w for w in content if w in IX}
    miss = sorted(content - covered)
    print('内容词 %d / 已覆盖 %d / 未覆盖 %d' % (len(content), len(covered), len(miss)))

    # 异序索引
    ana = defaultdict(list)
    for w in allw:
        if len(w) >= 3:
            ana[''.join(sorted(w))].append(w)
    # 长度+首字母索引
    bylen = defaultdict(list)
    for w in allw:
        if len(w) >= 3:
            bylen[len(w)].append(w)
    byfirst = defaultdict(list)
    for w in allw:
        if len(w) >= 3:
            byfirst[w[0]].append(w)
    bytail = defaultdict(list)
    for w in allw:
        if len(w) >= 3:
            bytail[w[-2:]].append(w)

    rows = []
    stat = defaultdict(int)
    for w in miss:
        # T1
        t1 = [v for v in lev1_variants(w) if v in allw and v != w and len(v) >= 3 and not same_stem(w, v)]
        # T2 异序
        t2 = [v for v in ana.get(''.join(sorted(w)), []) if v != w and not same_stem(w, v)]
        tier = None
        neigh = []
        if t1:
            tier = 'T1'
            neigh = sorted(t1, key=lambda v: (v not in covered, v))
        elif t2:
            tier = 'T2'
            neigh = sorted(t2, key=lambda v: (v not in covered, len(v)))
        else:
            cand = set()
            for v in byfirst.get(w[0], ()):
                if v != w and abs(len(v) - len(w)) <= 2:
                    cand.add(v)
            for v in bytail.get(w[-2:], ()):
                if v != w and abs(len(v) - len(w)) <= 2:
                    cand.add(v)
            stem_only = [v for v in cand if same_stem(w, v)]
            t3 = []
            for v in cand:
                if same_stem(w, v):
                    continue
                if lev(w, v) <= 2:
                    t3.append(v)
                if len(t3) > 6:
                    break
            if t3:
                tier = 'T3'
                neigh = sorted(t3, key=lambda v: (v not in covered, lev(w, v)))
            elif stem_only:
                tier = 'S'
                neigh = sorted(stem_only, key=lambda v: (v not in covered, len(v)))[:3]
            else:
                tier = 'N'
        stat[tier] += 1
        rows.append((w, tier, cn_of.get(w, ''), neigh[:3]))

    print('\n=== 未覆盖词分档 ===')
    order = ['T1', 'T2', 'T3', 'S', 'N']
    names = {'T1': 'lev==1 非同词干（必配）', 'T2': '异序词', 'T3': 'lev<=2 同首/同尾（机筛，噪声高）',
             'S': '只有同词干邻居（铁律枪毙）', 'N': '完全无邻居'}
    for t in order:
        print('%-3s %-28s %5d  (%.1f%%)' % (t, names[t], stat[t], 100.0 * stat[t] / len(miss)))

    with io.open(ROOT + r'/改进/_miss_tiers.tsv', 'w', encoding='utf-8') as f:
        f.write('词\t档\t中文\t邻居样例\n')
        for w, t, cn, neigh in rows:
            f.write('%s\t%s\t%s\t%s\n' % (w, t, cn, ' / '.join(neigh)))
    print('\n已写 改进/_miss_tiers.tsv')

    # 各档样例
    for t in order:
        ex = [(w, n) for w, tt, c, n in rows if tt == t][:12]
        print('\n--- %s 样例 ---' % t)
        for w, n in ex:
            print('  %-16s %s' % (w, ' / '.join(n)))

    # T1 档里邻居已覆盖的比例（能直接配组的）
    for t in ('T1', 'T2', 'T3'):
        tot = sum(1 for w, tt, c, n in rows if tt == t)
        withcov = sum(1 for w, tt, c, n in rows if tt == t and any(v in covered for v in n))
        print('%s: %d 组，其中 %d 个词的邻居里有已覆盖词（可直接凑组）' % (t, tot, withcov))

    # 首字母分布，便于分片分批
    print('\n=== T1 档首字母分布 ===')
    d = defaultdict(int)
    for w, tt, c, n in rows:
        if tt == 'T1':
            d[w[0]] += 1
    print(' '.join('%s:%d' % (k, d[k]) for k in sorted(d)))


if __name__ == '__main__':
    main()
