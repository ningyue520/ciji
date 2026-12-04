# -*- coding: utf-8 -*-
"""最后一轮建组并落盘：放宽本地挖掘（_放宽候选.tsv）+ 外部资料（_外部配对候选.tsv）。

人工把关：_cf_blacklist.txt 里的词不建组（判定为「只是碰巧共享字母」）。
内容规则同前：中文取词库首个非空义项（回库校验）；例句取 WN_EG 真实例句，
每组 >=2 句含加粗，绝不自造；来源写明依据，便于日后按依据整批筛。
"""
import io, sys, json, re
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
import _mk_cf_b1 as B
import _mk_cf_all as M
from _cf_pair_all import allow_pair, lev

TSVS = [ROOT + r'/改进/_放宽候选.tsv', ROOT + r'/改进/_外部配对候选.tsv',
        ROOT + r'/改进/_词族候选.tsv']
BLACK = {l.strip().lower() for l in io.open(ROOT + r'/改进/_cf_blacklist.txt', encoding='utf-8')
         if l.strip() and not l.startswith('#')}
# 长部件档只做白名单词（其余是同粘着后缀家族，不配）
AFFIX_OK = {l.strip().lower() for l in io.open(ROOT + r'/改进/_cf_affix_ok.txt', encoding='utf-8')
            if l.strip() and not l.startswith('#')}

NOTE = {
    'last2': '拼写只差一两个字母，认读或拼写时容易写成另一个词。',
    'last3': '拼写相近（只差两三个字母、共享较长片段），长词容易看混。',
    'ext': '外部易混词资料里成对的词，拼写或读音接近，历来就容易记混。',
    'affix': '两词共享同一个较长的部件（词根或复合词的前件/后件），只看半边容易认错。',
}
TYP = {'last2': '形', 'last3': '形', 'ext': '形', 'affix': '形'}


def build_groups():
    lib, first = M.load_all()
    EG, EGPOS = M.load_eg()
    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))

    rows_all = []
    for p in TSVS:
        for l in io.open(p, encoding='utf-8').read().splitlines()[1:]:
            r = l.split('\t')
            if len(r) >= 5:
                rows_all.append(r)

    G, no_cn, no_eg, seen = [], [], [], set()
    for r in rows_all:
        w, cn, cov, why, cands = r[0], r[1], r[2], r[3], r[4]
        if w.lower() in BLACK:
            continue
        key0 = why if why.startswith('ext') else why
        if why == 'affix' and w.lower() not in AFFIX_OK:
            continue
        lim = {'last2': 2, 'last3': 3}.get(why, 99)   # affix 档不看编辑距离，看共享部件
        cl = [x.strip() for x in cands.split(' / ') if x.strip()]
        if not cl:
            continue
        members = [w]
        for v in cl:
            if len(members) >= 3:
                break
            if v in members or not allow_pair(w, v):
                continue
            if not all(allow_pair(m, v) and lev(m, v) <= lim for m in members):
                continue
            members.append(v)
        if len(members) < 2:
            continue
        sig = tuple(sorted(members))
        if sig in seen:
            continue
        if all(m in IX for m in members):
            continue
        seen.add(sig)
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
        base = NOTE.get(key0, NOTE.get(why, '拼写相近，注意区分。'))
        if len(members) >= 3:
            base = base.replace('两词', '这几个词')
        src = ('外部易混词资料（%s） + 词库例句' % why.split(':')[-1]
               if why.startswith('ext') else '词库例句 + AI整理（%s）' % why)
        G.append(dict(
            type=TYP.get(key0, '形'),
            rows=rows,
            note=base + '　' + cnt + '。',
            tip=M.diff_tip(members[0], members[1]),
            egs=egs,
            src=src,
        ))
    print('构造候选组 %d 组；缺中文跳过 %d；无例句跳过 %d' % (len(G), len(no_cn), len(no_eg)))
    if no_eg[:10]:
        print('  无例句示例:', ' | '.join(no_eg[:10]))
    return lib, G


def main():
    apply_ = '--apply' in sys.argv
    lib, G = build_groups()
    B.load_lib = lambda: lib
    byletter = defaultdict(list)
    for g in G:
        byletter[g['rows'][0][0][0].lower()].append(g)
    print('待处理字母:', ' '.join(sorted(byletter)))
    covered0, sigs = B.load_cf()
    sigs = list(sigs)
    B.load_cf = lambda: (covered0, sigs)

    tot_kept = tot_skip = 0
    reasons = defaultdict(int)
    import contextlib
    for L in sorted(byletter):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            kept = B.process(byletter[L], apply=apply_)
        out = buf.getvalue()
        for line in out.splitlines():
            if '[标记/跳过]' in line:
                tot_skip += 1
                reasons[line.split('->')[-1].strip()[:30]] += 1
        tot_kept += len(kept)
        for g, words, sig in kept:
            sigs.append(sig)
        head = [l for l in out.splitlines() if l.startswith('保留')]
        print('%s: %s' % (L.upper(), head[0] if head else ''))
    print('\n合计 保留 %d 组 / 跳过 %d 组' % (tot_kept, tot_skip))
    for k, v in sorted(reasons.items(), key=lambda x: -x[1])[:8]:
        print('  跳过原因: %-32s %d' % (k, v))
    if not apply_:
        print('\n（DRY RUN，未写入。加 --apply 落盘）')


if __name__ == '__main__':
    main()
