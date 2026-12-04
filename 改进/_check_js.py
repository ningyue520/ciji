# -*- coding: utf-8 -*-
"""抽出 HTML 里的内联 <script> 逐个做语法检查（node --check）。"""
import re, subprocess, os, tempfile

p = '下方中文释义版/源码/词记主程序.html'
s = open(p, encoding='utf-8').read()
blocks = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>', s)
print('内联 script 块:', len(blocks))
node = r'C:\Users\mo\.workbuddy\binaries\node\versions\22.22.2-6\node.exe'
bad = 0
for i, b in enumerate(blocks):
    if len(b.strip()) < 20:
        continue
    fp = os.path.join(tempfile.gettempdir(), '_chk_%d.js' % i)
    open(fp, 'w', encoding='utf-8').write(b)
    r = subprocess.run([node, '--check', fp], capture_output=True, text=True)
    if r.returncode != 0:
        bad += 1
        print('--- 块 %d 语法错误 ---' % i)
        print(r.stderr[:1500])
    else:
        print('块 %d OK (%d 字符)' % (i, len(b)))
print('失败块数:', bad)
