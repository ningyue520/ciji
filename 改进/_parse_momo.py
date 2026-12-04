# -*- coding: utf-8 -*-
"""解析 momo-markmap v2：双策略生成候选组。
策略1 顶层簇：每节顶层项（2-4 个直接成组；>4 个拆相邻对）
策略2 父子簇：每个父项+其直接子项（2-4 成组；>4 拆相邻对）
过滤：>=2 在核心词库、>=1 未覆盖、非功能词、过只增不删双闸
"""
import re, json

ROOT = r'D:/软件实现/单词记忆软件'
RAW = ROOT + r'/改进/_momo_markmap_raw.md'
OUT = ROOT + r'/改进/_cf_ext_cands.json'

raw = open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read()
books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
lib = set()
for tag in ('gk', 'cet4', 'cet6', 'ky'):
    for e in books[tag]:
        w = e['word'].lower()
        if w.isalpha():
            lib.add(w)
cf = open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
def grab(n):
    s = cf.index('const ' + n + '=') + len('const ' + n + '=')
    x = cf.find('\nconst ', s)
    return json.loads(cf[s:x if x != -1 else len(cf)].strip().rstrip(';'))
covered = set(grab('WN_CF_IX').keys())
exist_sigs = [frozenset(r[0].lower() for r in v[2]) for v in grab('WN_CF').values()]
gk_order = {e['word'].lower(): i for i, e in enumerate(books['gk'])}

FUNC = set('''the a an and or but if because although though while for to of in on at by with from into onto upon as
than that this these those it its he she they we you i me my your his her our their them whom whose which who
what when where why how be am is are was were been being do does did doing have has had having will would shall should
can could may might must ought need dare used one two three four five six seven eight nine ten all any both each either
neither every some such no nor not only own same so too very just up out down off over under again here there now then
about above below after before between among against through during without within along across yes no oh well also even
still yet already almost quite rather much more most less few little other another'''.split())


def ok(w):
    return w in lib and w not in FUNC and len(w) >= 3


def emit(ws, out):
    """ws: 有序词表；2-4 成组，>4 拆相邻对"""
    ws = [w for w in ws if ok(w)]
    if len(ws) < 2:
        return
    if len(ws) <= 4:
        out.append(ws)
    else:
        for i in range(len(ws) - 1):
            out.append([ws[i], ws[i + 1]])


text = open(RAW, encoding='utf-8').read()
sections = re.split(r'^##\s*$', text, flags=re.M)[1:]
raw_groups = []
for sec in sections:
    items = []  # (indent, word)
    for l in sec.split('\n'):
        m = re.match(r'^(\s*)-\s+(\S+)', l)
        if m:
            items.append((len(m.group(1)), m.group(2).lower().strip('.,;:')))
    if not items:
        continue
    minind = min(i for i, _ in items)
    # 策略1：顶层项
    tops = [w for i, w in items if i == minind]
    emit(tops, raw_groups)
    # 策略2：父+直接子
    for idx, (ind, w) in enumerate(items):
        if ind != minind:
            continue
        kids = []
        for j in range(idx + 1, len(items)):
            if items[j][0] <= ind:
                break
            if items[j][0] == ind + 4:  # 直接子（一级缩进）
                kids.append(items[j][1])
        if kids:
            emit([w] + kids, raw_groups)

print('原始候选组(双策略):', len(raw_groups))

# 过滤
cands = []
seen = set()
for grp in raw_groups:
    if not any(w not in covered for w in grp):
        continue
    sig = frozenset(grp)
    if sig in seen:
        continue
    if any(sig <= s for s in exist_sigs) or any(s < sig for s in exist_sigs):
        continue
    seen.add(sig)
    cands.append(grp)
cands.sort(key=lambda g: min(gk_order.get(w, 99999) for w in g))
print('过滤后候选组:', len(cands))
json.dump(cands, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for i, g in enumerate(cands):
    print('%3d. %s' % (i + 1, '/'.join(g)))
