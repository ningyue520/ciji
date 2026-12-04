# -*- coding: utf-8 -*-
"""按新口径批量补易混词组：7226 词逐个配，不挑词、不分档。

数据源：改进/_形近候选_全量.tsv（_cf_pair_all.py 产出，未覆盖且本地有候选的行）
组内容：
  - 中文：词库首义项第一段（回库校验，process 第五道闸保证）
  - 关键区别：词性 + 首义项全文
  - 例句：WN_EG 里该词的真实例句（已带 **加粗**），绝不自造
  - 辨异点/助记：按形近类型 + 差异字母自动生成
闸门：_mk_cf_b1.process() 五道闸（中文回库、≥2 在库、≥1 未覆盖、子集跳过、超集不插）
用法: python _mk_cf_all.py [--letter A] [--apply]
"""
import re, json, io, os, sys
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
import _mk_cf_b1 as B
from _cf_pair_all import same_stem  # 同词干（含派生）一律不配

WB = ROOT + r'/下方中文释义版/源码/词库数据.js'
EGJS = ROOT + r'/下方中文释义版/源码/wordnote_eg.js'


def lev(a, b):
    if abs(len(a) - len(b)) > 3:
        return 4
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


NEAR_LIMIT = {'lev1': 1, 'ana': 0, 'lev2': 2, 'lev3': 3, 'phon': 99}


def near(a, b, lim):
    if ''.join(sorted(a)) == ''.join(sorted(b)):
        return True
    return lev(a, b) <= lim


def lcp(a, b):
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def lcs(a, b):
    return lcp(a[::-1], b[::-1])


def load_all():
    raw = io.open(WB, encoding='utf-8').read()
    books = json.loads(re.search(r'window\.WORD_BOOKS\s*=\s*(\{.*\})\s*;?\s*$', raw, re.S).group(1))
    lib, first = {}, {}
    for tag, entries in books.items():
        for e in entries:
            w = e['word'].strip().lower()
            texts = [m.get('text', '') for m in e.get('meanings', [])]
            if w not in lib:
                lib[w] = B.norm(' '.join(texts))
            if w not in first:
                # 取第一个 norm 后非空的义项（有的词条首义是纯符号）
                pos, seg, rest = '', '', ''
                for t in texts:
                    m = re.match(r'^\s*([a-z]+\.?)?\s*(.*)$', t or '')
                    p = (m.group(1) or '').strip()
                    r = (m.group(2) or '').strip()
                    parts = [x.strip() for x in re.split(r'[；;，,]', r) if x.strip()]
                    s = next((x for x in parts if B.norm(x)), '')
                    if s:
                        pos, seg, rest = p, s, r
                        break
                first[w] = (pos, seg, rest)
    return lib, first


def load_eg():
    raw = io.open(EGJS, encoding='utf-8').read()
    EG = json.loads(re.search(r'const WN_EG=(\{.*\})\s*;\s*$', raw, re.S).group(1))
    out, pos = {}, {}
    for w, senses in EG.items():
        k = w.lower()
        if senses and senses[0][0] and k not in pos:
            pos[k] = senses[0][0]
        lst = []
        for s in senses:
            for item in s[3]:
                if item and item[0] and item[0] not in lst:
                    lst.append(item[0])
        if lst:
            out[k] = lst[:3]
    return out, pos


def diff_tip(a, b):
    p, s = lcp(a, b), lcs(a, b)
    da = a[p:len(a) - s]
    db = b[p:len(b) - s]
    pre = a[:p]
    suf = a[len(a) - s:] if s else ''
    if not da and not db:
        return '两词拼写几乎一致，靠词性/搭配区分。'
    tip = '两词共同部分是「%s…%s」，差异只在「%s」与「%s」。' % (pre, suf, da or '-', db or '-')
    return tip


TYP = {'lev1': '形', 'ana': '序', 'lev2': '形', 'phon': '音', 'lev3': '形'}
NOTE = {
    'lev1': '只差一个字母，拼写极近，读或写时容易看成另一个词。',
    'ana': '字母完全相同、只是顺序不同（异序词），最容易一眼认错。',
    'lev2': '拼写只差一两个字母（同开头或同结尾），认读时容易看错。',
    'lev3': '拼写相近，共享较长的前缀或后缀，容易看混。',
    'phon': '读音相同或极近，靠拼写和意思区分。',
}


def build_groups():
    lib, first = load_all()
    EG, EGPOS = load_eg()
    lines = [l.rstrip('\n').split('\t') for l in
             io.open(ROOT + r'/改进/_形近候选_全量.tsv', encoding='utf-8')][1:]
    G, no_eg, no_cn = [], [], []
    for r in lines:
        w, cn, cov, why, cands, anch, flag = (r + [''] * 7)[:7]
        if cov != '0' or why == 'NONE':
            continue
        cl = [x.strip() for x in cands.split(' / ') if x.strip()]
        if not cl:
            continue
        lim = NEAR_LIMIT.get(why, 2)
        members = [w]
        for v in cl:
            if len(members) >= 3:
                break
            if same_stem(w, v):
                continue
            if all(near(v, m, lim) and not same_stem(v, m) for m in members):
                members.append(v)
        if len(members) < 2:
            continue
        rows, egs, ok = [], [], True
        for m in members:
            pos, seg, rest = first.get(m, ('', '', ''))
            if not seg:
                ok = False
                no_cn.append(m)
                break
            prow = EGPOS.get(m, pos)
            rows.append((m, seg, seg, ('%s %s' % (prow, seg)).strip()))
            lst = EG.get(m, [])
            if lst:
                egs.append(lst[0])
        if not ok:
            continue
        # 每组至少 2 句含加粗的例句（_val_final 的硬要求）：不够就从成员的第二句补
        if len(egs) < 2:
            for m in members:
                for s in EG.get(m, [])[1:]:
                    if s not in egs:
                        egs.append(s)
                    if len(egs) >= 2:
                        break
                if len(egs) >= 2:
                    break
        if len(egs) < 2:
            no_eg.append('/'.join(members))
            continue
        cnt = '；'.join('%s %s' % (m, first.get(m, ('', '', ''))[1]) for m in members)
        base = NOTE.get(why, '拼写或读音相近，注意区分。')
        if len(members) >= 3:
            base = base.replace('两词', '这几个词')
        G.append(dict(
            type=TYP.get(why, '形'),
            rows=rows,
            note=base + '　' + cnt + '。',
            tip=diff_tip(members[0], members[1]) if len(members) > 1 else '',
            egs=egs,
            src='词库例句 + AI整理（%s）' % why,
        ))
    print('构造候选组 %d 组；缺中文跳过 %d；无例句跳过 %d' % (len(G), len(no_cn), len(no_eg)))
    if no_eg[:10]:
        print('  无例句示例:', ' | '.join(no_eg[:10]))
    return lib, G


def main():
    letter = None
    if '--letter' in sys.argv:
        letter = sys.argv[sys.argv.index('--letter') + 1].lower()
    apply = '--apply' in sys.argv

    lib, G = build_groups()
    B.load_lib = lambda: lib          # 全库口径（超纲词也算在库）

    byletter = defaultdict(list)
    for g in G:
        byletter[g['rows'][0][0][0].lower()].append(g)
    letters = [letter] if letter else sorted(byletter)
    print('待处理字母:', ' '.join(letters))

    covered0, sigs = B.load_cf()
    sigs = list(sigs)
    B.load_cf = lambda: (covered0, sigs)

    tot_kept = tot_skip = 0
    skip_reasons = defaultdict(int)
    import contextlib
    for L in letters:
        sub = byletter.get(L, [])
        if not sub:
            continue
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            kept = B.process(sub, apply=apply)
        out = buf.getvalue()
        for line in out.splitlines():
            if '[标记/跳过]' in line:
                tot_skip += 1
                skip_reasons[line.split('->')[-1].strip()[:28]] += 1
        tot_kept += len(kept)
        for g, words, sig in kept:
            sigs.append(sig)
        # 打印摘要，不刷屏
        head = [l for l in out.splitlines() if l.startswith('保留')]
        print('%s: %s' % (L.upper(), head[0] if head else ''))
        if apply:
            wl = [l for l in out.splitlines() if l.strip().startswith('[写入]')]
            if wl:
                print('   写入 %d 组，例：%s' % (len(wl), wl[0].strip()[:70]))

    print('\n合计 保留 %d 组 / 跳过 %d 组' % (tot_kept, tot_skip))
    for k, v in sorted(skip_reasons.items(), key=lambda x: -x[1])[:8]:
        print('  跳过原因: %-30s %d' % (k, v))
    if not apply:
        print('\n（DRY RUN，未写入。加 --apply 落盘）')


if __name__ == '__main__':
    main()
