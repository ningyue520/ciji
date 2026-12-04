# -*- coding: utf-8 -*-
"""复合词拆分配对：剩余本地挖不到形近邻居的词，按「共享一个独立词素」找易混词。

用户 2026-10-26 拍板：本地没有就去搜索 / 找复合词拆分配对（aircraft/airplane 这类可以接受）。

判据：w 与 v 共享同一个「成分」S（前缀或后缀），且 S 本身是词库里的独立单词
（air / ground / port / ball / room / work / board / light ...），
两词的另一半也都是词库里的独立单词 —— 即两者都是真复合词，只是换了一个部件。
这类词学生确实容易看混（aircraft/airplane、background/battleground、homework/housework）。

同词干一律不算（沿用 allow_pair）。
输出 改进/_复合词候选.tsv + 控制台样例统计。
"""
import io, json, re, sys
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
from _func_words import FUNC
from _cf_pair_all import allow_pair, lev

MIN_PART = 3          # 成分最短长度
MAX_WORD = 18

# 粘着后缀（不是自由词素，共享它不算复合词：accountant/triumphant 的 -ant、
# agreeable/foreseeable 的 -able、automatically/totally 的 -ally 都是这类噪声）
SUFFIX_BAN = set("""able ible ally age ant ent ance ence ive ous ious ion tion ation sion ment ness
ful less ish ist ism ic ical ly y ate ize ise ity ty or er cy dom ure ard ese ine one oon our ous
""".split())

# 常见复合成分（3 字母，太短的靠这张表放行，避免 air/man 被漏）
SHORT_OK = set("""air way day man men sun ear eye arm art car bus top pop tip cap cup bag bar bat bed
box boy cab can cow dog dot fan fat fig fin fox gas gun hat hen hip hot ice jam jar jaw jet key
law leg lip log map mat net nut oil owl pan pen pet pig pin pot rat raw red rib rod row rub sad sea
sky son tea toe toy van war wax web wet win bee bow cot cut dam den dig due egg end fee fit fly gap
gum hay hut ink inn joy kit lap lid lot low mad mob mud nap oat paw peg pie pod pub rim rug saw sir
ski tab tag tan tax tin tub vet vow boy cup egg hat ice jar key law leg
""".split())


def load():
    raw = io.open(ROOT + r'/下方中文释义版/源码/词库数据.js', encoding='utf-8').read().strip()
    data = json.loads(raw[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
    core, cn_of, ph_of = set(), {}, {}
    for b in ('gk', 'cet4', 'cet6', 'ky'):
        for e in data.get(b, []):
            w = e['word'].strip().lower()
            core.add(w)
            if w not in cn_of:
                cn_of[w] = e.get('meaning', '') or e.get('cn', '') or ''
            if w not in ph_of:
                ph_of[w] = e.get('phonetic', '')
    allw = set(core)
    for k, v in data.items():
        if isinstance(v, list):
            for e in v:
                if isinstance(e, dict) and e.get('word'):
                    allw.add(e['word'].strip().lower())
    content = {w for w in core if w not in FUNC and w.isalpha()}
    return core, allw, content, cn_of, ph_of


def splits(w, vocab):
    """w 的所有 A+B 切分，A、B 都是库内独立词（长度>=MIN_PART）。返回 [(A,B)]。"""
    out = []
    for i in range(MIN_PART, len(w) - MIN_PART + 1):
        a, b = w[:i], w[i:]
        if a in vocab and b in vocab:
            out.append((a, b))
    return out


def main():
    core, allw, content, cn_of, ph_of = load()
    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))
    miss = sorted(w for w in content if w not in IX)

    # 成分 = 库内独立单词（长度 3~9）
    vocab = {w for w in allw if MIN_PART <= len(w) <= 9 and w.isalpha()}

    # w -> 它的复合切分
    sp = {}
    for w in sorted(content):
        sp[w] = splits(w, vocab)

    # 共享前缀 / 后缀成分索引
    bypre = defaultdict(list)
    bysuf = defaultdict(list)
    for w, ss in sp.items():
        for a, b in ss:
            bypre[a].append((w, b))
            bysuf[b].append((w, a))

    def ok_part(S, otherA, otherB, w, v):
        """共享成分 S 是否够格，另两半 otherA/otherB 是否够像。"""
        if S in SUFFIX_BAN:
            return False
        if len(S) >= 4:
            return True
        if S in SHORT_OK:
            # 3 字母成分：两半长度接近，且首字母相同或长度差<=1
            if abs(len(otherA) - len(otherB)) <= 2 and (otherA[0] == otherB[0] or abs(len(otherA) - len(otherB)) <= 1):
                return True
        return False

    rows = []
    for w in miss:
        hit, why = [], ''
        best = None
        for a, b in sp.get(w, ()):
            # 共享前缀 a（w = a+b），找 v = a+x
            for v, x in bypre.get(a, ()):
                if v == w or x == b:
                    continue
                if v not in content or not allow_pair(w, v):
                    continue
                if not ok_part(a, b, x, w, v):
                    continue
                score = (0 if v not in IX else 1, lev(w, v), v)
                if best is None or score < best[0]:
                    best = (score, v, 'comp-pre:' + a)
            # 共享后缀 b（w = a+b），找 v = y+b
            for v, y in bysuf.get(b, ()):
                if v == w or y == a:
                    continue
                if v not in content or not allow_pair(w, v):
                    continue
                if not ok_part(b, a, y, w, v):
                    continue
                score = (0 if v not in IX else 1, lev(w, v), v)
                if best is None or score < best[0]:
                    best = (score, v, 'comp-suf:' + b)
        if best:
            _, v, why = best
            # 取前 3 个同类邻居
            S = why.split(':')[1]
            mode = why.split(':')[0]
            nb = []
            for v2, x in (bypre.get(S, []) if mode == 'comp-pre' else bysuf.get(S, [])):
                if v2 == w or v2 not in content or not allow_pair(w, v2):
                    continue
                nb.append(v2)
            nb = sorted(set(nb), key=lambda z: (0 if z not in IX else 1, lev(w, z)))[:3]
            rows.append((w, cn_of.get(w, '')[:20], '0', 'compound', ' / '.join(nb),
                         'yes' if any(z in IX for z in nb) else 'no', S))
        else:
            rows.append((w, cn_of.get(w, '')[:20], '0', 'NONE', '', 'no', ''))

    with io.open(ROOT + r'/改进/_复合词候选.tsv', 'w', encoding='utf-8') as f:
        f.write('词\t中文\t已覆盖\t依据\t形近候选\t含已覆盖锚点\t共享成分\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')

    from collections import Counter
    c = Counter(r[3] for r in rows)
    print('剩余未覆盖 %d 词' % len(miss))
    print('其中能靠复合词拆分配上：%d' % c.get('compound', 0))
    print('仍然找不到：%d' % c.get('NONE', 0))
    print()
    print('=== 样例（前 30）===')
    for r in [r for r in rows if r[3] == 'compound'][:30]:
        print('  %-18s %-10s [%s] -> %s' % (r[0], r[1], r[6], r[4]))
    print()
    print('=== 仍然找不到（前 40）===')
    print('  ' + ' '.join(r[0] for r in rows if r[3] == 'NONE'[:40]))


if __name__ == '__main__':
    main()
