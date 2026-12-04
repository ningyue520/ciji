# -*- coding: utf-8 -*-
"""易混词内容词覆盖率（固定口径）：
核心考试词 = gk+cet4+cet6+ky 并集；内容词 = 并集 - 功能词黑名单；
分子 = WN_CF_IX 命中。"""
import io, json, re, sys

LIB = r'D:\软件实现\单词记忆软件\下方中文释义版\源码\词库数据.js'
t = io.open(LIB, encoding='utf-8').read().strip()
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
let lets get got go goes going went come came came take took make made say said
like need want know think see look use find give tell
""".split())
content = {w for w in core if w not in FUNC and w.isalpha()}

txt = io.open(r'D:\软件实现\单词记忆软件\下方中文释义版\源码\wordnote_cf.js', encoding='utf-8').read()
IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', txt, re.S).group(1))
CF = json.loads(re.search(r'WN_CF=(\{.*\})\s*;\s*const WN_CF_IX=', txt, re.S).group(1))

hit = {w for w in content if w in IX}
print('核心考试词并集:', len(core), ' 内容词:', len(content))
print('易混索引命中:', len(hit), ' 覆盖率: %.1f%%' % (100.0 * len(hit) / len(content)))
print('编译组数:', len(CF), ' 索引词总数:', len(IX))

# 未覆盖样例
miss = sorted(content - hit)
print('未覆盖样例(前30):', ' '.join(miss[:30]))
