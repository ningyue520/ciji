# -*- coding: utf-8 -*-
"""把 _miss_tiers.tsv / _miss_groups.tsv 汇总成可阅读的盘点报告 md。"""
import io
from collections import defaultdict
from datetime import datetime

ROOT = r'D:/软件实现/单词记忆软件'
rows = [l.rstrip('\n').split('\t') for l in io.open(ROOT + r'/改进/_miss_tiers.tsv', encoding='utf-8')][1:]
groups = [l.rstrip('\n').split('\t') for l in io.open(ROOT + r'/改进/_miss_groups.tsv', encoding='utf-8')]

TIER = {
    'T1': ('T1', '只差一个字母、非同词干', '必配。铁律里唯一「必配」档，学生真会混'),
    'T2': ('T2', '异序词（字母重排）', '必配。用户已认可该类型（steal/stale/tales/slate）'),
    'T3': ('T3', 'lev≤2 且同首/同末（机筛池）', '待人工。噪声高，且混着派生前缀对，必须逐组看过'),
    'S': ('S', '只有同词干邻居', '不该配。派生/屈折关系，铁律枪毙；归词形家族模块'),
    'N': ('N', '完全无邻居', '本地无解。只能靠外部词典全量清单'),
}
ORDER = ['T1', 'T2', 'T3', 'S', 'N']
now = datetime.now().strftime('%Y-%m-%d %H:%M')

by = defaultdict(list)
for w, t, cn, nb in rows:
    by[t].append((w, cn, nb))
total = len(rows)

o = []
o.append('# 未覆盖词盘点（易混词）')
o.append('')
o.append('> **生成时间：%s（GMT+8）** · 脚本 `改进/_miss_pool.py` + `_miss_est.py`' % now)
o.append('> 口径：内容词 **7226** = 四书并集(gk+cet4+cet6+ky) − 功能词（`改进/_func_words.py`，统一口径）；')
o.append('> 已覆盖 = 命中 `WN_CF_IX`。当前 **1619 组 / 索引 3609 词**。')
o.append('')
o.append('---')
o.append('')
o.append('## 1. 一句话结论')
o.append('')
o.append('**7226 个内容词里，还有 %d 个（%.1f%%）没进任何易混词组。**' % (total, 100.0 * total / 7226))
o.append('这 %d 个不是一样难：' % total)
o.append('')
o.append('- **1476 个（37.8%）有硬形近依据**，能直接配组（T1 + T2）；')
o.append('- **1455 个（37.3%）只有 lev≤2 的弱邻居**，要人工过，噪声高（T3）；')
o.append('- **972 个（24.9%）本地配不了**——641 个只有同词干派生邻居（铁律枪毙）、331 个词库里压根没有拼近邻居（S + N）。')
o.append('')
o.append('## 2. 五档分类')
o.append('')
o.append('| 档 | 词数 | 占未覆盖 | 含义 | 处置 |')
o.append('|---|---|---|---|---|')
for t in ORDER:
    n = len(by[t])
    o.append('| %s | %d | %.1f%% | %s | %s |' % (t, n, 100.0 * n / total, TIER[t][1], TIER[t][2].split('。')[0]))
o.append('| **合计** | **%d** | 100%% | | |' % total)
o.append('')
for t in ORDER:
    lst = by[t]
    o.append('### %s · %s（%d 词）' % (t, TIER[t][1], len(lst)))
    o.append('')
    o.append('%s。' % TIER[t][2])
    o.append('')
    ex = lst[:15]
    o.append('| 词 | 中文 | 邻居样例（词库内） |')
    o.append('|---|---|---|')
    for w, cn, nb in ex:
        o.append('| %s | %s | %s |' % (w, cn, nb if nb else '（无）'))
    if len(lst) > 15:
        o.append('')
        o.append('（其余 %d 个见 `改进/_miss_tiers.tsv`，筛 `档=%s`）' % (len(lst) - 15, t))
    o.append('')

# S / N 全量紧凑列表
for t in ('S', 'N'):
    lst = sorted(by[t])
    o.append('#### %s 档全量（%d）' % (t, len(lst)))
    o.append('')
    words = [w for w, cn, nb in lst]
    for i in range(0, len(words), 8):
        o.append('  ' + ' · '.join(words[i:i + 8]))
    o.append('')

o.append('## 3. 还能凑出多少组（贪心估算，未写入数据）')
o.append('')
o.append('按「组内两两相近、≤5 词、同词干剔除、至少 1 个未覆盖词」聚类，T1+T2 档可凑：')
o.append('')
misset = {w for w, t, cn, nb in rows}
newcov = sum(1 for g in groups for x in g[0].split(' / ') if x in misset)
o.append('- **候选组 %d 组**（共 %d 个词位），可把 **%d 个未覆盖词**带进易混词；'
         % (len(groups), sum(len(g[0].split(' / ')) for g in groups), newcov))
sz = defaultdict(int)
for g in groups:
    sz[len(g[0].split(' / '))] += 1
o.append('- 组大小分布：' + '、'.join('%d 词组 %d 个' % (k, sz[k]) for k in sorted(sz)) + '；')
d = defaultdict(int)
for g in groups:
    d[g[0][0]] += 1
o.append('- 首字母分布（可直接按 md 现有分片分批）：')
o.append('')
o.append('  ' + ' '.join('%s:%d' % (k, d[k]) for k in sorted(d)))
o.append('')
o.append('前 40 组示例（`(锚)` 表示组里有已覆盖词，过闸稳）：')
o.append('')
o.append('```')
for g in groups[:40]:
    o.append('  %-45s %s' % (g[0], '(锚)' if g[1] == 'yes' else ''))
o.append('```')
o.append('')
o.append('## 4. 覆盖率天花板')
o.append('')
o.append('| 阶段 | 覆盖词 | 覆盖率 |')
o.append('|---|---|---|')
o.append('| 现在 | 3323 | 46.0% |')
o.append('| + T1/T2 候选组（%d 组 / 新增 %d 词） | %d | %.1f%% |' %
         (len(groups), newcov, 3323 + newcov, 100.0 * (3323 + newcov) / 7226))
o.append('| 理论上限（减去 S 641 + N 331 配不了的） | 6254 | 86.5% |')
o.append('')
o.append('> 86.5% 是乐观上限：T3 档 1455 词里至少 168 个是 `un-/in-/re-/dis-` 派生前缀对')
o.append('> （acceptable/unacceptable 一类），按铁律同样不该配，真配完大概落在 70%~80%。')
o.append('')
o.append('## 5. 下一步怎么做（沿用交接文档 13 §5 五道闸门 + 14 §4 筛选方法）')
o.append('')
o.append('1. **先吃 T1+T2**：按首字母切成 26 批（s 134 / b 100 / c 102 / p 94 / r 79 …），')
o.append('   用 `_mk_cf_b1.py` 的 `process(G, apply=False)` dry-run 过五道闸门，通过才 apply；')
o.append('2. **中文必须回库校验**（rows 四元组第三项是校验 key），不许自造中文；')
o.append('3. **同词干枪毙**（`lcp ≥ max(5, 0.6×短词长)` 或后缀剥离命中即判同词干）；')
o.append('4. **短词（≤5 字母）lev 必须 = 1**，否则 level/development 这类垃圾会进来；')
o.append('5. **子集跳过、超集标记不插**（防 steal/stale 拆出三组冗余）；')
o.append('6. **T3 档要人工逐组看**，不许机筛直塞；')
o.append('7. **S 档不配**（归词形家族），**N 档等外部资料**（Merriam-Webster 等全量混淆词清单）。')
o.append('')
o.append('## 6. 本次产物')
o.append('')
o.append('| 文件 | 内容 |')
o.append('|---|---|')
o.append('| `改进/_func_words.py` | 功能词黑名单（统一口径，新脚本一律 import） |')
o.append('| `改进/_miss_pool.py` | 分档盘点脚本（T1/T2/T3/S/N） |')
o.append('| `改进/_miss_tiers.tsv` | %d 个未覆盖词 + 档位 + 中文 + 邻居样例 |' % total)
o.append('| `改进/_miss_est.py` | 候选组贪心估算（只算不写） |')
o.append('| `改进/_miss_groups.tsv` | %d 个候选组 + 是否含已覆盖锚点 |' % len(groups))
o.append('')
o.append('**本次只盘点，未写入 `拓展/04_易混词/` 任何组，未同步 assets、未打包。**')
o.append('')

io.open(ROOT + r'/改进/_未覆盖词盘点.md', 'w', encoding='utf-8').write('\n'.join(o))
print('已写 改进/_未覆盖词盘点.md，%d 行' % len(o))
