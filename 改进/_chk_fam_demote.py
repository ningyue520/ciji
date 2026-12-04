# -*- coding: utf-8 -*-
# 只读抽查：源数据标为后缀派生、但 _fam_level 判成 sibling（被藏进默认折叠的「同根词」组）的词对。
# 不改任何数据，只输出报告。
import re, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fam_level import relation

BASE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE, '..', '改进', '词族源数据')
SRC_DIR = os.path.normpath(SRC_DIR)
COMPILED_DIR = os.path.normpath(os.path.join(BASE, '..', '拓展', '06_派生词'))
FREQ = os.path.join(BASE, '_权威数据', 'en_50k.txt')

# ---------- 词频表 ----------
freq_rank = {}
try:
    with open(FREQ, encoding='utf-8') as fh:
        for i, line in enumerate(fh, 1):
            w = line.split()[0].lower() if line.split() else ''
            if w and w not in freq_rank:
                freq_rank[w] = i
except FileNotFoundError:
    print('!! 词频表缺失', FREQ)

def fr(w):
    return freq_rank.get(w.lower(), 99999)

# ---------- 主词库（App 7178 词，用于标「是否 App 内词」） ----------
app_words = set()
books = os.path.normpath(os.path.join(BASE, '..', '下方中文释义版', '源码', '词库数据.js'))
try:
    with open(books, encoding='utf-8') as fh:
        for m in re.finditer(r'"word":"([^"]+)"', fh.read()):
            app_words.add(m.group(1).lower())
except FileNotFoundError:
    print('!! 主词库缺失', books)

# ---------- 解析源数据 fam_*.md ----------
# 行格式: 词头:派生词 词性 释义… 构词;派生词 词性 释义… 构词;…
src_items = []   # (head, derived, pos, gloss, cifu)
src_heads = {}   # head -> set(derived)  全量（含同根/词根），供「编译缺失」对比
for path in sorted(glob.glob(os.path.join(SRC_DIR, 'fam_*.md'))):
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or ':' not in line or line.startswith('#'):
            continue
        head, rest = line.split(':', 1)
        head = head.strip().lower()
        for item in rest.split(';'):
            toks = item.strip().split()
            if len(toks) < 3:
                continue
            d, pos, cifu = toks[0].lower(), toks[1], toks[-1]
            gloss = ' '.join(toks[2:-1])
            src_heads.setdefault(head, set()).add(d)
            src_items.append((head, d, pos, gloss, cifu))

# ---------- 解析编译产物 拓展/06_派生词/*.md（App 实际渲染的数据） ----------
comp_heads = {}
cur = None
for path in sorted(glob.glob(os.path.join(COMPILED_DIR, '*.md'))):
    for line in open(path, encoding='utf-8'):
        m = re.match(r'^## (\S+)　', line)
        if m:
            cur = m.group(1).lower()
            comp_heads.setdefault(cur, set())
            continue
        m = re.match(r'^\|\s*([a-zA-Z][\w\-\']*)\s*\|', line)
        if m and cur:
            comp_heads[cur].add(m.group(1).lower())

# ---------- 1) 降级检查：源标后缀派生，判据说 sibling ----------
SUFFIX_RE = re.compile(r'^-[a-z]')
demoted = []          # (freq, head, derived, pos, gloss, cifu)
for head, d, pos, gloss, cifu in src_items:
    if not SUFFIX_RE.match(cifu):
        continue
    if relation(head, d) != 'sibling':
        continue
    demoted.append((fr(head), head, d, pos, gloss, cifu))

demoted.sort()
uniq_heads = sorted(set(x[1] for x in demoted))
in_app = [x for x in demoted if x[1] in app_words]
in_app_heads = sorted(set(x[1] for x in in_app))

# ---------- 2) 缺失检查：源数据有、编译产物里任何组都找不到（仅看 App 内词头） ----------
missing = []
for head in sorted(src_heads):
    if head not in app_words:
        continue
    for d in src_heads[head]:
        if d not in comp_heads.get(head, set()):
            # 只关心派生类（源里构词是后缀/前缀派生，不含「同根/词根」标记的粗查略过——这里按词对比即可）
            missing.append((fr(head), head, d))
missing.sort()
miss_uniq = sorted(set((h, d) for _, h, d in missing))

print('=' * 72)
print('抽查结论 1：源数据标为「后缀派生」却被判 sibling、藏进默认折叠同根词组')
print('=' * 72)
print('总词对数: %d   涉及词头: %d   其中 App 内词头: %d（词对 %d）' %
      (len(demoted), len(uniq_heads), len(in_app_heads), len(in_app)))
print()
print('App 内受影响词头 Top 40（按词频升序=越常用越靠前）:')
seen = set()
shown = 0
for f, head, d, pos, gloss, cifu in in_app:
    if head in seen:
        continue
    seen.add(head)
    shown += 1
    print('  %-14s -> %-16s [%s] %s  (构词 %s, 词频#%d)' % (head, d, pos, gloss[:20], cifu, f))
    if shown >= 40:
        break

print()
print('=' * 72)
print('抽查结论 2：源数据里有、编译产物任何组都找不到的派生（真缺失, App 内词头）')
print('=' * 72)
print('缺失词对数: %d   涉及词头: %d' % (len(miss_uniq), len(set(h for h, d in miss_uniq))))
seen2 = set()
shown2 = 0
for h, d in miss_uniq:
    if h in seen2:
        continue
    seen2.add(h)
    shown2 += 1
    print('  %-14s 缺 -> %s  (词频#%d)' % (h, d, fr(h)))
    if shown2 >= 40:
        break

print()
print('详细清单已写出: _chk_fam_demote.tsv / _chk_fam_missing.tsv')
with open(os.path.join(BASE, '_chk_fam_demote.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('词频\t词头\t派生词\t词性\t释义\t构词\tApp内\n')
    for f, head, d, pos, gloss, cifu in demoted:
        fh.write('%d\t%s\t%s\t%s\t%s\t%s\t%s\n' % (f, head, d, pos, gloss, cifu, 'Y' if head in app_words else ''))
with open(os.path.join(BASE, '_chk_fam_missing.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('词频\t词头\t缺失的派生词\n')
    for h, d in miss_uniq:
        fh.write('%d\t%s\t%s\n' % (fr(h), h, d))
