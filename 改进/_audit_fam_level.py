# -*- coding: utf-8 -*-
"""审计《06_派生词》：确认没有「兄弟」冒充「本词的派生」。

用户 2026-10-25 报：actually 的词形家族里出现 act / action / activity / actor / actress。
这些是 act 的派生，跟 actually 是兄弟。挂在 actually 名下、还标着「-ion」，
等于说「actually 加 -ion 得到 action」。

判据统一放在 改进/_fam_level.py（生成器和这里共用同一份，避免口径漂移）。
本脚本审的是**生成后的 md**（不是输入），所以能直接抓回归。

输出三类：
  ✗ 错层   兄弟行还留在「名词/动词/形容词/副词/否定反义」组里  → 必修
  ? 可疑   「词根」组里的词并不是本词的前缀/词干               → 人工核
  统计     派生行 / 同根词行 / 各组分布
"""
import glob
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _fam_level import relation, affix_of          # noqa: E402

BASE = 'D:/软件实现/单词记忆软件/拓展/06_派生词'
POS_GROUP = {'名词', '动词', '形容词', '副词', '否定 · 反义'}
SIB_GROUP = {'同根词'}


def load():
    """{词头: [(组名, 派生词, 词性, 中文, 构词, 来源)]}"""
    fam, cur, grp = defaultdict(list), None, None
    for p in sorted(glob.glob(BASE + '/*.md')):
        for line in open(p, encoding='utf-8'):
            line = line.rstrip('\n')
            if line.startswith('## '):
                cur = re.match(r'##\s+(\S+)', line).group(1).strip()
                grp = None
                continue
            m = re.match(r'^\*\*(.+?)\*\*', line)
            if m:
                grp = m.group(1).strip()
                continue
            if not line.startswith('|') or not cur or not grp:
                continue
            c = [x.strip() for x in line.strip('|').split('|')]
            if len(c) < 5 or c[0] in ('派生词', '') or set(c[0]) <= set('-: '):
                continue
            fam[cur].append((grp, c[0], c[1], c[2], c[3], c[4]))
    return fam


def main():
    fam = load()
    cnt = Counter()
    wrong = defaultdict(list)
    odd_root = defaultdict(list)
    for h, rows in fam.items():
        for grp, d, pos, zh, rel, src in rows:
            r = relation(h, d)
            cnt[(grp, r)] += 1
            if grp in POS_GROUP and r == 'sibling':
                # 合成词 / 拼写变体本来就是本族成员，留在原组不算错
                if rel in ('复合', '合成', '异写', '英式拼写', '全称', '省略',
                           '变体', '美式拼写', '旧拼法', '现代拼法', '缩略', '缩写',
                           '不规则', '复数', '单数', '短语'):
                    continue
                wrong[h].append((d, grp, rel, r))
            if grp == '词根' and r not in ('root', 'derived'):
                odd_root[h].append((d, r))

    n_pos = sum(v for (g, _), v in cnt.items() if g in POS_GROUP)
    n_sib = sum(v for (g, _), v in cnt.items() if g in SIB_GROUP)
    print('词头 %d ／ 关系行 %d（派生组 %d ／ 同根词组 %d）'
          % (len(fam), len(fam) and n_pos + n_sib, n_pos, n_sib))
    print()
    print('组 × 层级 分布：')
    for (g, r), v in sorted(cnt.items(), key=lambda x: (x[0][0], -x[1])):
        flag = ''
        if g in POS_GROUP and r == 'sibling':
            flag = '  ← 兄弟混进派生组'
        print('  %-14s %-8s %6d%s' % (g, r, v, flag))
    print()
    print('✗ 错层（兄弟混进派生组）：%d 个词头 / %d 行'
          % (len(wrong), sum(len(v) for v in wrong.values())))
    for h, v in sorted(wrong.items(), key=lambda x: -len(x[1]))[:15]:
        print('  %-14s %d 行：%s' % (h, len(v), ' '.join(x[0] for x in v[:6])))
    print()
    print('? 「词根」组里判不出是词根的：%d 个词头 / %d 行'
          % (len(odd_root), sum(len(v) for v in odd_root.values())))
    for h, v in sorted(odd_root.items(), key=lambda x: -len(x[1]))[:15]:
        print('  %-14s %s' % (h, ' '.join('%s(%s)' % (x[0], x[1]) for x in v[:6])))
    print()
    for w in ('actually', 'action', 'act', 'economy', 'able', 'happy', 'success'):
        print('--- %s ---' % w)
        for grp, d, pos, zh, rel, src in fam.get(w, []):
            print('   [%-10s] %-14s %-8s %-8s %-10s %s'
                  % (grp, d, pos, relation(w, d), rel, zh[:16]))
    print()


if __name__ == '__main__':
    main()
