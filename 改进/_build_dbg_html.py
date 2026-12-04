# -*- coding: utf-8 -*-
"""把调试台注入主程序，产出一份自包含 HTML（可电脑双击打开，也可塞进 APK）。

用法：
    python 改进/_build_dbg_html.py            # → 改进/调试台_v2.html
    python 改进/_build_dbg_html.py <输出路径>

注入点：最后一个 </body> 之前（用 rfind，不能用 replace —— JS 字符串里也有 </body>）。
同时把 __WN_DEBUG 置 false，让背后的 App 行为跟正式版一致。
"""
import os, sys

ROOT = r'D:/软件实现/单词记忆软件'
SRC = os.path.join(ROOT, '下方中文释义版/源码/词记主程序.html')
LAB = os.path.join(ROOT, '改进/_dbg_lab.js')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '改进/调试台_v2.html')

html = open(SRC, encoding='utf-8').read()
lab = open(LAB, encoding='utf-8').read()

# 调试台自己的旗标；背后的 App 仍按正式版跑
html = html.replace('window.__WN_DEBUG = /*__WN_DEBUG__*/false;',
                    'window.__WN_DEBUG = /*__WN_DEBUG__*/false;\nwindow.__DBG_LAB = true;')
assert '__DBG_LAB' in html, '没找到 __WN_DEBUG 标记，源码结构变了'

i = html.rfind('</body>')
assert i > 0, '找不到 </body>'
inject = '\n<script>\n' + lab + '\n</script>\n'
html = html[:i] + inject + html[i:]

open(OUT, 'w', encoding='utf-8').write(html)
print('已生成', OUT, len(html), '字符')
