# -*- coding: utf-8 -*-
"""b11+b12 插入后校验：新词进索引 / 例句加粗 / 去重恒定 / 覆盖率"""
import io, re, json, glob, os, sys

SRC = r'D:\软件实现\单词记忆软件\下方中文释义版\源码\wordnote_cf.js'
txt = io.open(SRC, encoding='utf-8').read()
CF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S).group(1))
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S).group(1))
print('编译组数:', len(CF), ' 索引词:', len(IX))

CF_H = re.compile(r'^## \u7ec4 (\S+)\u3000(.+?)\u3000\u3014(.+?)\u3015$', re.M)
n_md = sum(len(CF_H.findall(io.open(f, encoding='utf-8').read()))
           for f in glob.glob(r'D:\软件实现\单词记忆软件\拓展\04_易混词\*.md'))
print('md 组数(含说明.md 示例):', n_md, ' 去重丢弃:', n_md - len(CF))

sys.path.insert(0, r'D:\软件实现\单词记忆软件\改进')
import _mk_cf_b11, _mk_cf_b12

# 1) 新词索引
miss, cnt = [], 0
for mod in (_mk_cf_b11, _mk_cf_b12):
    for g in mod.G:
        for w in [r[0] for r in g['rows']]:
            cnt += 1
            if w not in IX:
                miss.append(w)
print('b11+b12 词数:', cnt, ' 未进索引:', miss if miss else '无')

# 2) 例句加粗（WN_CF 全部组都查，不只新组）
bad = []
for k, v in CF.items():
    egs = v[5]
    nb = sum(1 for e in egs if '**' in e)
    if len(egs) < 2 or nb < 2:
        bad.append((k, len(egs), nb))
print('例句加粗不足的组:', len(bad), bad[:5] if bad else '')

# 3) 这批新组的例句逐条看
newg = []
for mod in (_mk_cf_b11, _mk_cf_b12):
    for g in mod.G:
        newg.append((g['rows'][0][0], g))
shown = 0
for w0, g in newg:
    for k, v in CF.items():
        ws = [r[0].lower() for r in v[2]]
        if all(w in ws for w in [r[0] for r in g['rows']]):
            if shown < 3:
                print('样例组', k, '|', v[0], '|例句:', v[5][:2])
                shown += 1
            break

# 4) 覆盖率（旧口径：全部词库词去功能词）
lib = io.open(r'D:\软件实现\单词记忆软件\下方中文释义版\源码\词库数据.js', encoding='utf-8').read()
keys = set(k.lower() for k in re.findall(r"[\"']([a-z]{2,30})[\"']\s*:", lib))
FUNC = set("""a an the and or but if then than so as of at by for with about into over after before
to from in on off out up down under above below near far
i you he she it we they me him her us them my your his its our their mine yours ours theirs
this that these those there here what which who whom whose when where why how
be am is are was were been being do does did doing done have has had having
will would shall should can could may might must not no yes
one two three four five six seven eight nine ten""".split())
content = {w for w in keys if w not in FUNC and w.isalpha()}
hit = {w for w in content if w in IX}
print('词库词: %d  内容词: %d  易混覆盖: %d  覆盖率: %.1f%%'
      % (len(keys), len(content), len(hit), 100.0 * len(hit) / len(content)))
