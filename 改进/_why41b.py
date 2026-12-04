# -*- coding: utf-8 -*-
"""统计高质量形近对存量：lev==1（拼写极近）且不同词干（排除派生对）。"""
import io, json, re, collections

SRC = r'D:\软件实现\单词记忆软件\下方中文释义版\源码'

def lev(a, b):
    if a == b: return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > 2: return 9
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[lb]

t = io.open(SRC + r'\词库数据.js', encoding='utf-8').read().strip()
data = json.loads(t[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
info = {}
for b, es in data.items():
    for e in es:
        w = e['word'].strip().lower()
        if w not in info:
            info[w] = e

txt = io.open(SRC + r'\wordnote_cf.js', encoding='utf-8').read()
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S).group(1))
covered = set(w.lower() for w in IX)

core = set()
for bk in ('gk', 'cet4', 'cet6', 'ky'):
    for e in data.get(bk, []):
        core.add(e['word'].strip().lower())

FUNC = set('''the a an and or but if then than that this these those there here
to of in on at by for with from into onto over under about above below
is am are was were be been being do does did done have has had having
will would shall should can could may might must not no nor so as
it its he she they them their his her our your my me us we you i
what which who whom whose when where why how all any both each few
more most other some such only own same too very just also
one two three four five ten first second third next last another
yes no ok oh ah well now soon again still yet ever never always
often sometimes usually rarely'''.split())

SUFFIX = ['ically', 'ability', 'ibility', 'ational', 'ization', 'isation', 'ation',
          'ness', 'ment', 'tion', 'sion', 'able', 'ible', 'ally', 'edly', 'ing',
          'ers', 'est', 'ies', 'ied', 'ive', 'ous', 'ful', 'less', 'ize', 'ise',
          'ly', 'er', 'or', 'ed', 'es', 's', 'y', 'al', 'ic', 'ity']

def stem(w):
    for s in sorted(SUFFIX, key=len, reverse=True):
        if w.endswith(s) and len(w) - len(s) >= 3:
            return w[:-len(s)]
    return w

# 词库内全部词
pool = sorted(w for w in info if len(w) >= 4)
# del1 桶找 lev<=1
by_del1 = collections.defaultdict(list)
for w in pool:
    for i in range(len(w)):
        by_del1[w[:i] + w[i + 1:]].append(w)

def lev1_pairs(words):
    """在 words 集合内找 lev==1 对"""
    ws = set(words)
    pairs = set()
    for w in words:
        cand = set(by_del1.get(w, []))
        for x in cand:
            if x == w or x not in ws or x < w: continue
            if lev(w, x) == 1:
                pairs.add((w, x))
    return pairs

content = [w for w in core if w in info and w not in FUNC and len(w) >= 3]
content_set = set(content)

# 全部词库内 lev1 对（不限核心，邻居可以是词库任意词）
all_pairs = []
for w in pool:
    for x in by_del1.get(w, []):
        if x != w and x > w and lev(w, x) == 1:
            all_pairs.append((w, x))
print('词库全量 lev==1 对：', len(all_pairs))

# 分类：同词干（派生，跳过）vs 不同词干（真形近）
same_stem = [(a, b) for a, b in all_pairs if stem(a) == stem(b)]
diff_stem = [(a, b) for a, b in all_pairs if stem(a) != stem(b)]
print('  同词干（派生对，低价值）：%d' % len(same_stem))
print('  不同词干（真形近）：%d' % len(diff_stem))

# 不同词干对中，有多少涉及未覆盖内容词
involve_uncov = [(a, b) for a, b in diff_stem if (a in content_set and a not in covered) or (b in content_set and b not in covered)]
print('  涉及未覆盖内容词：%d' % len(involve_uncov))

# 未覆盖内容词之间的 lev1 对不同词干对（全新组素材）
fresh = [(a, b) for a, b in diff_stem if a in content_set and b in content_set and a not in covered and b not in covered]
print('  双方都未覆盖且都是核心内容词（全新组素材）：%d' % len(fresh))

# 一方已覆盖一方未覆盖（扩展现有组素材）
ext = [(a, b) for a, b in diff_stem
       if (a in content_set and b in content_set) and ((a in covered) != (b in covered))]
print('  一方已覆盖一方未覆盖（可扩展/新组都行）：%d' % len(ext))

# 全新组素材聚类：两两相近则同组
adj = collections.defaultdict(set)
for a, b in fresh:
    adj[a].add(b); adj[b].add(a)
seen = set()
groups = []
for w in sorted(adj, key=lambda x: -len(adj[x])):
    if w in seen: continue
    grp = {w} | {x for x in adj[w] if x not in seen}
    # 聚类内要求两两相近
    ok = list(grp)
    i = 0
    while i < len(ok):
        j = i + 1
        while j < len(ok):
            if ok[j] not in adj[ok[i]]:
                ok.pop(j)
            else:
                j += 1
        i += 1
    for x in ok: seen.add(x)
    if len(ok) >= 2:
        groups.append(sorted(ok))
print()
print('全新组素材聚类成组：%d 组（覆盖 %d 词）' % (len(groups), sum(len(g) for g in groups)))
print('样例（前 30 组）：')
for g in groups[:30]:
    print('  ', ' / '.join(g))

json.dump({'fresh_groups': groups, 'ext_pairs': ext},
          io.open('_why41_pairs.json', 'w', encoding='utf-8'), ensure_ascii=False)
print()
print('saved _why41_pairs.json')
