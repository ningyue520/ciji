# -*- coding: utf-8 -*-
"""迁移后专项校验：
1. 67 个义近组的词集确实从 WN_CF 消失；
2. 除这 67 组外，HEAD 里没有任何组/词丢失（本次是用户批准的定向迁走，不是静默删除）；
3. 报告迁移后规模与覆盖率。
"""
import io, re, json, glob, os, sys, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '下方中文释义版', '源码', 'wordnote_cf.js')
txt = io.open(SRC, encoding='utf-8').read()
CF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S).group(1))
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S).group(1))
print('== 迁移后编译产物 ==')
print('组数: %d   索引词: %d' % (len(CF), len(IX)))

mig = json.load(io.open(os.path.join(ROOT, '改进', '_migrated_list.json'), encoding='utf-8'))
# 迁走组的词集（从 _已迁走 档解析）
CF_H = re.compile(r'^## 组 (\S+)\u3000(.+?)\u3000〔(.+?)〕$')
ROW = re.compile(r'^\| (.*) \|$')
mig_sigs = {}
lines = io.open(os.path.join(ROOT, '拓展', '04_易混词', '_已迁走_义近同中文组_可能是错误的.md'),
                encoding='utf-8').read().splitlines()
gid = None
rows = []
for l in lines:
    m = CF_H.match(l)
    if m:
        if gid:
            mig_sigs[gid] = frozenset(w.lower() for w, _, _ in rows)
        gid, rows = m.group(1), []
        continue
    m = ROW.match(l)
    if m and gid:
        cells = [c.strip() for c in m.group(1).split('|')]
        if len(cells) >= 3 and cells[0] != '词' and not set(cells[0]) <= set('-: '):
            w = cells[0].replace('**', '').strip()
            if w:
                rows.append([w, cells[1], cells[2]])
if gid:
    mig_sigs[gid] = frozenset(w.lower() for w, _, _ in rows)
print('已迁走档解析出 %d 组词集' % len(mig_sigs))

now_sigs = [frozenset(w.lower() for w, _, _ in v[2]) for v in CF.values()]
still = [g for g, s in mig_sigs.items() if any(s <= n for n in now_sigs)]
print('迁走后仍残留在 WN_CF 的组:', still if still else '无 ✓')

# 对 HEAD 的零删除校验（迁走的 67 组豁免）
REPO = os.path.join(ROOT, '下方中文释义版')
old_txt = subprocess.run(['git', '-C', REPO, 'show', 'HEAD:源码/wordnote_cf.js'],
                         capture_output=True).stdout.decode('utf-8')
oCF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', old_txt, re.S).group(1))
oIX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', old_txt, re.S).group(1))
mig_sets = list(mig_sigs.values())
lost, lost_w = [], []
for k, v in oCF.items():
    s = frozenset(w.lower() for w, _, _ in v[2])
    if not any(s <= n for n in now_sigs) and not any(s <= m for m in mig_sets):
        lost.append((k, v[0]))
for w in oIX:
    if w not in IX and not any(w in m for m in mig_sets):
        lost_w.append(w)
print('== 零删除（67 组迁走豁免）==')
print('HEAD %d 组 / %d 词 → 现在 %d 组 / %d 词' % (len(oCF), len(oIX), len(CF), len(IX)))
print('非计划丢失组:', lost if lost else '无 ✓')
print('非计划丢失词:', lost_w if lost_w else '无 ✓')

# 类型构成
import collections
tc = collections.Counter(v[1] for v in CF.values())
print('== 类型构成 ==', dict(tc.most_common()))

# 覆盖率
t = io.open(os.path.join(ROOT, '下方中文释义版', '源码', '词库数据.js'), encoding='utf-8').read().strip()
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
print('内容词 %d  覆盖 %d  覆盖率 %.1f%%' % (len(content), len(hit), 100.0 * len(hit) / len(content)))

# 例句完整性
bad = [(k, v[0]) for k, v in CF.items() if len(v[5]) < 2 or sum(1 for e in v[5] if '**' in e) < 2]
print('例句加粗不足的组:', len(bad), bad[:3] if bad else '✓')
