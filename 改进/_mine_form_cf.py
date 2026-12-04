# -*- coding: utf-8 -*-
"""形近/音近易混词挖掘器 v2：收紧规则，只要真易混对。

配对规则（全部要求：双方为核心词库内容词、非同词干）：
  A 形近：lev<=2 且长度>=4 且（同首字母 或 同末两字母 或 lev==1）
  B 异序：字母多重集相同（altar/alter 类）
  C 音近：音标归一后相同 或 音标 lev<=1
聚类：连通分量内贪心，入组要求与新组员**两两**都近（防链式拉郎配），每组<=4 词。
输出：按组内最高频排序，写 _cf_form_cands.json 并打印前 150。
"""
import re, json, glob, os
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
BASE = ROOT + r'/拓展/04_易混词'

FUNC = set('''the a an and or but if because although though while for to of in on at by with from into onto upon as
than that this these those it its he she they we you i me my your his her our their them whom whose which who
what when where why how be am is are was were been being do does did doing have has had having will would shall should
can could may might must ought need dare used one two three four five six seven eight nine ten all any both each either
neither every some such no nor not only own same so too very just up out down off over under again here there now then
about above below after before between among against through during without within along across yes no oh well also even
still yet already almost quite rather much more most less few little other another'''.split())

SUFFIXES = ['s', 'es', 'ed', 'ing', 'ly', 'er', 'est', 'al', 'ic', 'ity', 'ness', 'tion',
            'sion', 'ation', 'ment', 'able', 'ible', 'ous', 'ive', 'y', 'en', 'ful', 'less', 'ish']


def lev(a, b):
    if a == b:
        return 0
    if abs(len(a) - len(b)) > 3:
        return 99
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def same_stem(a, b):
    lo, hi = (a, b) if len(a) < len(b) else (b, a)
    for suf in SUFFIXES:
        if hi == lo + suf or (hi.endswith(suf) and hi[:-len(suf)] == lo):
            return True
    return False


def load():
    raw = open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read()
    books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
    info = {}
    for tag in ('gk', 'cet4', 'cet6', 'ky'):
        for e in books[tag]:
            w0 = e['word']
            w = w0.lower()
            if not w.isalpha() or w in FUNC or len(w) < 3:
                continue
            if w0 != w:  # 专有名词跳过
                continue
            ms = [m.get('text', '') for m in e.get('meanings', [])]
            cn = re.split(r'[,;；]', ms[0])[0].strip() if ms and ms[0] else ''
            f = e.get('freq', 9999)
            if w not in info or f < info[w]['freq']:
                info[w] = {'freq': f, 'cn': cn, 'ph': e.get('phonetic', '')}
    cf = open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()

    def grab(name):
        s = cf.index('const ' + name + '=') + len('const ' + name + '=')
        n = cf.find('\nconst ', s)
        return json.loads(cf[s:n if n != -1 else len(cf)].strip().rstrip(';'))
    covered = set(grab('WN_CF_IX').keys())
    exist_sigs = [frozenset(r[0].lower() for r in v[2]) for v in grab('WN_CF').values()]
    return info, covered, exist_sigs


def phnorm(p):
    return re.sub(r'[ˈˌ/]', '', p or '').replace('ː', '')


def main():
    info, covered, exist_sigs = load()
    words = sorted(info)
    print('内容词池:', len(words), '| 已覆盖:', len(covered & set(words)),
          '| 未覆盖:', len(set(words) - covered))

    # ---------- 配对 ----------
    pairs = {}  # (a,b) -> set(规则)

    def add(a, b, rule):
        k = (a, b) if a < b else (b, a)
        pairs.setdefault(k, set()).add(rule)

    # 倒排：同首字母桶（A 规则主渠道）
    byf = defaultdict(list)
    for w in words:
        byf[w[0]].append(w)
    for c, ws in byf.items():
        ws.sort(key=len)
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                if len(b) - len(a) > 2:
                    break
                if same_stem(a, b):
                    continue
                d = lev(a, b)
                if max(len(a), len(b)) >= 4 and d <= 2:
                    add(a, b, '形')

    # 同末两字母桶（affect/effect、desert/dessert 类）
    bye = defaultdict(list)
    for w in words:
        if len(w) >= 4:
            bye[w[-2:]].append(w)
    for c, ws in bye.items():
        if len(ws) > 80:
            continue
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                a, b = ws[i], ws[j]
                if same_stem(a, b):
                    continue
                d = lev(a, b)
                if d <= 2 and max(len(a), len(b)) >= 4:
                    add(a, b, '形')

    # 异序词（altar/alter）
    bysig = defaultdict(list)
    for w in words:
        if len(w) >= 4:
            bysig[''.join(sorted(w))].append(w)
    for s, ws in bysig.items():
        for i in range(len(ws)):
            for j in range(i + 1, len(ws)):
                if not same_stem(ws[i], ws[j]):
                    add(ws[i], ws[j], '序')

    # 音近
    byph = defaultdict(list)
    for w in words:
        p = phnorm(info[w]['ph'])
        if p:
            byph[p].append(w)
    for p, ws in byph.items():
        if 1 < len(ws) <= 40:
            for i in range(len(ws)):
                for j in range(i + 1, len(ws)):
                    if not same_stem(ws[i], ws[j]):
                        add(ws[i], ws[j], '音')

    print('候选对:', len(pairs))

    # ---------- 聚类（两两相近才入组） ----------
    adj = defaultdict(set)
    for (a, b) in pairs:
        adj[a].add(b)
        adj[b].add(a)
    seen = set()
    groups = []
    for w in words:
        if w in seen or w not in adj:
            continue
        comp = []
        stack = [w]
        seen.add(w)
        while stack and len(comp) < 80:
            x = stack.pop()
            comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comp.sort(key=lambda x: info[x]['freq'])
        cur = []
        for x in comp:
            if len(cur) >= 4:
                groups.append(cur)
                cur = []
            if not cur:
                cur = [x]
            elif all(((x, y) if x < y else (y, x)) in pairs for y in cur):
                cur.append(x)
            else:
                if len(cur) >= 2:
                    groups.append(cur)
                cur = [x]
        if len(cur) >= 2:
            groups.append(cur)

    # ---------- 过滤 ----------
    kept = []
    for g in groups:
        if not any(w not in covered for w in g):
            continue
        sig = frozenset(g)
        if any(sig <= s for s in exist_sigs):
            continue
        kept.append(g)
    kept.sort(key=lambda g: min(info[w]['freq'] for w in g))
    print('有增量候选组:', len(kept))

    out = []
    for g in kept:
        types = set()
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                types |= pairs.get((g[i], g[j]) if g[i] < g[j] else (g[j], g[i]), set())
        out.append({'words': g, 'type': '+'.join(sorted(types)),
                    'freq': min(info[w]['freq'] for w in g),
                    'cn': {w: info[w]['cn'] for w in g}})
    with open(ROOT + r'/改进/_cf_form_cands.json', 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print('已写入 改进/_cf_form_cands.json')
    print('\n=== 候选组前 150（按频率）===')
    for i, g in enumerate(out[:150]):
        print('%3d. [%s] %-40s %s' % (i + 1, g['type'], '/'.join(g['words']),
                                      ' | '.join(g['cn'][w][:8] for w in g['words'])))


if __name__ == '__main__':
    main()
