# -*- coding: utf-8 -*-
"""删废词 + 音标清理（dry-run 优先）

判据（与 改进/词库清理清单.md 一致）：
  非考纲词 且 音标不以 '/' 开头（含空） → 删
  白名单 46 词 + 连写变体 → 永不删
"""
import json, re, sys, os

ROOT = r'D:/软件实现/单词记忆软件'
SRC = os.path.join(ROOT, '下方中文释义版/源码/词库数据.js')
ASSET = os.path.join(ROOT, '下方中文释义版/壳工程/app/src/main/assets/wordnote_books.js')

WHITELIST = """abiding abort abortion abortive abound abounding abridge abridged abridgement abyss abysmal
abash abashed abase abasement abate abatement abhor abhorrent abhorrence abnormal abnormality
abolish abolition abolitionist abrupt abruptly absent absence absent-minded absolute absolutely
absolve absolution absorb absorbed absorbing absorption abstract abstraction absurd absurdity
abundant abundance abuse abusive""".split()
WHITELIST = set(w.lower().replace('\u2011', '-') for w in WHITELIST) | {'abridgment', 'absentminded'}

def load(path):
    s = open(path, encoding='utf-8').read()
    head = s[:s.index('{')]
    data = json.loads(s[s.index('{'):s.rindex('}') + 1])
    return head, data

# ---------- 音标清理 ----------
DASH = '-\u2010\u2011\u2012\u2013'   # 各种连字符

def clean_phonetic(p):
    """把老词典附录的音标整理成正常单音标。返回 (新值, 是否改动)

    这份音标是早年从词典整段导入的，混着一堆不该出现的字符：
      ә U+04D9 西里尔 schwa / є U+0454 西里尔 ie / ε 希腊 epsilon
      ^ 其实是 ɡ（God → ^ɔd）        ˊ ’ 都是重音符      ` 是垃圾前缀
      . 是次重音（.ju:ni'və:siti）    c 其实是 k（pic → pik）
      ASCII : 应换成 ˈ 那种长音符 ː
    """
    if not p:
        return p, False
    s = p
    # 1) 词典标注残留（(?@) (?) 之类）与转义残留
    s = re.sub(r'\(\?[@!]\)', '', s)
    s = s.replace('\\:', '\u025c\u02d0').replace('\\', '')
    s = s.replace('?', '')
    # 2) 剪掉「; 变体」与「, -变体」这类并列读音，只留首个
    s = re.split(r';', s)[0]
    s = re.split(r',\s*[' + DASH + r']', s)[0]
    # 3) 字符归一
    s = s.replace('`', '')
    s = s.replace('\u04d9', '\u0259')        # ә → ə
    s = s.replace('\u0454', 'e')             # є → e
    s = s.replace('\u03b5', '\u025b')        # ε → ɛ
    s = s.replace('^', '\u0261')             # ^ → ɡ
    s = s.replace('\u02ca', '\u02c8')        # ˊ → ˈ
    s = s.replace("'", '\u02c8')             # ' → ˈ
    s = s.replace('.', '\u02cc')             # . → ˌ（老的次重音）
    s = s.replace(':', '\u02d0')             # : → ː
    s = s.replace('g', '\u0261')             # g → ɡ（脚本 g，印刷体更整）
    s = s.replace('c', 'k')                  # c → k
    # 4) 重音符号压到合法位置：ˌ 后紧跟 ˈ 时只留 ˈ
    s = re.sub(r'\u02cc(?=\u02c8)', '', s)
    s = re.sub(r'\u02cc{2,}', '\u02cc', s)
    s = re.sub(r'\u02c8{2,}', '\u02c8', s)
    # 5) 压空白、去首尾
    s = re.sub(r'[ \t]{2,}', ' ', s).strip().strip(',').strip()
    return s, (s != p)

def fmt(p):
    """统一成 /.../ 形式（与精选词条一致）"""
    s = (p or '').strip()
    if not s:
        return ''
    if not (s.startswith('/') and s.endswith('/')):
        s = s.strip('/[]').strip()
        s = s.replace("'", '\u02c8').lstrip(',')
        s = s.lstrip('\u02cc').join(['', '']) if False else s
        if s.startswith(','):
            s = '\u02cc' + s[1:]
        s = '/' + s + '/'
    return s

def main(dry=True):
    head, data = load(SRC)
    exam = set()
    for k in ('gk', 'cet4', 'cet6', 'ky'):
        for w in data[k]:
            exam.add(w['word'].lower().replace('\u2011', '-'))

    top = data['top2w']
    keep, drop = [], []
    for w in top:
        key = w['word'].lower().replace('\u2011', '-')
        ph = (w.get('phonetic') or '').strip()
        slash = ph.startswith('/')
        if key in exam or slash or key in WHITELIST:
            keep.append(w)
        else:
            drop.append(w)

    print('top2w 原始 %d' % len(top))
    print('  保留 %d / 删除 %d' % (len(keep), len(drop)))
    from collections import Counter
    c = Counter(w['word'][0].upper() for w in drop)
    print('  删除按首字母:', dict(sorted(c.items())))

    # 音标清理（全部书，含考纲）
    changed = 0
    samples = []
    for book in ('gk', 'cet4', 'cet6', 'ky', 'top2w'):
        for w in data[book]:
            if book == 'top2w' and w in drop:
                pass
            new, ch = clean_phonetic(w.get('phonetic') or '')
            if ch:
                changed += 1
                if len(samples) < 12:
                    samples.append((w['word'], w.get('phonetic'), new))
                if not dry:
                    w['phonetic'] = new
    print('  音标被清理:', changed)
    for s in samples:
        print('    ', s[0], '|', s[1], '→', s[2])

    if dry:
        return

    data['top2w'] = keep
    out = head + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
    for p in (SRC, ASSET):
        open(p, 'w', encoding='utf-8').write(out)
        print('  写入', p, os.path.getsize(p))

if __name__ == '__main__':
    main(dry=('--apply' not in sys.argv))
