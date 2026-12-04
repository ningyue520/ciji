# -*- coding: utf-8 -*-
"""把「真机调试台 v3」注入主程序，产出一份自包含 HTML（电脑上先看效果）。

跟 _build_dbg_html.py（v2 卡片台）的区别：v3 不隔离存档、不自己跑流程，
铺好场景就交回真实页面，靠 `_dbg_live.js`。

用法：
    python 改进/_build_dbg_live_html.py            # → 改进/调试台_真机版.html
    python 改进/_build_dbg_live_html.py <输出路径>
"""
import os, sys

ROOT = r'D:/软件实现/单词记忆软件'
SRC = os.path.join(ROOT, '下方中文释义版/源码/词记主程序.html')
LAB = os.path.join(ROOT, '改进/_dbg_live.js')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '改进/调试台_真机版.html')

html = open(SRC, encoding='utf-8').read()
lab = open(LAB, encoding='utf-8').read()

html = html.replace('window.__WN_DEBUG = /*__WN_DEBUG__*/false;',
                    'window.__WN_DEBUG = /*__WN_DEBUG__*/false;\nwindow.__DBG_LIVE = true;')
assert '__DBG_LIVE' in html, '没找到 __WN_DEBUG 标记，源码结构变了'

i = html.rfind('</body>')
assert i > 0, '找不到 </body>'
html = html[:i] + '\n<script>\n' + lab + '\n</script>\n' + html[i:]

open(OUT, 'w', encoding='utf-8').write(html)
print('已生成', OUT, len(html), '字符')
