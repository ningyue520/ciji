# -*- coding: utf-8 -*-
"""把设置页整段换成新版（折叠分组 + 顺序改回）。"""
p = '下方中文释义版/源码/词记主程序.html'
src = open(p, encoding='utf-8').read()
begin = src.index('  <!-- ===== 视图：设置 ===== -->')
marker = '  <section class="view" id="view-hwprint">'
end = src.index(marker)
new = open('改进/_settings_new.html', encoding='utf-8').read()
# 新片段以换行结尾，marker 前面需要一个空行分隔
if not new.endswith('\n\n'):
    new = new.rstrip('\n') + '\n\n'
out = src[:begin] + new + src[end:]
open(p, 'w', encoding='utf-8').write(out)
print('替换区间', begin, end, '-> 新长度', len(out), '(原', len(src), ')')
