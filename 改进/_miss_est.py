# -*- coding: utf-8 -*-
"""在 _miss_pool.py 分档基础上，估算未覆盖词还能凑出多少候选易混词组（只算不写）。

聚类规则沿用交接文档 13 的方法：组内两两相近（防链式拉郎配）、每组 <=5 词、
同词干剔除；要求组内至少 1 个未覆盖词（process() 的「无增量」闸门）。
"""
import io, json, re
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
AL = 'abcdefghijklmnopqrstuvwxyz'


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
    if a == b:
        return True
    lo, hi = (a, b) if len(a) < len(b) else (b, a)
    if hi.startswith(lo):
        return True
    if lcp(a, b) >= max(5, 0.6 * min(len(a), len(b))):
        return True
    return False


def sig(w):
    return ''.join(sorted(w))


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


# --- 载入 ---
raw = io.open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read().strip()
data = json.loads(raw[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
core, allw = set(), set()
for tag, entries in data.items():
    for e in entries:
        w = e['word'].strip().lower()
        if w.isalpha():
            allw.add(w)
            if tag in ('gk', 'cet4', 'cet6', 'ky'):
                core.add(w)
from _func_words import FUNC
content = {w for w in core if w not in FUNC and w.isalpha()}
cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))
covered = {w for w in content if w in IX}
miss = sorted(content - covered)

ana = defaultdict(list)
for w in allw:
    if len(w) >= 3:
        ana[sig(w)].append(w)

# --- 每个未覆盖词的候选邻居（T1 优先，其次异序）---
neigh_of = {}
for w in miss:
    n1 = [v for v in lev1_variants(w) if v in allw and v != w and len(v) >= 3
          and v not in FUNC and not same_stem(w, v)]
    n2 = [v for v in ana.get(sig(w), []) if v != w and len(v) >= 3
          and v not in FUNC and not same_stem(w, v)]
    pool = n1 if n1 else n2
    # 排序优先级：已覆盖（有锚点）> 未覆盖；长度接近
    pool.sort(key=lambda v: (v not in covered, abs(len(v) - len(w)), v))
    neigh_of[w] = pool[:6]

# --- 贪心聚类 ---
used = set()
groups = []
for w in miss:
    if w in used:
        continue
    cands = [v for v in neigh_of[w] if v not in used]
    if not cands:
        continue
    g = [w, cands[0]]
    used.update(g)
    for v in cands[1:]:
        if len(g) >= 5:
            break
        if all((lev(v, x) == 1 or sig(v) == sig(x)) and not same_stem(v, x) for x in g):
            g.append(v)
            used.add(v)
    groups.append(g)

print('未覆盖词 %d，凑出候选组 %d，入组未覆盖词 %d（还剩 %d 个未覆盖词没有合适邻居）'
      % (len(miss), len(groups), sum(1 for g in groups for x in g if x in set(miss)),
         len(miss) - sum(1 for g in groups for x in g if x in set(miss))))

d = defaultdict(int)
for g in groups:
    d[g[0][0]] += 1
print('候选组首字母分布:', ' '.join('%s:%d' % (k, d[k]) for k in sorted(d)))
sizes = defaultdict(int)
for g in groups:
    sizes[len(g)] += 1
print('组大小分布:', dict(sorted(sizes.items())))

print('\n--- 前 30 个候选组 ---')
for g in groups[:30]:
    print('  ', ' / '.join(g), ['', '(含已覆盖锚点)'][any(x in covered for x in g)])

with io.open(ROOT + r'/改进/_miss_groups.tsv', 'w', encoding='utf-8') as f:
    for g in groups:
        f.write('%s\t%s\n' % (' / '.join(g), 'yes' if any(x in covered for x in g) else 'no'))
print('\n已写 改进/_miss_groups.tsv')
