# -*- coding: utf-8 -*-
"""把「复合词拆分配对」候选建成易混词组并落盘。

候选来源：改进/_复合词候选.tsv（_cf_compound.py 产出）
判据：两词都是复合词、共享同一个独立词素部件（air+craft / air+plane、-ground、-book…），
      另一半不同 —— 学生容易把两个词张冠李戴。
同词干一律不算（沿用 allow_pair）；粘着后缀（-ant / -able / -ally）不算部件。
内容：中文取词库首个非空义项（回库校验）；例句取 WN_EG 真实例句，每组 >=2 句含加粗，绝不自造。
"""
import io, sys, json, re
from collections import defaultdict

ROOT = r'D:/软件实现/单词记忆软件'
sys.path.insert(0, ROOT + r'/改进')
import _mk_cf_b1 as B
import _mk_cf_all as M
from _cf_pair_all import allow_pair, lev

TSV = ROOT + r'/改进/_复合词候选.tsv'


def build_groups():
    lib, first = M.load_all()
    EG, EGPOS = M.load_eg()
    cf = io.open(ROOT + r'/下方中文释义版/源码/wordnote_cf.js', encoding='utf-8').read()
    IX = json.loads(re.search(r'WN_CF_IX=(\{.*\})\s*;', cf, re.S).group(1))

    lines = [l.rstrip('\n').split('\t') for l in io.open(TSV, encoding='utf-8')][1:]
    G, no_cn, no_eg, skip = [], [], [], []
    seen = set()
    for r in lines:
        w, cn, cov, why, cands, anch, part = (r + [''] * 7)[:7]
        if why != 'compound':
            continue
        cl = [x.strip() for x in cands.split(' / ') if x.strip()]
        if not cl or not part:
            continue
        members = [w]
        for v in cl:
            if len(members) >= 3:
                break
            if v in members:
                continue
            if not allow_pair(w, v):
                continue
            # 成员之间也必须共享同一部件，且彼此不是同词干
            if not all((part in m or m.endswith(part)) and allow_pair(m, v) for m in members):
                continue
            members.append(v)
        if len(members) < 2:
            continue
        key = tuple(sorted(members))
        if key in seen:
            continue
        # 已全部覆盖且组内没有新词 -> 不必建
        if all(m in IX for m in members):
            skip.append('/'.join(members))
            continue
        seen.add(key)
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
        halves = []
        for m in members:
            other = m.replace(part, '', 1) if part in m else m
            halves.append(other)
        who = '这两个词' if len(members) == 2 else '这几个词'
        tip = ('%s都带「%s」，区别在另一半：%s。' %
               (who, part, ' / '.join('%s=%s' % (m, h) for m, h in zip(members, halves))))
        G.append(dict(
            type='形',
            rows=rows,
            note='%s都带「%s」，是只换了一个部件的复合词，认词时容易张冠李戴。　%s。' % (who, part, cnt),
            tip=tip,
            egs=egs,
            src='词库例句 + AI整理（compound:%s）' % part,
        ))
    print('构造候选组 %d 组；缺中文跳过 %d；无例句跳过 %d；全已覆盖跳过 %d'
          % (len(G), len(no_cn), len(no_eg), len(skip)))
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
        sub = byletter[L]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            kept = B.process(sub, apply=apply_)
        out = buf.getvalue()
        for line in out.splitlines():
            if '[标记/跳过]' in line:
                tot_skip += 1
                reasons[line.split('->')[-1].strip()[:28]] += 1
        tot_kept += len(kept)
        for g, words, sig in kept:
            sigs.append(sig)
        head = [l for l in out.splitlines() if l.startswith('保留')]
        print('%s: %s' % (L.upper(), head[0] if head else ''))
        if apply_:
            wl = [l for l in out.splitlines() if l.strip().startswith('[写入]')]
            for l in wl[:6]:
                print('   ' + l.strip()[:80])
    print('\n合计 保留 %d 组 / 跳过 %d 组' % (tot_kept, tot_skip))
    for k, v in sorted(reasons.items(), key=lambda x: -x[1])[:8]:
        print('  跳过原因: %-30s %d' % (k, v))
    if not apply_:
        print('\n（DRY RUN，未写入。加 --apply 落盘）')


if __name__ == '__main__':
    main()
