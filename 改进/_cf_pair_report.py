# -*- coding: utf-8 -*-
"""把 _cf_pair_all.py 的全量结果汇总成盘点报告（新口径：逐词找形近，不分档取舍）。"""
import io
from collections import defaultdict
from datetime import datetime

ROOT = r'D:/软件实现/单词记忆软件'
rows = [l.rstrip('\n').split('\t') for l in io.open(ROOT + r'/改进/_形近候选_全量.tsv', encoding='utf-8')][1:]
now = datetime.now().strftime('%Y-%m-%d %H:%M')

WHY = {
    'lev1': ('只差一个字母（编辑距离=1）', 'abide/aside、acute/cute、across/cross'),
    'ana': ('异序词（字母重排）', 'bedroom/boredom、bugle/bulge、cinema/anemic'),
    'lev2': ('lev≤2 且同首或同末两字母', 'abnormal/normal、absolute/obsolete、absorb/absurd'),
    'phon': ('音近（音标归一相同）', 'sea/see、write/right 一类'),
    'lev3': ('lev≤3 放宽（共享前/后缀≥4、长度差≤2）', 'adaptation/adoption、agreement/amazement'),
    'NONE': ('本地词库里找不到形近邻居', 'acquaintance、badminton、helicopter、kangaroo'),
}
ORDER = ['lev1', 'ana', 'lev2', 'phon', 'lev3', 'NONE']

unm = [r for r in rows if r[2] == '0']
cov = [r for r in rows if r[2] == '1']
d = defaultdict(int)
for r in unm:
    d[r[3]] += 1

o = []
o.append('# 形近易混词 · 全量配对盘点（逐词口径）')
o.append('')
o.append('> **生成时间：%s（GMT+8）** · 脚本 `改进/_cf_pair_all.py` → `_形近候选_全量.tsv`' % now)
o.append('>')
o.append('> **口径（2026-10-26 用户定）**：易混词**不按性价比分档、不挑词**——')
o.append('> 7226 个内容词**逐个去看**能不能找到长得像、容易记混的词。')
o.append('> 同词干一律不配（**派生也不算**，abdomen/abdominal、achievement/achieve 都不进易混词，')
o.append('> 那是词形家族的事；只有纯屈折之外的形态关系才配）。')
o.append('> 本文件里「依据」只是**记录这个词的形近关系从哪来**，不是优先级。')
o.append('')
o.append('> ⚠ `改进/_未覆盖词盘点.md` 是旧口径（按「学生真会混的概率」分 T1/T2/T3/S/N 并说「必配/不该配」），')
o.append('> 已被用户否定，只作历史参考，**以本文件为准**。')
o.append('')
o.append('---')
o.append('')
o.append('## 1. 总账')
o.append('')
o.append('| 项 | 数 |')
o.append('|---|---|')
o.append('| 内容词总数（四书并集 − 功能词） | 7226 |')
o.append('| 已有易混词 | %d（46.0%%） |' % len(cov))
o.append('| 还没有易混词 | **%d（54.0%%）** |' % len(unm))
o.append('| 其中：本地能找到形近邻居 | %d（%.1f%%） |' % (len(unm) - d['NONE'], 100.0 * (len(unm) - d['NONE']) / len(unm)))
o.append('| 其中：本地放宽后仍找不到（要外部资料） | **%d（%.1f%%）** |' % (d['NONE'], 100.0 * d['NONE'] / len(unm)))
o.append('')
o.append('## 2. 未覆盖 %d 个词，形近关系从哪来' % len(unm))
o.append('')
o.append('| 依据 | 词数 | 占未覆盖 | 说明 | 例 |')
o.append('|---|---|---|---|---|')
for k in ORDER:
    o.append('| %s | %d | %.1f%% | %s | %s |' % (k, d[k], 100.0 * d[k] / len(unm), WHY[k][0], WHY[k][1]))
o.append('')
o.append('> `phon` 为 0 不是音近无效，是排在它前面的档已经把词都截走了（走到音近这步的词极少）。')
o.append('> `lev3` 是放宽档，**长得像的程度最弱，配组时要逐条眼看**，不像的就别配、留给外部资料。')
o.append('')
for k in ORDER:
    ex = [r for r in unm if r[3] == k][:20]
    if not ex and k == 'phon':
        continue
    o.append('### %s · %s（%d 词）' % (k, WHY[k][0], d[k]))
    o.append('')
    if k == 'NONE':
        words = [r[0] for r in ex]
        o.append('本地确实找不到形近邻居的词（共 %d，先列 %d）：' % (d[k], len(words)))
        o.append('')
        for i in range(0, len(words), 8):
            o.append('  ' + ' · '.join(words[i:i + 8]))
        o.append('')
        o.append('全量见 `_形近候选_全量.tsv`（筛 `依据=NONE`）。这些是**唯一需要外部资料**的部分：')
        o.append('外来词/专有名词/复合长词为主（kangaroo、helicopter、badminton、thanksgiving、supermarket）。')
        o.append('')
    else:
        o.append('| 词 | 中文 | 形近候选 |')
        o.append('|---|---|---|')
        for r in ex:
            o.append('| %s | %s | %s |' % (r[0], r[1], r[4]))
        o.append('')

o.append('## 3. 接下来怎么配（新口径）')
o.append('')
o.append('1. **逐词走，不挑词**：`_形近候选_全量.tsv` 里 7226 行，未覆盖的 %d 行逐个配，' % len(unm))
o.append('   不再问「这个值不值得配」，只问「这两个词长得像不像、会不会记混」。')
o.append('2. **同词干不配**（用户 2026-10-26 定）：派生也不配；`stems()` 交集、')
o.append('   `lcp ≥ max(6, 0.75×短词长)`、一者是另一者加后缀——三条任一命中就跳过。')
o.append('3. **中文必须回库校验**，不许自造；rows 用四元组，第三项是校验 key。')
o.append('4. **lev3 档（496 词）要逐条眼看**，不像的直接放弃，别硬凑。')
o.append('5. **NONE 档（434 词）走外部资料**（Merriam-Webster 等全量混淆词清单），')
o.append('   外部也找不到的就承认这个词没有易混词。')
o.append('6. 配完一批跑 `_gen_ext_js.py` 重编译 + 覆盖率脚本验收；')
o.append('   **同步 assets / 打包必须先问用户**（用户明令：没同意不许进 APP、不许打 APK）。')
o.append('')
o.append('## 4. 产物')
o.append('')
o.append('| 文件 | 内容 |')
o.append('|---|---|')
o.append('| `改进/_cf_pair_all.py` | 全量逐词配对脚本（7226 词 → 形近候选） |')
o.append('| `改进/_形近候选_全量.tsv` | 7226 行：词 / 中文 / 是否已覆盖 / 依据 / 形近候选 / 是否有已覆盖锚点 / 疑似同词干 |')
o.append('| `改进/_func_words.py` | 功能词黑名单（统一口径） |')
o.append('| `改进/_未覆盖词盘点.md` | **旧口径（已作废）**，只作历史参考 |')
o.append('')
o.append('**本轮只盘点，未写入 `拓展/04_易混词/` 任何组，未同步 assets、未打包。**')
o.append('')

io.open(ROOT + r'/改进/_形近配对_全量盘点.md', 'w', encoding='utf-8').write('\n'.join(o))
print('已写 改进/_形近配对_全量盘点.md，%d 行' % len(o))
