# -*- coding: utf-8 -*-
"""精准剔除 3 个脏词头（cance 人名音译 / reservior 拼错 / skipping 是 skip 变形）。
之前 _fix_bad_entries.py 只改了 词库数据.js 源，没动进包的 wordnote_books.js 两份副本。
这三个文件结构相同（window.WORD_BOOKS = {...}），按 JSON 对象删除后回写。
原始行已留档在 拓展/_已删除/基础词条_错拼与重复_*.md，可回滚。
"""
import json, os

ROOT = r"D:/软件实现/单词记忆软件"
FILES = [
    os.path.join(ROOT, "下方中文释义版/源码/词库数据.js"),
    os.path.join(ROOT, "下方中文释义版/源码/wordnote_books.js"),
    os.path.join(ROOT, "下方中文释义版/壳工程/app/src/main/assets/wordnote_books.js"),
]
BAD = {"cance", "reservior", "skipping"}

for path in FILES:
    if not os.path.exists(path):
        print("  跳过(不存在):", path)
        continue
    s = open(path, encoding="utf-8").read()
    head = s[:s.index("{")]
    data = json.loads(s[s.index("{"):s.rindex("}") + 1])
    total_before = sum(len(data[b]) for b in data)
    for b in list(data.keys()):
        data[b] = [w for w in data[b] if w["word"].lower() not in BAD]
    total_after = sum(len(data[b]) for b in data)
    out = head + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
    open(path, "w", encoding="utf-8").write(out)
    print("  %s : %d → %d 词" % (os.path.basename(path), total_before, total_after))
print("完成。回滚见 拓展/_已删除/基础词条_错拼与重复_2026-10-25.md")
