# -*- coding: utf-8 -*-
"""清掉基础词库里 3 个脏词头：cance / reservior / skipping。

这三条是 AGID 核对时浮出来的 —— 它们在我们的屈折表里有词条，
但 AGID 查不到，一查发现词头本身就是错的：
  cance       「坎斯 (人名音译)」，无音标，不是英语词
  reservior   拼错，正确是 reservoir，而 reservoir 本来就在词库里
  skipping    skip 的现在分词，被当成独立词头

删除范围：00_基础词条_全量.md（改行 + 同步分组词数）+ 词库数据.js。
原行全部存进 拓展/_已删除/，可回滚。
"""

import datetime
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:/软件实现/单词记忆软件"
MD = os.path.join(ROOT, "拓展/00_基础词条/00_基础词条_全量.md")
JS = os.path.join(ROOT, "下方中文释义版/源码/词库数据.js")
RECY = os.path.join(ROOT, "拓展/_已删除/基础词条_错拼与重复_%s.md" % datetime.date.today())

BAD = {
    "cance": "人名音译，不是英语词，且无音标",
    "reservior": "拼写错误，正确是 reservoir（词库内已有 reservoir 词条）",
    "skipping": "skip 的现在分词，不该作为独立词头（词库内已有 skip）",
}

lines = open(MD, encoding="utf-8").read().split("\n")
kept, removed = [], []
head_idx = None

for ln in lines:
    m = re.match(r"^## (.+?)（(\d+)词）", ln)
    if m:
        head_idx = len(kept)
    hit = None
    for w in BAD:
        if ln.startswith(w + "|"):
            hit = w
            break
    if hit:
        removed.append((hit, head_idx, ln))
        continue
    kept.append(ln)

# 删完按组重数，把标题里的（N词）改对
counts = {}
cur = None
for ln in kept:
    m = re.match(r"^## (.+?)（(\d+)词）", ln)
    if m:
        cur = m.group(1)
        counts[cur] = 0
    elif cur and ln and not ln.startswith("#"):
        counts[cur] += 1

out = []
for ln in kept:
    m = re.match(r"^## (.+?)（(\d+)词）", ln)
    if m:
        ln = "## %s（%d词）" % (m.group(1), counts.get(m.group(1), 0))
    out.append(ln)

os.makedirs(os.path.dirname(RECY), exist_ok=True)
with open(RECY, "w", encoding="utf-8") as f:
    f.write("# 基础词条 · 错拼与重复清理\n\n")
    f.write("> 回滚：把下面的行原样贴回 `拓展/00_基础词条/00_基础词条_全量.md` 对应分组，\n")
    f.write("> 并从 `词库数据.js` 的对应词书里补回 JSON 对象即可。\n\n")
    for w, hi, ln in removed:
        f.write("## %s\n\n原因：%s\n\n```\n%s\n```\n\n" % (w, BAD[w], ln))

open(MD, "w", encoding="utf-8").write("\n".join(out))
print("md 删除 %d 行 -> 剩余分组数 %d" % (len(removed), len(counts)))

# 词库数据.js
s = open(JS, encoding="utf-8").read()
n_js = 0
for w in BAD:
    pat = re.compile(r'\{"id":"%s",.*?"tags":\[[^\]]*\]\}' % re.escape(w))
    m = pat.search(s)
    if not m:
        print("  js 未找到", w)
        continue
    a, b = m.start(), m.end()
    if s[b:b + 1] == ",":
        s = s[:a] + s[b + 1:]
    elif s[a - 1:a] == ",":
        s = s[:a - 1] + s[b:]
    else:
        s = s[:a] + s[b:]
    n_js += 1
open(JS, "w", encoding="utf-8").write(s)
print("js 删除 %d 个条目" % n_js)
print("回收站:", RECY)
