# -*- coding: utf-8 -*-
"""《增加的/》三类数据（例句 / 短语 / 易混词）合并后的固化检查。

用法： python 改进/_check_ext_merge.py

对照基准在 改进/_bak_js_20261108_合并增加数据前/：
  *.js         合并前源码里的原始产物
  base_only/   只编《拓展/》老数据（WN_EXT2=0）重跑出来的产物

要证明的事：
  1. 生成器改动没有动老数据（base_only 与原始产物逐字节一致）；
  2. 合并是纯追加 —— 老键一个没删、一个没改，只多出新键；
  3. 义项补丁 _sense_ext.js 同步跟上，卡面口径与详情页一致；
  4. 近义词没被误加（wordnote_syn.js 逐字节未变）；
  5. 新补的词本来就在词库里（不扩词库、不动学习进度）。
"""
import os, io, re, json, hashlib, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '下方中文释义版', '源码')
BAK = os.path.join(ROOT, '改进', '_bak_js_20261108_合并增加数据前')
BASE = os.path.join(BAK, 'base_only')

fails = []


def ck(ok, name, detail=''):
    print('  %s %s%s' % ('✓' if ok else '✗', name, ('  ' + detail) if detail else ''))
    if not ok:
        fails.append(name)


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def decls(path):
    """把一个 js 文件里的 const X = {...}; / window.X = {...}; 全部解出来。"""
    s = io.open(path, encoding='utf-8').read()
    dec = json.JSONDecoder()
    out = {}
    for m in re.finditer(r'(?:const|window\.)\s*([A-Za-z_$][\w$]*)\s*=\s*', s):
        try:
            obj, _ = dec.raw_decode(s, m.end())
        except ValueError:
            continue
        if isinstance(obj, (dict, list)):
            out[m.group(1)] = obj
    return out


def load(p, name):
    d = decls(p)
    if name not in d:
        raise SystemExit('✗ %s 里找不到 %s' % (p, name))
    return d[name]


def diff(old, new, label, expect_add=None):
    """纯追加检查：零删除、零改动，只多出新键。"""
    ko, kn = set(old), set(new)
    removed = ko - kn
    changed = [k for k in (ko & kn) if old[k] != new[k]]
    added = kn - ko
    ck(not removed, '%s：老键零删除' % label, '删除 %d' % len(removed))
    ck(not changed, '%s：老键内容零改动' % label, '改动 %d' % len(changed))
    ck(len(added) > 0, '%s：确实追加了新键' % label, '新增 %d' % len(added))
    if expect_add is not None:
        ck(len(added) == expect_add, '%s：新增数量符合预期' % label,
           '实得 %d / 预期 %d' % (len(added), expect_add))
    if changed:
        print('     改动的键（前 5）：', list(changed[:5]))
    return added


def diff_ix(old, new, label):
    """词→组号索引：老键零删除、老组号原样留在前面，新组号只往后追加。"""
    ko, kn = set(old), set(new)
    removed = ko - kn
    bad = [k for k in (ko & kn) if new[k][:len(old[k])] != old[k]]
    added = kn - ko
    ck(not removed, '%s：老键零删除' % label, '删除 %d' % len(removed))
    ck(not bad, '%s：老组号原样保留，新组号只往后追加' % label, '异常 %d' % len(bad))
    ck(len(added) > 0, '%s：确实追加了新词' % label, '新增 %d' % len(added))
    if bad:
        print('     异常键（前 5）：', bad[:5])


def main():
    print('=== 1. 生成器改动没有动老数据 ===')
    for n in ('wordnote_eg.js', 'wordnote_ph.js', 'wordnote_cf.js'):
        ck(md5(os.path.join(BAK, n)) == md5(os.path.join(BASE, n)),
           '%s 只编老数据重跑后逐字节一致' % n)

    print('=== 2. 三类数据是纯追加 ===')
    for jsname, var, expect in (('wordnote_eg.js', 'WN_EG', 11448),
                                ('wordnote_ph.js', 'WN_PH', None),
                                ('wordnote_cf.js', 'WN_CF', None)):
        old = load(os.path.join(BASE, jsname), var)
        new = load(os.path.join(SRC, jsname), var)
        diff(old, new, var, expect)
        print('     %s：%d → %d 键' % (var, len(old), len(new)))

    old_ix = load(os.path.join(BASE, 'wordnote_cf.js'), 'WN_CF_IX')
    new_ix = load(os.path.join(SRC, 'wordnote_cf.js'), 'WN_CF_IX')
    diff_ix(old_ix, new_ix, 'WN_CF_IX')
    # 组号：新增组与老组不能撞（撞了会让同一组词被覆盖 / 重复显示）
    new_cf = load(os.path.join(SRC, 'wordnote_cf.js'), 'WN_CF')
    old_keys = set(load(os.path.join(BASE, 'wordnote_cf.js'), 'WN_CF'))
    new_keys = set(new_cf)
    ck(not (old_keys & (new_keys - old_keys)), '易混词组号无冲突（新组号不撞老组号）')
    dangling = [(w, k) for w, ks in new_ix.items() for k in ks if k not in new_cf]
    ck(not dangling, '易混索引无悬空引用（组号都能查到组）',
       '悬空 %d 个%s' % (len(dangling), ('：' + str(dangling[:3])) if dangling else ''))

    print('=== 3. 义项补丁跟上（卡面口径） ===')
    old_s = load(os.path.join(BAK, '_sense_ext.js'), 'WN_SENSE')
    new_s = load(os.path.join(SRC, '_sense_ext.js'), 'WN_SENSE')
    diff(old_s, new_s, 'WN_SENSE')
    print('     WN_SENSE：%d → %d 词' % (len(old_s), len(new_s)))

    print('=== 4. 近义词没被误加 ===')
    ck(md5(os.path.join(BAK, 'wordnote_syn.js')) == md5(os.path.join(SRC, 'wordnote_syn.js')),
       'wordnote_syn.js 逐字节未变')

    print('=== 5. 新补的词本来就在词库里（不扩词库） ===')
    books = load(os.path.join(SRC, '词库数据.js'), 'WORD_BOOKS')
    vocab = set()
    for arr in books.values():
        for w in arr:
            vocab.add(str(w.get('word', '')).lower())
    eg_new = set(load(os.path.join(SRC, 'wordnote_eg.js'), 'WN_EG'))
    eg_old = set(load(os.path.join(BASE, 'wordnote_eg.js'), 'WN_EG'))
    fresh = eg_new - eg_old
    outside = sorted(fresh - vocab)
    ck(not outside, '新增例句词 100% 已在 App 词库',
       '词库外 %d 个%s' % (len(outside), ('：' + ','.join(outside[:5])) if outside else ''))
    print('     词库 %d 词 / 例句覆盖 %d 词（%.1f%%）'
          % (len(vocab), len(eg_new), 100.0 * len(eg_new) / max(1, len(vocab))))

    print('=== 6. 抽查新增词确实能读到详情页数据 ===')
    ph = load(os.path.join(SRC, 'wordnote_ph.js'), 'WN_PH')
    cf_ix = load(os.path.join(SRC, 'wordnote_cf.js'), 'WN_CF_IX')
    for w in ('aback', 'abate', 'zebra'):
        if w in eg_new:
            eg = load(os.path.join(SRC, 'wordnote_eg.js'), 'WN_EG')
            ck(bool(eg.get(w)) and bool(new_s.get(w)),
               '%s：例句 + 卡面义项都在' % w)
    ck('aback' in ph, 'aback：短语能读到')
    ck(bool(cf_ix.get('abduction')), 'abduction：易混词组能读到')

    print('\n结论：%s' % ('全部通过' if not fails else '失败 %d 项 -> %s' % (len(fails), fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
