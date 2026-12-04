# -*- coding: utf-8 -*-
"""重生成词库清理清单 v2：并入用户给的 46 个白名单词。"""
import sys
from collections import Counter

p = '改进/词库清理清单.md'
txt = open(p, encoding='utf-8').read()
lines = txt.split('\n')

start = None
for i, l in enumerate(lines):
    if l.startswith('| # | 单词 |'):
        start = i + 2
        break
rows = []
i = start
while i < len(lines) and lines[i].startswith('|'):
    c = [x.strip() for x in lines[i].strip().strip('|').split('|')]
    if len(c) == 4:
        rows.append(c)
    i += 1
tail = '\n'.join(lines[i:])

WL = """abiding abort abortion abortive abound abounding abridge abridged abridgement abyss abysmal
abash abashed abase abasement abate abatement abhor abhorrent abhorrence abnormal abnormality
abolish abolition abolitionist abrupt abruptly absent absence absent-minded absolute absolutely
absolve absolution absorb absorbed absorbing absorption abstract abstraction absurd absurdity
abundant abundance abuse abusive""".split()

wls = set(w.lower() for w in WL) | {'abridgment', 'absentminded'}
removed = [r for r in rows if r[1].lower() in wls]
kept = [r for r in rows if r[1].lower() not in wls]

catc = Counter(r[3] for r in kept)
letc = Counter(r[1][0].upper() for r in kept)
total = len(kept)

cat_order = ['生僻词', '无音标', '专名', '人名', '地名', '专业术语']
let_info = {'A': '词典附录整块'}
for k in 'CDEFGHIJKLMNOPQRSTUVWXYZ':
    let_info[k] = '零散残留'

out = []
w = out.append
w('# 词库清理清单（待确认，尚未删除）\n')
w('> 生成时间：2026-10-22　｜　数据源：`下方中文释义版/源码/词库数据.js` 里的「全部高频词」(top2w)')
w('> **v2**：已并入你给的 46 个 a 开头白名单词 —— 其中 3 个原本在待删表里，现已移出。\n')
w('## 一句话结论\n')
w('「全部高频词」现在有 **25062** 个词，其中混进了一整块 **A 开头的词典附录**：无人名价值、无考试价值、无通用价值的词条（`aaduction`、`aagaard`、`aage`、`aaginose`、`aai` 这类）。')
w('建议删除 **%d 条**，删完还剩 **%d 条**，A 区从 6,725 词降到 %s 词，和 B~Z 的密度一致。\n'
  % (total, 25062 - total, format(6725 - letc.get('A', 0), ',')))
w('## 判定规则（可复核）\n')
w('词库里的音标有两种写法：\n')
w('- **`/əˈbændən/` 这种带斜杠的** —— 后来的精选词条（`evocative`、`skirmish`、`trucker`、`wildflower`…），共 12,197 条非考纲词，**全部保留**；')
w("- **`'gʌvәnmәnt` 这种不带斜杠或干脆没有音标的** —— 早年从词典整段导入的附录，**不在任何考纲词书里**的，共 %d 条，**建议删除**。\n"
  % total)
w('考纲词（高考 3500 / 四级 / 六级 / 考研的并集，7,384 条）不受影响，一条不动。')
w('另有 **白名单**：你点名要留的 46 个 a 开头词，无论音标格式如何一律保留（见下一节）。\n')

w('## 白名单（已保留，绝不删除）\n')
w('你给的 46 个词。下表标出它们在库里原本的状态，**其中 3 个原本会被误删，已划入白名单**：\n')
w('| # | 单词 | 原本状态 | 处理 |')
w('|---|---|---|---|')
status = {
    'abiding': ('精选词条（带斜杠音标）', '保留'),
    'abort': ('精选词条', '保留'),
    'abortion': ('考纲词（四级/六级/考研）', '保留'),
    'abortive': ('精选词条', '保留'),
    'abound': ('考纲词', '保留'),
    'abounding': ('词典附录（无音标）', '**白名单救回**'),
    'abridge': ('精选词条', '保留'),
    'abridged': ('库里没有这条', '—'),
    'abridgement': ('库里没有（有美式 `abridgment`，已保留）', '—'),
    'abyss': ('精选词条', '保留'),
    'abysmal': ('精选词条', '保留'),
    'abash': ('库里没有这条', '—'),
    'abashed': ('库里没有这条', '—'),
    'abase': ('精选词条', '保留'),
    'abasement': ('精选词条', '保留'),
    'abate': ('精选词条', '保留'),
    'abatement': ('精选词条', '保留'),
    'abhor': ('精选词条', '保留'),
    'abhorrent': ('精选词条', '保留'),
    'abhorrence': ('精选词条', '保留'),
    'abnormal': ('考纲词', '保留'),
    'abnormality': ('精选词条', '保留'),
    'abolish': ('考纲词', '保留'),
    'abolition': ('精选词条', '保留'),
    'abolitionist': ('精选词条', '保留'),
    'abrupt': ('考纲词', '保留'),
    'abruptly': ('精选词条', '保留'),
    'absent': ('考纲词', '保留'),
    'absence': ('考纲词', '保留'),
    'absent-minded': ('词典附录（音标无斜杠）', '**白名单救回**'),
    'absolute': ('考纲词', '保留'),
    'absolutely': ('考纲词', '保留'),
    'absolve': ('精选词条', '保留'),
    'absolution': ('库里没有这条', '—'),
    'absorb': ('考纲词', '保留'),
    'absorbed': ('库里没有这条', '—'),
    'absorbing': ('精选词条', '保留'),
    'absorption': ('考纲词', '保留'),
    'abstract': ('考纲词', '保留'),
    'abstraction': ('精选词条', '保留'),
    'absurd': ('考纲词', '保留'),
    'absurdity': ('精选词条', '保留'),
    'abundant': ('考纲词', '保留'),
    'abundance': ('考纲词', '保留'),
    'abuse': ('考纲词', '保留'),
    'abusive': ('精选词条', '保留'),
}
for n, word in enumerate(WL, 1):
    st, ac = status.get(word, ('—', '保留'))
    w('| %d | %s | %s | %s |' % (n, word, st, ac))
w('')
w('> 备注：`absentminded`（连写变体，无音标）也一并保留，避免同一个词删一半留一半。')
w('> 库里确实没有的 6 条（abridged / abridgement / abash / abashed / absolution / absorbed），不是被删了，是本来就没收录；要补的话我从释义源单独加进去。\n')

w('## 分类统计（已扣白名单）\n')
w('| 类别 | 条数 | 例子 |')
w('|---|---|---|')
ex = {
    '生僻词': 'aalboot（捕鳗帆船）、abactor（盗畜者）、ablastous',
    '无音标': 'aagaard、aage、aaginose、aai、aak',
    '专名': 'Aalenian（阿连阶）、Acanthocereus（刺萼柱属）、Afros',
    '人名': 'aaron、abraham、ahmed、agnes',
    '地名': 'aberdeen、abbas、aarschot',
    '专业术语': 'aaduction（收[作用]）、acetylanthranil（乙酰氨茴内酐）、adenohypophysis（腺垂体）',
}
for c in cat_order:
    w('| %s | %d | %s |' % (c, catc.get(c, 0), ex.get(c, '')))
w('| **合计** | **%d** | |\n' % total)

w('## 按首字母分布\n')
w('| 字母 | 待删 | 说明 |')
w('|---|---|---|')
for k in sorted(letc):
    w('| %s | %d | %s |' % (k, letc[k], let_info.get(k, '')))
w('')

w('## 完整清单（%d 条，按字母排序）\n' % total)
w('| # | 单词 | 中文释义 | 归类 |')
w('|---|---|---|---|')
for n, r in enumerate(kept, 1):
    w('| %d | %s | %s | %s |' % (n, r[1], r[2], r[3]))
w('')

new = '\n'.join(out) + tail
open(p, 'w', encoding='utf-8').write(new)
print('原 %d 条 -> 新 %d 条，移出 %d 条: %s' % (len(rows), total, len(removed), [r[1] for r in removed]))
