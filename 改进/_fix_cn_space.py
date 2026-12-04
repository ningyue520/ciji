#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清掉词库释义里「中文中间夹的空格」（源词表换行被当成空格留下的）。

例：`使不稳定，动 摇` → `使不稳定，动摇`；`支柱，主要依 靠；主桅支索` → `主要依靠`。

只处理**中文与汉字之间**的空格（含全角空格）：前一个字符是汉字或中文标点（`， 包舱` 也要收），
后一个字符必须是汉字。所以英文、中英之间、标点后的空格一概不动。
范围：源码/wordnote_books.js、源码/词库数据.js（两份完全一样）、拓展/00_基础词条/00_基础词条_全量.md。
拓展例句/短语里没有这个毛病（实测 0 条），所以不用重跑 _gen_ext_js.py。

用法：
  python 改进/_fix_cn_space.py           # dry-run
  python 改进/_fix_cn_space.py --apply
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "下方中文释义版", "源码")
BOOKS = [os.path.join(SRC, "wordnote_books.js"), os.path.join(SRC, "词库数据.js")]
MD = os.path.join(ROOT, "拓展", "00_基础词条", "00_基础词条_全量.md")

# 前一个字符可以是汉字，也可以是中文标点（"， 包舱" 这种也要收）
CN_GAP = re.compile(r"([\u4e00-\u9fa5\u3000-\u303F\uFF00-\uFFEF])[ \t\u3000]+(?=[\u4e00-\u9fa5])")


def fix(text):
    """反复替换，处理「动 摇 不 定」这种连续空档。"""
    prev = None
    s = str(text or "")
    while prev != s:
        prev = s
        s = CN_GAP.sub(r"\1", s)
    return s.strip()


def load_js(path):
    raw = open(path, encoding="utf-8").read()
    return raw[:raw.index("{")], json.loads(raw[raw.index("{"): raw.rindex("}") + 1])


def main():
    apply = "--apply" in sys.argv
    head, books = load_js(BOOKS[0])

    hits = 0
    words = set()
    samples = []
    for bk, arr in books.items():
        if not isinstance(arr, list):
            continue
        for w in arr:
            for m in w.get("meanings") or []:
                old = str(m.get("text") or "")
                new = fix(old)
                if new != old:
                    hits += 1
                    words.add(str(w.get("word") or "").lower())
                    if len(samples) < 20 and w.get("word") not in [s[0] for s in samples]:
                        samples.append((w.get("word"), old, new))
                    m["text"] = new

    print("命中 %d 条释义，涉及 %d 个词" % (hits, len(words)))
    print("\n=== 样例 ===")
    for w, a, b in samples:
        print("%-16s %s  →  %s" % (w, a, b))

    if not apply:
        print("\n（dry-run，未写文件。加 --apply 生效）")
        return

    body = json.dumps(books, ensure_ascii=False, separators=(",", ":"))
    for p in BOOKS:
        h, _ = load_js(p)
        open(p, "w", encoding="utf-8", newline="").write(h + body + ";\n")
        print("已写 %s  %.1f MB" % (os.path.relpath(p, ROOT), os.path.getsize(p) / 1048576))

    # md 同步（第 5 字段是释义）
    lines = open(MD, encoding="utf-8").read().splitlines()
    n_md = 0
    for i, ln in enumerate(lines):
        parts = ln.split("|")
        if len(parts) < 5:
            continue
        if parts[0].strip().lower() not in words:
            continue
        new = fix(parts[4])
        if new != parts[4]:
            parts[4] = new
            lines[i] = "|".join(parts)
            n_md += 1
    open(MD, "w", encoding="utf-8", newline="").write("\n".join(lines) + "\n")
    print("已同步 00_基础词条_全量.md：%d 行" % n_md)


if __name__ == "__main__":
    main()
