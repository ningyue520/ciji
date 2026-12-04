# -*- coding: utf-8 -*-
"""给三处 settings 默认值补 reviewTip:false"""
import io

p = r"D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html"
s = io.open(p, encoding="utf-8", newline="").read()
n0 = s.count("reviewTip:false")

pairs = [
    ('a4Ver:"v3", a4Font:1 };', 'a4Ver:"v3", a4Font:1, reviewTip:false };'),
    ('a4Ver:"v3",a4Font:1}', 'a4Ver:"v3",a4Font:1,reviewTip:false}'),
]
for a, b in pairs:
    c = s.count(a)
    s = s.replace(a, b)
    print("替换 %d 处: %s" % (c, a))

io.open(p, "w", encoding="utf-8", newline="").write(s)
print("reviewTip:false 现在共 %d 处（原 %d）" % (s.count("reviewTip:false"), n0))
for i, line in enumerate(s.split("\n"), 1):
    if "reviewTip:false" in line:
        print("  L%d %s" % (i, line.strip()[:110]))
