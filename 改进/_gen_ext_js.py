# -*- coding: utf-8 -*-
"""把《拓展/》+《增加的/》的素材 md 编译成 App 详情页可读的 JS。

2026-11-08 合并《增加的/》：那批 11,448 个词本来就在 App 词库里，只是详情页空白。
三类（02 例句 / 01 短语 / 04 易混词）格式与现有分片逐字一致，直接当**第二个源目录**读，
不拷贝、不改名、不覆盖现有分片 —— 也避开了「part1/A_1.md」与「拓展/02_例句/A_1.md」
同名会覆盖的坑。两批词集合零重叠，是纯追加。
03 近义词格式不同（要另写解析器）且占位多，用户拍板暂不接入，本脚本不读它。
想只编老数据做对照： WN_EXT2=0 python 改进/_gen_ext_js.py

产出（写到 下方中文释义版/源码/）：
  wordnote_eg.js   WN_EG   例句  { 词: [[pos, 释义, level, [[en,zh,源],…]], …] }
  wordnote_ph.js   WN_PH   短语  { 词: [[短语, 类型, 中文, 例证, 译文, 源], …] }
  wordnote_cf.js   WN_CF   易混词 { 组号: [标题, 类型, [[词,中文,区别],…], 辨异点, 助记, [例句], 来源] }
                   WN_CF_IX 词 → [组号,…]

设计取舍：
- 用**数组**而不是对象：每条能省掉 {"en":…,"zh":…} 这些键名，实测体积差 35%。
- 短语 / 例句 / 近义词三类数据各自独立成文件，App 端**点开详情时才懒加载**，
  卡片页冷启动不受影响。
- md 是唯一真相源，本脚本只读不写；改内容请改 拓展/ 下的 md 再重跑。

用法： python 改进/_gen_ext_js.py
"""
import os, re, io, json, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT  = os.path.join(ROOT, '拓展')
EXT2 = os.path.join(ROOT, '增加的')          # 2026-11-08 起：给已有词补详情页
USE_EXT2 = os.environ.get('WN_EXT2', '1') != '0'   # 设 0 可只编老数据做对照
EXT2_PARTS = ('01_短语', '02_例句', '04_易混词')   # 03 近义词暂不接入
SRC  = os.path.join(ROOT, '下方中文释义版', '源码')

H2     = re.compile(r'^## (\S+?)(?:\u3000(.*))?$')      # ## action　/'ækʃәn'　[高考…] / 也有只写 ## back
SENSE  = re.compile(r'^\*\*义 (\d+)\*\*\u3000(.*?)〔(high|mid|low)〕\s*$')
POS    = re.compile(r'^([a-zA-Z]+\.(?:/[a-zA-Z]+\.)*)\s*(.*)$')
EN     = re.compile(r'^- EN: (.*)$')
ZH     = re.compile(r'^- ZH: (.*)$')
SRC_L  = re.compile(r'^- 源: (.*)$')
ROW    = re.compile(r'^\| (.*) \|$')
CF_H   = re.compile(r'^## 组 (\S+)\u3000(.+?)\u3000〔(.+?)〕$')


def read_md(folder):
    """按文件名顺序读，跳过 说明.md / README 这类非词条文件。

    现有《拓展/》分片在前、《增加的/》分片在后 —— 两批词集合零重叠，
    顺序只影响同一词下义项的先后，不会互相覆盖。
    《增加的/》分片放在 part1/part2/part3 三个子目录里，必须显式下探一级；
    旧实现只 glob 顶层 *.md，读不到它们，这是合并要改的唯一一处输入逻辑。
    """
    files = sorted(glob.glob(os.path.join(EXT, folder, '*.md')))
    if USE_EXT2 and folder in EXT2_PARTS:
        d2 = os.path.join(EXT2, folder)
        if os.path.isdir(d2):
            files += sorted(glob.glob(os.path.join(d2, 'part*', '*.md')))
    out = []
    for f in files:
        base = os.path.basename(f)
        if base in ('说明.md', 'README.md') or base.startswith('_'):
            continue
        out.append((f, io.open(f, encoding='utf-8').read().splitlines()))
    return out


# ---------------- 例句 ----------------
def build_eg():
    data, n_sense, n_ex = {}, 0, 0
    for f, lines in read_md('02_例句'):
        word = None
        cur = None          # 当前义项 [pos, def, level, ex[]]
        pend = {}           # 待组装的 EN/ZH/源
        def flush():
            nonlocal n_ex
            if cur and pend.get('en'):
                cur[3].append([pend['en'], pend.get('zh', ''), pend.get('src', '')])
                n_ex += 1
            pend.clear()
        for l in lines:
            l = l.rstrip()
            m = H2.match(l)
            if m:
                flush()
                word = m.group(1).strip().lower()
                continue
            if not word:
                continue
            m = SENSE.match(l)
            if m:
                flush()
                rest, level = m.group(2), m.group(3)
                pm = POS.match(rest)
                pos, defi = (pm.group(1), pm.group(2)) if pm else ('', rest)
                cur = [pos, defi.strip(), level, []]
                data.setdefault(word, []).append(cur)
                n_sense += 1
                continue
            if l.startswith('- EN:'):
                flush()
                pend['en'] = EN.match(l).group(1).strip()
            elif l.startswith('- ZH:'):
                pend['zh'] = ZH.match(l).group(1).strip()
            elif l.startswith('- 源:'):
                pend['src'] = SRC_L.match(l).group(1).strip()
        flush()
    return data, n_sense, n_ex


# ---------------- 短语例句里高亮短语本身 ----------------
# 用户 2026-10-25：「短语的例句里，短语本身也应该像单词那样高亮」。
# 例：take action 的例句 "The city took action to cut traffic." 要标出 **took action**。
# 难点是时态/单复数变形（take→took、carry→carried），所以借 _gen_inflect 的
# 不规则表 + 规则变形反查；匹配不到就原样返回，绝不瞎标。
_INFLECT = None
def _inflect_tables():
    global _INFLECT
    if _INFLECT is not None:
        return _INFLECT
    import importlib.util as ilu
    spec = ilu.spec_from_file_location('_gi', os.path.join(ROOT, '改进', '_gen_inflect.py'))
    m = ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    irr = {}
    for base, pair in m.IRREG_VERBS.items():
        for t in re.split(r'[/,]', '/'.join(pair)):
            t = t.strip()
            if t:
                irr.setdefault(base.lower(), set()).add(t.lower())
    for base, pl in m.IRREG_PLURALS.items():
        irr.setdefault(base.lower(), set()).add(pl.lower())
    _INFLECT = irr
    return irr


def word_forms(w):
    """一个词所有可能的屈折形式（小写）"""
    low = w.lower()
    out = {low}
    out |= _inflect_tables().get(low, set())
    out |= {low + x for x in ('s', 'es', 'ed', 'ing', 'd', 'ies', 'ied')}
    if low.endswith('e'):
        out |= {low[:-1] + 'ed', low[:-1] + 'ing'}
    if len(low) > 1 and low.endswith('y') and low[-2] not in 'aeiou':
        out |= {low[:-1] + 'ies', low[:-1] + 'ied'}
    if len(low) >= 3 and low[-1] not in 'aeiou' and low[-2] in 'aeiou' and low[-3] not in 'aeiou':
        out |= {low + low[-1] + 'ed', low + low[-1] + 'ing'}
    return out


# 短语里的占位符不当实词（take sb's place / a bit of sth）
_PLACEHOLDER = {'sb', 'sth', 'sbs', 'sths', 'one', 'oneself', 'somebody', 'something'}


def hl_phrase(eg, phrase):
    """把例句里的短语（含变形）用 ** 包住。匹配不上返回原文。"""
    eg = eg or ''
    core = re.sub(r'\*\*', '', phrase or '').strip()
    if not eg or not core:
        return eg
    if '**' in eg:
        # 例句里已经有单词高亮标记 —— 去掉它，改成高亮整个短语；
        # 短语匹配不上就保留原来的（宁可只标单词，也不能一个都不标）
        pure = re.sub(r'\*\*', '', eg)
    else:
        pure = eg
    pwords = [x for x in re.split(r"[\s/]+", core) if x and x.lower() not in _PLACEHOLDER]
    if not pwords:
        return eg
    toks = [(m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z'\-]*", pure)]
    if len(toks) < len(pwords):
        return eg
    forms = [word_forms(w) for w in pwords]
    n = len(pwords)
    marked = [False] * len(toks)
    for i in range(len(toks) - n + 1):
        if all(pure[toks[i + k][0]:toks[i + k][1]].lower() in forms[k] for k in range(n)):
            for k in range(n):
                marked[i + k] = True
    if not any(marked):
        return eg
    out, pos, k = [], 0, 0
    while k < len(toks):
        if not marked[k]:
            k += 1
            continue
        start, end = toks[k]
        j = k + 1
        # 相邻两个词之间只允许 1 个空格/连字符，中间插了别的词就断开
        while j < len(toks) and marked[j] and toks[j][0] - end <= 2:
            end = toks[j][1]
            j += 1
        out.append(pure[pos:start])
        out.append('**' + pure[start:end] + '**')
        pos = end
        k = j
    out.append(pure[pos:])
    return ''.join(out)


# ---------------- 短语 ----------------
def build_ph():
    data, n = {}, 0
    for f, lines in read_md('01_短语'):
        word = None
        for l in lines:
            l = l.rstrip()
            m = H2.match(l)
            if m:
                word = m.group(1).strip().lower()
                continue
            if not word:
                continue
            m = ROW.match(l)
            if not m:
                continue
            cells = [c.strip() for c in m.group(1).split('|')]
            if len(cells) < 6 or cells[0] in ('短语',) or set(cells[0]) <= set('-: '):
                continue
            row = cells[:6]
            # 例句（第 4 列）里把短语本身标出来，前端 mdHl 会渲染成 <b class="hl">
            if len(row) >= 4:
                row[3] = hl_phrase(row[3], row[0])
            data.setdefault(word, []).append(row)
            n += 1
    return data, n


# ---------------- 易混词 ----------------
def build_cf():
    """易混词组：{key: [标题, 类型, 行, 辨异点, 助记, 例句, 来源]} + 词索引。

    ⚠ 2026-10-25 用户报「有易混词的会重复显示三四遍」。查下来不是渲染问题，
      是《04_易混词》按字母拆成 142 个分片时，同一组被反复存进了多个分片：
        · 内容逐字相同的 91 组（fool/full/fell/feel 在 F_3/F_4/F_5 各一份）
        · 同标题但第三列措辞不同的 103 组（同一组被重写过一遍）
        · 词集是另一组真子集的 30+ 组（effective/efficient/effect 与
          effective/efficient/effect/effort 这种）
      所以这里做两轮：先收集全部组，再按「词集合」去重 —— 词多的优先保留，
      后来者只要和已保留的任一组词集相同、或是它的子集，就丢弃。
    """
    raw = []          # (key, 标题, 类型, 行, 辨异点, 助记, 例句, 来源)
    for f, lines in read_md('04_易混词'):
        prefix = os.path.splitext(os.path.basename(f))[0]   # A_1
        is_ext2 = f.startswith(EXT2 + os.sep)
        if is_ext2:
            # 新增分片在 partN/ 下：给组号加来源前缀，杜绝跨 part 同名撞组号。
            # 现有分片的组号一个字都不变（A_1#… 原样保留）。
            prefix = os.path.basename(os.path.dirname(f)) + '_' + prefix
        gid, cur, rows = None, None, []
        note = tip = srcline = ''
        egs = []
        in_eg = False
        def flush():
            if not gid:
                return
            raw.append([prefix + '#' + gid, cur[0], cur[1], rows[:],
                        note, tip, egs[:], srcline, is_ext2])
        for l in lines:
            l = l.rstrip()
            m = CF_H.match(l)
            if m:
                flush()
                gid = m.group(1)
                cur = [m.group(2).strip(), m.group(3).strip()]
                rows, note, tip, srcline, egs = [], '', '', '', []
                in_eg = False
                continue
            if not gid:
                continue
            if l.startswith('**辨异点**'):
                note = l.split('：', 1)[-1].strip(); in_eg = False
            elif l.startswith('**助记**'):
                tip = l.split('：', 1)[-1].strip(); in_eg = False
            elif l.startswith('**最小辨析例句**'):
                in_eg = True
            elif l.startswith('**来源**'):
                srcline = l.split('：', 1)[-1].strip(); in_eg = False
            elif in_eg and l.startswith('- '):
                egs.append(l[2:].strip())
            elif l.startswith('|'):
                m = ROW.match(l)
                if not m:
                    continue
                cells = [c.strip() for c in m.group(1).split('|')]
                if len(cells) < 3 or cells[0] == '词' or set(cells[0]) <= set('-: '):
                    continue
                w = cells[0].replace('**', '').strip()
                if w:
                    rows.append([w, cells[1], cells[2]])
        flush()

    n_raw = len(raw)
    # 词多的优先：effective/efficient/effect/effort 会先于 3 词版被保留。
    # 2026-11-08 合并《增加的/》后加了一个前提：**老数据先于新增数据**。
    # 新增易混组是脚本派生、词数往往更多，只按词数排会把人工写的老组判成「子集」丢掉
    # （实测会丢 128 组，WN_CF_IX 里 813 个老键被改），详情页质量反而下降。
    # 老数据内部仍是 -len(rows) 降序，所以 WN_EXT2=0 的产物逐字节不变。
    raw.sort(key=lambda r: (r[8], -len(r[3])))
    groups, ix, n = {}, {}, 0
    seen = []          # 已保留组的词集
    dup = 0
    for key, title, kind, rows, note, tip, egs, srcline, _is_ext2 in raw:
        sig = frozenset(w.lower() for w, _, _ in rows)
        if not sig:
            continue
        # 和已保留的任一组同集 / 是它的子集 → 信息不会更多，直接丢
        if any(sig <= s for s in seen):
            dup += 1
            continue
        if key in groups:
            dup += 1
            continue
        seen.append(sig)
        groups[key] = [title, kind, rows, note, tip, egs, srcline]
        for w, _, _ in rows:
            arr = ix.setdefault(w.lower(), [])
            if key not in arr:
                arr.append(key)
        n += 1
    if dup:
        print('  ⚠ 易混词去掉重复 %d 组（%d → %d，分片拆分时同组被存了多份）'
              % (dup, n_raw, n))
    return groups, ix, n


def dump(name, decls):
    """写成一个 JS 文件；decls 是 [(变量名, 变量值)]"""
    body = ''.join('const %s=%s;\n' % (k, json.dumps(v, ensure_ascii=False, separators=(',', ':')))
                   for k, v in decls)
    p = os.path.join(SRC, name)
    io.open(p, 'w', encoding='utf-8').write(body)
    print('  ✓ %-18s %8d 字节' % (name, os.path.getsize(p)))


def main():
    print('解析 拓展/ …')
    eg, n_s, n_e = build_eg()
    print('  例句: %d 词 / %d 义项 / %d 句' % (len(eg), n_s, n_e))
    ph, n_p = build_ph()
    print('  短语: %d 词 / %d 条' % (len(ph), n_p))
    cf, ix, n_c = build_cf()
    print('  易混: %d 组 / 索引 %d 词' % (n_c, len(ix)))
    print('生成 JS …')
    dump('wordnote_eg.js', [('WN_EG', eg)])
    dump('wordnote_ph.js', [('WN_PH', ph)])
    dump('wordnote_cf.js', [('WN_CF', cf), ('WN_CF_IX', ix)])
    return 0


if __name__ == '__main__':
    sys.exit(main())
