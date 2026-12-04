# -*- coding: utf-8 -*-
"""修 b18 的 4 处占位例句行。"""
import io
p = r'D:\软件实现\单词记忆软件\改进\_mk_cf_b18.py'
text = io.open(p, encoding='utf-8').read()

fixes = [
    ('topic/tropic', "top**i**c", "['What is the **topic** today?','The **tropic** of Cancer lies in the north.']"),
    ('male/maple', "mapl**e**", "['The **male** bird is brighter.','**Maple** leaves turn red in autumn.']"),
    ('laughter/slaughter', "sl**augh**ter", "['**Laughter** filled the hall.','The **slaughter** of animals must stop.']"),
    ('eight/weight', "we**igh**t", "['**Eight** students are absent.','What is your **weight**?']"),
]
for key, ctx, egs in fixes:
    marker = "   tip='%s" % ctx
    idx = text.find(marker)
    assert idx > 0, 'marker not found: ' + key
    j = text.find("   egs=['", idx)
    assert j > 0, 'egs not found: ' + key
    k = text.find('\n', j)
    old_line = text[j:k]
    print(key, '->', repr(old_line))
    text = text[:j] + '   egs=%s),' % egs + text[k:]

io.open(p, 'w', encoding='utf-8').write(text)
import ast
ast.parse(text)
print('syntax OK')
