# -*- coding: utf-8 -*-
"""把《拓展/04_易混词》里的「义近同中文」组迁到 _已迁走_义近同中文组_可能是错误的.md。

迁走范围（两类，共 60 组）：
  A. 标签就是 义 / 义近 的组（34+4=38 组）——中文同译/近义，无形近关系。
  B. 标签带「形」但被 _scan_mistag2.py 判定「组内最像的一对都不像」（best_sim<0.5）
     的纯同义误标组（22 组，逐个人工核对过，见 MISTAGGED）。

做法：原 md 里整块删除（连块尾分隔线），内容原样追加进 _已迁走 档，
每块前加一行「原位置 + 迁走原因」。_ 开头文件名生成器会跳过，不会进 App。
"""
import os, re, io, glob, json, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFD = os.path.join(ROOT, '拓展', '04_易混词')
OUT = os.path.join(CFD, '_已迁走_义近同中文组_可能是错误的.md')
CF_H = re.compile(r'^## 组 (\S+)\u3000(.+?)\u3000〔(.+?)〕$')

# B 类：标签带形但实为纯同义的误标组（gid → 人工核对结论）
MISTAGGED = {
    'A_9-008': 'apparent/evident/obvious 都译"明显"，拼写互不相干（最像一对相似度 0.38）',
    'A_9-021': 'abrupt/sudden 都译"突然"，拼写毫不相干（0.00）',
    'D_7-003': 'deviate/diverge/deflect 都表"偏离"，仅共享 de- 前缀（0.43）',
    'F_2-003': 'few/little/a few/a little 是"几个/一点"的用法辨析，非形近',
    'F_2-004': 'form/shape/figure/pattern 都译"形状/形式"（0.33）',
    'F_2-006': 'fast/quick/rapid/swift 都译"快"（0.20）',
    'F_3-001': 'fairly/quite/rather/pretty 都译"相当"，程度副词同义（0.17）',
    'F_4-008': 'fairly/quite/rather/pretty 都译"相当"，程度副词同义（0.17）',
    'F_5-008': 'fairly/quite/rather/pretty 都译"相当"，程度副词同义（0.17）',
    'G_2-001': 'good/well 是"好"的用法辨析（形容词/副词），非形近',
    'G_4-002': 'grin/giggle/chuckle 都译"笑"（0.29）',
    'H_2-006': 'hear/listen/sound 都表"听/声音"（0.17）',
    'H_2-007': 'holiday/vacation/leave 都译"假期"（0.14）',
    'H_5-006': 'hinder/hindrance 同词干（违反同词干铁律），behind 与全组无关（0.44）',
    'I_3-002': 'infer/imply/interpret/translate 都表"推断/翻译"（0.44）',
    'I_5-003': 'infer/imply/interpret/translate 都表"推断/翻译"（0.44）',
    'L_2-003': 'lend/loan/borrow/return 都表"借/还"（0.25）',
    'L_2-004': 'little/small/tiny/few 都译"小/少"（0.17）',
    'L_3-001': 'lend/loan/borrow/return 都表"借/还"（0.25）',
    'L_4-005': 'lend/loan/borrow/return 都表"借/还"（0.25）',
    'S_3-002': 'spend/cost/take/pay 是"花费"主宾搭配辨析，非形近（0.25）',
    'T_2-006': 'travel/trip/tour/journey 都译"旅行"（0.43）',
    # 以下 7 组卡在 best_sim=0.50 边界（共享首字母但拼写不相近），人工核对为纯同义：
    'F_2-007': 'fit/suit/match 都译"适合/匹配"（0.50，纯同义）',
    'F_2-008': 'famous/well-known/noted/renowned 都译"著名的"（0.50，纯同义）',
    'S_2-002': 'say/speak/talk/tell 都译"说"（0.50，纯同义）',
    'S_4-005': 'severe/serious/stern/strict 都译"严厉的"（0.50，纯同义）',
    'S_6-005': 'subtle/gentle/slight/delicate 都译"轻微的/微妙的"（0.50，纯同义）',
    'S_7-005': 'sober/solemn/serious/severe 都译"严肃的/严重的"（0.50，纯同义）',
    'H_4-006': 'hinder/hamper/handicap 都表"阻碍"，仅共享首字母 h（0.50，义近主导）',
}


def parse_file(path):
    """返回 (header_lines, [(gid, kind, block_lines), …])；block 含块尾分隔线。"""
    lines = io.open(path, encoding='utf-8').read().splitlines()
    starts = [i for i, l in enumerate(lines) if CF_H.match(l)]
    if not starts:
        return lines, []
    header = lines[:starts[0]]
    blocks = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        m = CF_H.match(lines[s])
        blocks.append((m.group(1), m.group(3), lines[s:e]))
    return header, blocks


def main():
    # 1. 收集要迁的组
    plan = {}   # gid -> (file, kind, block, reason)
    for f in sorted(glob.glob(os.path.join(CFD, '*.md'))):
        base = os.path.basename(f)
        if base in ('说明.md', 'README.md') or base.startswith('_'):
            continue
        header, blocks = parse_file(f)
        for gid, kind, blk in blocks:
            if kind in ('义', '义近'):
                plan[gid] = (base, kind, blk,
                             '标签「%s」——中文同译/近义，组内无形近/音近关系' % kind)
            elif gid in MISTAGGED:
                plan[gid] = (base, kind, blk,
                             '标签「%s」误标——%s' % (kind, MISTAGGED[gid]))
    n_a = sum(1 for v in plan.values() if v[1] in ('义', '义近'))
    n_b = len(plan) - n_a
    print('计划迁走：%d 组（A 标签义/义近 %d + B 误标 %d）' % (len(plan), n_a, n_b))
    missing = [g for g in MISTAGGED if g not in plan]
    if missing:
        print('⚠ B 类清单里有找不到的 gid：', missing)

    # 2. 从原文件删除
    for f in sorted(glob.glob(os.path.join(CFD, '*.md'))):
        base = os.path.basename(f)
        if base in ('说明.md', 'README.md') or base.startswith('_'):
            continue
        header, blocks = parse_file(f)
        drop = [gid for gid, kind, blk in blocks if gid in plan]
        if not drop:
            continue
        keep = [blk for gid, kind, blk in blocks if gid not in plan]
        out = list(header)
        for blk in keep:
            out.extend(blk)
        # 收尾：去掉首尾空行/分隔线，保证文件以组头或 header 结尾、不带悬挂 ---
        while out and out[-1].strip() in ('', '---'):
            out.pop()
        while out and out[0].strip() == '':
            out.pop(0)
        io.open(f, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
        print('  %-10s 删 %d 组，剩 %d 组' % (base, len(drop), len(keep)))

    # 3. 写 _已迁走 档
    parts = [io.open(os.path.join(ROOT, '改进', '_migrated_header.md'), encoding='utf-8').read()]
    for gid in sorted(plan, key=lambda g: (plan[g][0], g)):
        base, kind, blk, reason = plan[gid]
        parts.append('\n---\n\n')
        parts.append('> 原位置：%s · %s\n\n' % (base, reason))
        parts.append('\n'.join(blk).rstrip() + '\n')
    io.open(OUT, 'w', encoding='utf-8').write(''.join(parts))
    print('已写 %s（%d 组）' % (os.path.basename(OUT), len(plan)))
    json.dump({g: {'file': v[0], 'kind': v[1], 'reason': v[3]} for g, v in plan.items()},
              io.open(os.path.join(ROOT, '改进', '_migrated_list.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
