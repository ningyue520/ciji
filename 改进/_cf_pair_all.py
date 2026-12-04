# -*- coding: utf-8 -*-
"""全量口径形近配对：7226 个内容词逐个找「长得像、容易记混」的邻居。

用户 2026-10-25 纠偏后的口径：
  * 不按性价比分档、不挑词——每个词都要看能不能找到形近词；
  * 同词干里「派生」算易混词（abdomen/abdominal、accommodate/accommodation），
    「纯屈折」不算（abandon/abandoned、book/books，那是词形变化，词形家族已有）；
  * 本地尽量放宽挖（lev<=3 / 音近 / 同首同尾），挖不到的留给外部资料。

搜索梯度（先命中先停）：lev==1 → 异序 → lev<=2(同首或同末两字母) → 音近 → lev<=3(长词)
输出：改进/_形近候选_全量.tsv（每词一行，含依据）；控制台统计。
"""
import io, json, re
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
AL = 'abcdefghijklmnopqrstuvwxyz'
sys_path = ROOT + r'/改进'
import sys
sys.path.insert(0, sys_path)
from _func_words import FUNC

# 纯屈折后缀（不算易混词）
INFLECT = ['s', 'es', 'ed', 'ing', 'er', 'est', 'en', 'd', "'s"]
# 派生后缀（算易混词）
DERIVED = ['tion', 'ation', 'sion', 'ment', 'ity', 'ive', 'able', 'ible', 'al', 'ial', 'ical',
           'ous', 'ious', 'ly', 'ic', 'ist', 'ism', 'ness', 'ance', 'ence', 'ant', 'ent',
           'ary', 'ory', 'ize', 'ise', 'ate', 'ion', 'or', 'age', 'cy', 'ty', 'dom',
           'hood', 'ship', 'ful', 'less', 'ish', 'y', 'ure', 'ance']


def lev(a, b):
    d = abs(len(a) - len(b))
    if d > 3:
        return 4
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def inflect_of(w):
    """w 的所有纯屈折形式（含双写、去 e）。"""
    out = set()
    for suf in INFLECT:
        base = w
        stem = base[:-1] if base.endswith('e') and suf in ('s', 'ed', 'ing', 'er', 'est') else base
        out.add(base + suf)
        if stem != base:
            out.add(stem + suf)
        if len(base) >= 2 and base[-1] not in 'aeiou' and base[-2] not in 'aeiou' and base[-1] == base[-2]:
            pass
        # 双写末辅音 + ed/ing/er/est
        if len(base) >= 2 and base[-1] not in 'aeiouwxy' and base[-2] in 'aeiou' and suf in ('ed', 'ing', 'er', 'est'):
            out.add(base + base[-1] + suf)
        # y -> i + es/ed
        if base.endswith('y') and base[-2] not in 'aeiou' and suf in ('es', 'ed', 'er', 'est'):
            out.add(base[:-1] + 'i' + suf)
    return out


def derived_of(w):
    out = set()
    for suf in DERIVED:
        base = w[:-1] if w.endswith('e') and suf[0] in 'aeiouy' else w
        out.add(base + suf)
    return out


def stems(w):
    """词的词干候选集：剥屈折/派生后缀并做去 e、双写还原。"""
    out = {w}
    for suf in sorted(set(INFLECT + DERIVED), key=len, reverse=True):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            b = w[:-len(suf)]
            out.add(b)
            out.add(b + 'e')          # accommodate + -ion 类
            if len(b) >= 2 and b[-1] == b[-2]:
                out.add(b[:-1])       # 双写还原
            if b.endswith('i'):
                out.add(b[:-1] + 'y')
    return out


def same_stem(w, v):
    """同词干判定（用户 2026-10-26 口径：派生也不算易混词，一律排除）。
    三条判据任一命中即同词干：词干集合相交 / lcp 很长 / 一者是另一者加后缀。"""
    if w == v:
        return True
    if stems(w) & stems(v):
        return True
    a, b = (w, v) if len(w) < len(v) else (v, w)
    if b.startswith(a) or a.startswith(b):
        rest = b[len(a):] if b.startswith(a) else a[len(b):]
        if rest in set(INFLECT + DERIVED) or any(rest.endswith(s) for s in DERIVED + INFLECT):
            return True
    # 0.75 是刻意调严的：principal/principle(lcp=6/9) 要留，accommodation/accommodating 要排
    if lcp(w, v) >= max(6, 0.75 * min(len(w), len(v))):
        return True
    return False


def allow_pair(w, v):
    """是否允许配成形近对：同词干（派生/屈折）一律不算。"""
    return not same_stem(w, v)


def lev1_variants(w):
    L = len(w)
    out = set()
    for i in range(L):
        out.add(w[:i] + w[i + 1:])
        for c in AL:
            if c != w[i]:
                out.add(w[:i] + c + w[i + 1:])
    for i in range(L + 1):
        for c in AL:
            out.add(w[:i] + c + w[i:])
    return out


def phnorm(p):
    return re.sub(r'[ˈˌ/ˌː. ]', '', (p or '')).lower()


def main():
    raw = io.open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read().strip()
    data = json.loads(raw[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
    core, allw, cn_of, ph_of = set(), set(), {}, {}
    for tag, entries in data.items():
        for e in entries:
            w = e['word'].strip().lower()
            if not w.isalpha():
                continue
            allw.add(w)
            if tag in ('gk', 'cet4', 'cet6', 'ky'):
                core.add(w)
                ms = [m.get('text', '') for m in e.get('meanings', [])]
                c = re.split(r'[,;；]', ms[0])[0].strip() if ms and ms[0] else ''
                if w not in cn_of or not cn_of[w]:
                    cn_of[w] = c
                if w not in ph_of or not ph_of[w]:
                    ph_of[w] = e.get('phonetic', '')
    content = {w for w in core if w not in FUNC}

    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))
    covered = {w for w in content if w in IX}

    # 索引
    ana = defaultdict(list)
    ph = defaultdict(list)
    byfirst = defaultdict(list)
    bytail = defaultdict(list)
    for w in allw:
        if len(w) < 3 or w in FUNC:
            continue
        ana[''.join(sorted(w))].append(w)
        p = phnorm(ph_of.get(w, ''))
        if p:
            ph[p].append(w)
        byfirst[w[0]].append(w)
        bytail[w[-2:]].append(w)

    bypref = defaultdict(list)
    for w in allw:
        if len(w) >= 3 and w not in FUNC:
            bypref[w[:5]].append(w)

    def cands(w, maxlen):
        out = set()
        for v in byfirst.get(w[0], ()):
            if abs(len(v) - len(w)) <= maxlen:
                out.add(v)
        for v in bytail.get(w[-2:], ()):
            if abs(len(v) - len(w)) <= maxlen:
                out.add(v)
        # 同词干派生（长度差大也要）：achievement/achieve、accommodation/accommodate
        for v in bypref.get(w[:5], ()):
            if v != w and lcp(w, v) >= max(5, 0.6 * min(len(w), len(v))):
                out.add(v)
        out.discard(w)
        return out

    rows = []
    stat = defaultdict(int)
    for w in sorted(content):
        cov = w in covered
        hit = []
        why = ''
        # 1) lev==1
        t1 = [v for v in lev1_variants(w) if v in allw and v != w and len(v) >= 3
              and v not in FUNC and allow_pair(w, v)]
        if t1:
            why = 'lev1'
            hit = sorted(t1, key=lambda v: (0 if v in covered else 1, abs(len(v) - len(w)), v))[:3]
        # 2) 异序
        if not hit:
            t2 = [v for v in ana.get(''.join(sorted(w)), []) if v != w and v not in FUNC
                  and allow_pair(w, v)]
            if t2:
                why = 'ana'
                hit = sorted(t2, key=lambda v: (0 if v in covered else 1, v))[:3]
        # 3) lev<=2 同首/同尾
        if not hit:
            t3 = []
            for v in cands(w, 2):
                if v in FUNC or not allow_pair(w, v):
                    continue
                if v[0] != w[0] and v[-2:] != w[-2:]:
                    continue
                if lev(w, v) <= 2:
                    t3.append(v)
            if t3:
                why = 'lev2'
                hit = sorted(t3, key=lambda v: (0 if v in covered else 1, lev(w, v), v))[:3]
        # 4) 音近
        if not hit:
            p = phnorm(ph_of.get(w, ''))
            t5 = [v for v in ph.get(p, []) if v != w and v not in FUNC and allow_pair(w, v)] if p else []
            if t5:
                why = 'phon'
                hit = sorted(t5, key=lambda v: (0 if v in covered else 1, v))[:3]
        # 6) lev<=3 放宽（要求共享前缀或后缀 >=4，否则是噪声）
        if not hit:
            t6 = []
            for v in cands(w, 3):
                if v in FUNC or not allow_pair(w, v):
                    continue
                if abs(len(w) - len(v)) > 2:
                    continue
                if lcp(w, v) >= 4 or (len(w) >= 7 and len(v) >= 7
                                      and lcp(w[::-1], v[::-1]) >= 5):
                    if lev(w, v) <= 3:
                        t6.append(v)
            if t6:
                why = 'lev3'
                hit = sorted(t6, key=lambda v: (0 if v in covered else 1, lev(w, v), v))[:3]
        if not hit:
            why = 'NONE'
        stat[(('已覆盖' if cov else '未覆盖'), why)] += 1
        # 疑似同词干标记（规则判不准，如 abdomen/abdominal，留给人工看）
        flag = ''
        for v in hit:
            if lcp(w, v) >= 0.85 * min(len(w), len(v)) and abs(len(w) - len(v)) <= 2:
                flag = 'stem?'
                break
        rows.append((w, cn_of.get(w, ''), '1' if cov else '0', why, ' / '.join(hit),
                     'yes' if any(v in covered for v in hit) else 'no', flag))

    with io.open(ROOT + r'/改进/_形近候选_全量.tsv', 'w', encoding='utf-8') as f:
        f.write('词\t中文\t已覆盖\t依据\t形近候选\t含已覆盖锚点\t疑似同词干\n')
        for r in rows:
            f.write('%s\n' % '\t'.join(r))

    print('=== 全量 %d 词（内容词口径）===' % len(rows))
    unm = [r for r in rows if r[2] == '0']
    print('已覆盖 %d / 未覆盖 %d' % (len(rows) - len(unm), len(unm)))
    print('\n未覆盖 %d 词的形近依据分布：' % len(unm))
    d = defaultdict(int)
    for r in unm:
        d[r[3]] += 1
    names = {'lev1': '只差一个字母', 'ana': '异序词（字母重排）', 'lev2': 'lev≤2 同首/同尾',
             'phon': '音近（音标归一相同）',
             'lev3': 'lev≤3 放宽（共享前/后缀≥4）', 'NONE': '本地找不到'}
    for k in ['lev1', 'ana', 'lev2', 'phon', 'lev3', 'NONE']:
        print('  %-6s %-22s %5d  (%.1f%%)' % (k, names[k], d[k], 100.0 * d[k] / len(unm)))
    have = len(unm) - d['NONE']
    print('\n未覆盖中本地能找到形近邻居的：%d / %d（%.1f%%）' % (have, len(unm), 100.0 * have / len(unm)))
    print('放开后仍找不到、需外部资料的：%d 词' % d['NONE'])
    print('全部 7226 词里找不到的共：%d' % sum(1 for r in rows if r[3] == 'NONE'))
    withcov = sum(1 for r in unm if r[5] == 'yes' and r[3] != 'NONE')
    print('未覆盖且有已覆盖锚点可搭档的：%d' % withcov)


if __name__ == '__main__':
    main()
