# -*- coding: utf-8 -*-
"""把 A4 手抄纸这块，从改造前的快照里原样取回来（旧代码：表头 中文/英文/抄写区，无日期无页脚）。"""
import io

CUR = '下方中文释义版/源码/词记主程序.html'
OLD = '下方中文释义版/壳工程/app/src/dev/assets/wordnote.html'   # 22:42 构建，改版前

cur = open(CUR, encoding='utf-8').read()
old = open(OLD, encoding='utf-8').read()


def between(s, start, end, name):
    i = s.index(start)
    j = s.index(end, i) + len(end)
    return s[i:j]


# 1) CSS 块：从 ".a4-paper{" 到 @media print 的右花括号
old_css = between(old, '.a4-paper{', '''  #a4Preview .a4-paper{box-shadow:none;border:none;}
}''', 'css')
cur_css = between(cur, '.a4-paper{', '''  #a4Preview .a4-paper{box-shadow:none;border:none;border-radius:0;animation:none;}
}''', 'css')
print('旧 CSS 长度', len(old_css), ' 新 CSS 长度', len(cur_css))
cur = cur.replace(cur_css, old_css)

# 2) renderA4 函数体
def grab_fn(s):
    i = s.index('function renderA4(){')
    # 函数结尾：下一个以 "}\n" 开头于行首、且后续是 function 的位置
    j = s.index('\nfunction hwTab(', i)
    return s[i:j]

old_fn = grab_fn(old)
cur_fn = grab_fn(cur)
print('旧 renderA4 长度', len(old_fn), ' 新 renderA4 长度', len(cur_fn))
cur = cur.replace(cur_fn, old_fn)

# 3) 预览页那行说明文案回到旧版
new_desc = '手抄本样式：一行一个词，左边释义、中间单词、右边留白抄写。整页只有淡横线，没有表格竖线。「＋行」可让某个词多开空行反复抄。'
old_desc = '单横本样式：整页横线铺满（每行一条线）+ 两条竖线分隔三栏「中文释义｜英文单词｜抄写区」，按勾选顺序排列，「＋行」可让某个词多开空行反复抄写。'
assert new_desc in cur
cur = cur.replace(new_desc, old_desc)

open(CUR, 'w', encoding='utf-8').write(cur)
print('已还原。')
