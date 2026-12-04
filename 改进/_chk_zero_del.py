# -*- coding: utf-8 -*-
"""零删除终检：inner 仓库 HEAD 版 wordnote_cf.js 的每个组，当前编译是否都还在"""
import io, re, json, subprocess

REPO = r'D:\软件实现\单词记忆软件\下方中文释义版'
old_txt = subprocess.run(['git', '-C', REPO, 'show', 'HEAD:源码/wordnote_cf.js'],
                         capture_output=True).stdout.decode('utf-8')
new_txt = io.open(REP := r'D:\软件实现\单词记忆软件\下方中文释义版\源码\wordnote_cf.js',
                  encoding='utf-8').read()

def parse(txt):
    m = re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S)
    CF = json.loads(m.group(1))
    m2 = re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S)
    IX = json.loads(m2.group(1))
    return CF, IX

oCF, oIX = parse(old_txt)
nCF, nIX = parse(new_txt)
print('HEAD 版: %d 组 / %d 词' % (len(oCF), len(oIX)))
print('当前版: %d 组 / %d 词' % (len(nCF), len(nIX)))

miss_key = [k for k in oCF if k not in nCF]
print('HEAD 有、现在没的 key:', len(miss_key), miss_key[:10])

# 词集层面：HEAD 每个组的词集，现在是否仍有超集或等集存在
o_sigs = {k: frozenset(w.lower() for w, _, _ in v[2]) for k, v in oCF.items()}
n_sigs = {k: frozenset(w.lower() for w, _, _ in v[2]) for k, v in nCF.items()}
n_list = list(n_sigs.values())
lost = []
for k, s in o_sigs.items():
    if not any(s <= t for t in n_list):
        lost.append((k, sorted(s)))
print('HEAD 组词集在当前已无等集/超集的:', len(lost))
for l in lost[:10]:
    print('  LOST', l)

# 索引词
lost_words = [w for w in oIX if w not in nIX]
print('HEAD 索引词丢失:', len(lost_words), lost_words[:10])
