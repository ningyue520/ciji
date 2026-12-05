# -*- coding: utf-8 -*-
"""无损瘦身 wordnote_books.js：
原文件同时存了 gk/cet4/cet6/ky/top2w 五份数组，前四本与 top2w 完全重复。
瘦身后只存 top2w（每个词自带 tags），并为 gk/cet4/cet6/ky 挂惰性 getter 保持 100% API 兼容。
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, '下方中文释义版', '源码', 'wordnote_books.js')

raw = open(PATH, encoding='utf-8').read()
m = re.search(r'window\.WORD_BOOKS\s*=\s*', raw)
assert m, '找不到 window.WORD_BOOKS'
data = json.loads(raw[m.end():].rstrip(';\r\n '))

if list(data.keys()) == ['top2w']:
    print('已经是瘦身版，跳过')
else:
    orig_counts = {k: len(v) for k, v in data.items()}
    top2w = data['top2w']
    slim_json = json.dumps({'top2w': top2w}, ensure_ascii=False, separators=(',', ':'))
    out = (
        'window.WORD_BOOKS = ' + slim_json + ';\n'
        '(function(wb){\n'
        '  var cache = {};\n'
        '  ["gk","cet4","cet6","ky"].forEach(function(k){\n'
        '    Object.defineProperty(wb, k, {\n'
        '      enumerable: true,\n'
        '      configurable: true,\n'
        '      get: function(){\n'
        '        if(!cache[k]) cache[k] = wb.top2w.filter(function(w){ return w.tags && w.tags.indexOf(k) >= 0; });\n'
        '        return cache[k];\n'
        '      }\n'
        '    });\n'
        '  });\n'
        '})(window.WORD_BOOKS);\n'
    )
    open(PATH, 'w', encoding='utf-8', newline='\n').write(out)
    print('瘦身前:', os.path.getsize(PATH), 'counts=', orig_counts)
    print('瘦身后:', len(out.encode('utf-8')), '字节')
