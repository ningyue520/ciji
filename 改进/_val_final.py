# -*- coding: utf-8 -*-
"""b13+b14+b15 终检 + 全量零删除 + 覆盖率 + 例句 + 类型构成"""
import io, re, json, glob, os, sys, subprocess, collections

SRC = r'D:\软件实现\单词记忆软件\下方中文释义版\源码\wordnote_cf.js'
txt = io.open(SRC, encoding='utf-8').read()
CF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S).group(1))
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S).group(1))
print('== 编译产物 ==')
print('组数:', len(CF), ' 索引词:', len(IX))

sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
import _mk_cf_b13, _mk_cf_b14, _mk_cf_b15
miss, cnt = [], 0
for mod in (_mk_cf_b13, _mk_cf_b14, _mk_cf_b15):
    for g in mod.G:
        for r in g['rows']:
            cnt += 1
            if r[0].lower() not in IX:
                miss.append(r[0])
print('b13+b14+b15 词数:', cnt, ' 未进索引:', miss if miss else '无')

bad = [(k, v[0]) for k, v in CF.items()
       if len(v[5]) < 2 or sum(1 for e in v[5] if '**' in e) < 2]
print('例句加粗不足的组:', len(bad), bad[:3] if bad else '')

# 类型构成
tc = collections.Counter(v[1] for v in CF.values())
print('类型构成:', dict(tc.most_common()))
form_rel = sum(n for t, n in tc.items() if '形' in t or '音' in t)
print('形/音相关组: %d / %d = %.1f%%' % (form_rel, len(CF), 100.0 * form_rel / len(CF)))

# 来源构成
sc = collections.Counter(v[6] for v in CF.values())
print('来源构成:')
for s, n in sc.most_common(12):
    print('   %-28s %d' % (s, n))

# 覆盖率
t = io.open(r'D:\软件实现\单词记忆软件\下方中文释义版\源码\词库数据.js', encoding='utf-8').read().strip()
data = json.loads(t[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
core = set()
for b in ('gk', 'cet4', 'cet6', 'ky'):
    for e in data[b]:
        core.add(e['word'].strip().lower())
FUNC = set("""a an the and or but if then than so as of at by for with about into over after before
to from in on off out up down under above below near far
i you he she it we they me him her us them my your his its our their mine yours ours theirs
this that these those there here what which who whom whose when where why how
be am is are was were been being do does did doing done have has had having
will would shall should can could may might must not no yes
one two three four five six seven eight nine ten
just very too also only even still yet ever never always often sometimes usually
well good big small new old young long short high low
mr mrs ms dr prof etc
let lets get got go goes going went come came take took make made say said
like need want know think see look use find give tell""".split())
content = {w for w in core if w not in FUNC and w.isalpha()}
hit = {w for w in content if w in IX}
print('== 覆盖率 ==')
print('内容词: %d  覆盖: %d  覆盖率: %.1f%%' % (len(content), len(hit), 100.0 * len(hit) / len(content)))

# 零删除（对 inner HEAD）
REPO = r'D:\软件实现\单词记忆软件\下方中文释义版'
old_txt = subprocess.run(['git', '-C', REPO, 'show', 'HEAD:源码/wordnote_cf.js'],
                         capture_output=True).stdout.decode('utf-8')
oCF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', old_txt, re.S).group(1))
oIX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', old_txt, re.S).group(1))
n_sigs = [frozenset(w.lower() for w, _, _ in v[2]) for v in CF.values()]
lost = [k for k, v in oCF.items() if not any(frozenset(w.lower() for w, _, _ in v[2]) <= s for s in n_sigs)]
lost_w = [w for w in oIX if w not in IX]
print('== 零删除 ==')
print('HEAD %d 组 / %d 词 → 现在 %d 组 / %d 词；词集丢失 %d，索引词丢失 %d'
      % (len(oCF), len(oIX), len(CF), len(IX), len(lost), len(lost_w)))
