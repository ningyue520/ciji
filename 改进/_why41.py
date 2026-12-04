# -*- coding: utf-8 -*-
"""分析：为什么只覆盖 41%？未覆盖内容词的形近潜力有多大。v2 倒排索引版。"""
import io, json, re, collections

SRC = r'D:\软件实现\单词记忆软件\下方中文释义版\源码'

def lev(a, b):
    if a == b: return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > 3: return 9
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[lb]

def norm_ph(s):
    if not s: return ''
    s = re.sub(r'[ˈˌ]', '', s)
    s = re.sub(r'[ɑɔəɜː]', 'a', s); s = re.sub(r'[æɛeɪi]', 'e', s)
    s = re.sub(r'[ʊu]', 'u', s); s = re.sub(r'[ɒʌ]', 'o', s)
    s = re.sub(r'[θð]', 't', s); s = re.sub(r'[ʃʒ]', 's', s)
    s = re.sub(r'[ŋ]', 'n', s); s = re.sub(r'[tʃ]', 'c', s)
    return re.sub(r'[^a-z]', '', s.lower())

t = io.open(SRC + r'\词库数据.js', encoding='utf-8').read().strip()
data = json.loads(t[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
info = {}
for b, es in data.items():
    for e in es:
        w = e['word'].strip().lower()
        if w in info: continue
        ph = ''
        for m in e.get('meanings', []):
            ph = ph or (m.get('phonetic') or '')
        if not ph: ph = e.get('phonetic') or ''
        info[w] = {'ph': norm_ph(ph), 'raw': ph}

txt = io.open(SRC + r'\wordnote_cf.js', encoding='utf-8').read()
CF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S).group(1))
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
content = [w for w in core if w in info and w not in FUNC and len(w) >= 3]
uncov = [w for w in content if w not in covered]
print('内容词 %d / 已覆盖 %d (%.1f%%) / 未覆盖 %d' % (
    len(content), len(content) - len(uncov),
    100.0 * (len(content) - len(uncov)) / len(content), len(uncov)))

pool = [w for w in info if len(w) >= 3]
# 倒排索引
by_head = collections.defaultdict(list)
by_tail = collections.defaultdict(list)
by_ph = collections.defaultdict(list)
by_anagram = collections.defaultdict(list)
by_del1 = collections.defaultdict(list)   # 删一个字符 -> 词（用于 lev<=1）
for w in pool:
    by_head[w[0]].append(w)
    by_tail[w[-2:]].append(w)
    if info[w]['ph']:
        by_ph[info[w]['ph']].append(w)
    by_anagram[''.join(sorted(w))].append(w)
    for i in range(len(w)):
        by_del1[w[:i] + w[i + 1:]].append(w)

def neighbors(w):
    out = collections.Counter()
    cand = set(by_head.get(w[0], [])) | set(by_tail.get(w[-2:], []))
    for x in cand:
        if x == w: continue
        if lev(w, x) <= 2 and (w[0] == x[0] or w[-2:] == x[-2:]):
            out[x] += 1
    # lev<=1：del1 桶（含插入/删除/替换的近似）
    cand2 = set(by_del1.get(w, []))
    for i in range(len(w) + 1):
        pass
    # 替换型：w 每个位置变一下太贵，用 del1(w) 与 del1(x) 相交 → 对每个词预计算 del1 集合
    cand2 |= set(by_del1.get(w, []))
    for x in cand2:
        if x == w or x in out: continue
        if abs(len(x) - len(w)) <= 1 and lev(w, x) == 1:
            out[x] += 1
    # 音标相同
    if info[w]['ph']:
        for x in by_ph.get(info[w]['ph'], []):
            if x != w: out[x] += 2
    # 异序词
    for x in by_anagram.get(''.join(sorted(w)), []):
        if x != w: out[x] += 2
    return out

has_nb = 0
expandable, newpairable, no_nb = [], [], []
for w in uncov:
    nb = {x: c for x, c in neighbors(w).items() if x in info}
    if not nb:
        no_nb.append(w)
        continue
    has_nb += 1
    covn = [x for x in nb if x in covered]
    uncn = [x for x in nb if x not in covered]
    if covn: expandable.append((w, covn))
    if uncn: newpairable.append((w, uncn))

print()
print('未覆盖 %d 词中：' % len(uncov))
print('  词库内能找到形近邻居：%d (%.1f%%)' % (has_nb, 100.0 * has_nb / len(uncov)))
print('    邻居已被 CF 覆盖（可扩展现有组）：%d' % len(expandable))
print('    邻居也未被覆盖（可组全新组）：%d' % len(newpairable))
print('  词库内完全找不到形近邻居：%d (%.1f%%)' % (len(no_nb), 100.0 * len(no_nb) / len(uncov)))
print()
print('完全找不到邻居的样例（前 50）：')
print(' '.join(sorted(no_nb)[:50]))
print()
print('可组新组样例（前 25）：')
for w, xs in sorted(newpairable)[:25]:
    print('  %-14s -> %s' % (w, ', '.join(sorted(xs)[:6])))

json.dump({'no_nb': sorted(no_nb), 'expandable': expandable,
           'newpairable': newpairable},
          io.open('_why41_out.json', 'w', encoding='utf-8'), ensure_ascii=False)
print()
print('saved _why41_out.json')
