# -*- coding: utf-8 -*-
"""审计 04_易混词 全部组的类型构成，并定位本会话新增的 42 组"""
import re, json, glob, os
from collections import Counter

ROOT = r'D:/软件实现/单词记忆软件'
BASE = ROOT + r'/拓展/04_易混词'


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


def ph_norm(p):
    return re.sub(r'[ˈˌ/:()]', '', p or '')


def parse_groups():
    out = []
    for f in sorted(glob.glob(BASE + '/*.md')):
        b = os.path.basename(f)
        if b in ('说明.md', 'README.md') or b.startswith('_'):
            continue
        cur = None
        for l in open(f, encoding='utf-8'):
            l = l.rstrip()
            m = re.match(r'^## 组 (\S+)\u3000(.*)$', l)
            if m:
                if cur:
                    out.append(cur)
                head = m.group(2)
                typ = ''
                mt = re.search(r'〔(.+?)〕', head)
                if mt:
                    typ = mt.group(1)
                words = [w.strip().lower() for w in head.split('〔')[0].split('/') if w.strip()]
                cur = {'file': b, 'gid': m.group(1), 'words': words, 'type': typ}
        if cur:
            out.append(cur)
    return out


groups = parse_groups()
print('md 总组数:', len(groups))

# 本会话新增的 42 组（词集签名）
mine = [
    ['then', 'than'], ['their', 'there'], ['assume', 'presume'], ['way', 'weigh'],
    ['persecute', 'prosecute'], ['cue', 'queue'], ['perspective', 'prospective'],
    ['rain', 'reign', 'rein'], ['root', 'route'], ['son', 'sun'], ['straight', 'strait'],
    ['to', 'too', 'two'], ['troop', 'troupe'], ['vary', 'very'], ['ware', 'wear'],
    ['which', 'witch'], ['wood', 'would'],
    ['accomplish', 'achieve'], ['among', 'between'], ['adapt', 'adjust'], ['ban', 'forbid'],
    ['bring', 'take', 'fetch'], ['cure', 'heal'], ['apparent', 'evident', 'obvious'],
    ['amount', 'number'], ['decrease', 'reduce'], ['delay', 'postpone'],
    ['aid', 'help', 'assist'], ['aim', 'goal', 'target'], ['almost', 'nearly'],
    ['aloud', 'loud'], ['amaze', 'astonish', 'surprise'], ['annoy', 'irritate'],
    ['answer', 'reply'], ['anticipate', 'expect'], ['appropriate', 'suitable', 'fit'],
    ['arrange', 'organize'], ['artificial', 'synthetic'], ['awkward', 'clumsy'],
    ['abrupt', 'sudden'], ['adequate', 'sufficient'], ['admire', 'respect'],
]
mine_sigs = {frozenset(g): g for g in mine}
mine_groups = [g for g in groups if frozenset(g['words']) in mine_sigs]
print('匹配到本会话新增组:', len(mine_groups), '/ 42')

print('\n=== 本会话新增组的类型标签 ===')
for g in sorted(mine_groups, key=lambda x: x['gid']):
    print('  %-10s %-40s [%s]' % (g['gid'], '/'.join(g['words']), g['type']))

tc = Counter(g['type'] for g in mine_groups)
print('类型计数:', dict(tc))
yi = [g for g in mine_groups if '义' in g['type'] and '形' not in g['type'] and '音' not in g['type']]
print('纯义近(属近义词模块范畴)的组: %d 个 -> %s' % (len(yi), [g['gid'] for g in yi]))

print('\n=== 全部 %d 组的类型标签分布 ===' % len(groups))
allt = Counter(g['type'] for g in groups)
for k, v in allt.most_common():
    print('  [%s] %d 组' % (k or '(无标签)', v))

# 无标签的按形/音自动判定
raw = open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read()
books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
ph = {}
for tag in ('gk', 'cet4', 'cet6', 'ky'):
    for e in books[tag]:
        ph[e['word'].lower()] = e.get('phonetic', '')


def classify(words):
    """返回形/音命中情况"""
    form_hit = False
    sound_hit = False
    for i in range(len(words)):
        for j in range(i + 1, len(words)):
            a, b = words[i], words[j]
            d = lev(a, b)
            mx = max(len(a), len(b))
            if mx >= 4 and d <= 2:
                form_hit = True
            if mx >= 5 and d <= 1:
                form_hit = True
            pa, pb = ph_norm(ph.get(a, '')), ph_norm(ph.get(b, ''))
            if pa and pb and (pa == pb or lev(pa, pb) <= 1):
                sound_hit = True
    return form_hit, sound_hit


notag = [g for g in groups if not g['type']]
if notag:
    print('\n=== 无标签组按形/音自动判定（前 30）===')
    fc = Counter()
    for g in notag:
        f, s = classify(g['words'])
        tag = ('形+音' if f and s else '形' if f else '音' if s else '义')
        fc[tag] += 1
    print('  自动判定分布:', dict(fc))
    print('  样例(判为义的):')
    n = 0
    for g in notag:
        f, s = classify(g['words'])
        if not f and not s and n < 15:
            print('    ', g['gid'], '/'.join(g['words']))
            n += 1
