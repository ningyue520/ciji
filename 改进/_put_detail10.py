# -*- coding: utf-8 -*-
"""把 改进/_detail10.json 写进主程序的 WN_DETAILS 常量（整行替换）"""
import io, json, re

HTML = r"D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html"
JS = r"D:/软件实现/单词记忆软件/改进/_detail10.json"

data = json.load(io.open(JS, encoding="utf-8"))
line = "const WN_DETAILS=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"

s = io.open(HTML, encoding="utf-8", newline="").read()
pat = re.compile(r"^const WN_DETAILS=.*;$", re.M)
m = pat.search(s)
assert m, "找不到 WN_DETAILS 行"
old_len = m.end() - m.start()
s = pat.sub(lambda _: line, s, count=1)
io.open(HTML, "w", encoding="utf-8", newline="").write(s)
print("原行 %d 字符 -> 新行 %d 字符" % (old_len, len(line)))
print("校验：", "eg" in line, "rank" in line,
      "| 出现 ≈ 次数:", line.count("≈"), "| ≠ 次数:", line.count("≠"))
