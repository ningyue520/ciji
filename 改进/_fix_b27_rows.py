# -*- coding: utf-8 -*-
# 把 b22.py 的 rows 二元组补全为四元组 (word, cn, key, en_note)
import io, json, re, sys

t = io.open(r'D:\软件实现\单词记忆软件\下方中文释义版\源码\词库数据.js', encoding='utf-8').read().strip()
data = json.loads(t[len('window.WORD_BOOKS = '):].rstrip().rstrip(';'))
lib = {}
for b, es in data.items():
    for e in es:
        w = e['word'].strip().lower()
        if w in lib:
            continue
        cns = []
        for m in e.get('meanings', []):
            cns += [x for x in re.split(r'[；;，,]', m.get('text', '')) if x]
        lib[w] = cns
raw = {}
for b, es in data.items():
    for e in es:
        w = e['word'].strip().lower()
        if w in raw:
            continue
        raw[w] = e.get('meanings', [])

def en_note(w):
    ms = raw.get(w, [])
    if not ms:
        return ''
    m = ms[0]
    pos = m.get('pos', '') or ''
    txt = m.get('text', '') or ''
    return ('%s. %s' % (pos, txt)).strip('. ').strip()

p = '_mk_cf_b27.py'
s = io.open(p, encoding='utf-8').read()

# 逐组处理：把 ('word', 'cn') 二元组替换为四元组
def fix_rows(m):
    body = m.group(1)
    CORE = {'gk', 'cet4', 'cet6', 'ky'}
    core = set()
    for b, es in data.items():
        if b in CORE:
            for e in es:
                core.add(e['word'].strip().lower())
    def fix_one(mm):
        w = mm.group(1).lower()
        cn = mm.group(2)
        note = en_note(w)
        if w in core:
            return "('%s', '%s', '%s', '%s')" % (w, cn, cn, note)
        return "('%s', '%s', '%s', '%s', 1)" % (w, cn, cn, note)
    new = re.sub(r"\('([a-z]+)',\s*'([^']+)'\)", fix_one, body)
    return 'rows=[' + new + ']'

s2 = re.sub(r'rows=\[(.*?)\]\)', lambda m: fix_rows(m) + ')', s, flags=re.S)
assert s2 != s
io.open(p, 'w', encoding='utf-8').write(s2)
print('rows 补全完成')
