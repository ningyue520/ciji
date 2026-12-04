# -*- coding: utf-8 -*-
"""只读排查：解析 拓展/_已删除/ 全部条目，用当前 relation() 重新判级，找疑似误删。

背景：删除靠 sibling_worth() 等纯形态判据筛选。若某条目被删，但用现在的
relation() 判是 derived（本词派生），说明它其实是被错判成兄弟/噪音而删掉的真派生，
属于疑似误删。本脚本只统计、不改任何数据。
"""
import os, re, sys, collections

BASE = r"D:/软件实现/单词记忆软件"
sys.path.insert(0, os.path.join(BASE, "改进"))
from _fam_level import relation, FORCE_DERIVED

DEL_DIR = os.path.join(BASE, "拓展", "_已删除")

CODE_RE = re.compile(r"^[A-Z]{1,2}$")


def parse():
    entries = []  # (head, member, code, group, srcfile)
    for fn in sorted(os.listdir(DEL_DIR)):
        if not fn.endswith(".md"):
            continue
        path = os.path.join(DEL_DIR, fn)
        lines = open(path, encoding="utf-8").read().splitlines()
        cur_head = None
        for ln in lines:
            # 1) 同根词列表式: - **head** ~ `member`　中文　原因 CODE
            m = re.match(r"^- \*\*(.+?)\*\* ~ `(.+?)`", ln)
            if m:
                cm = re.search(r"原因\s+(\S+)", ln)
                entries.append((m.group(1).strip(), m.group(2).strip(),
                                cm.group(1) if cm else "", "同根词", fn))
                continue
            # 2) 实为屈折: ## head → member   [CODE]
            m = re.match(r"^## (.+?)\s*→\s*(.+?)\s*\[([A-Z]{1,2})\]", ln)
            if m:
                entries.append((m.group(1).strip(), m.group(2).strip(),
                                m.group(3), "", fn))
                continue
            # 3) 表格式：### head 段落 + 表格行
            m = re.match(r"^### (.+)$", ln)
            if m:
                cur_head = m.group(1).strip()
                continue
            if ln.startswith("|") and cur_head:
                cols = [c.strip() for c in ln.strip().strip("|").split("|")]
                if len(cols) < 6:
                    continue
                member = cols[0]
                if member in ("派生词", "---", "") or set(member) <= set("-: "):
                    continue
                group = cols[5]
                code = ""
                for c in cols[6:]:
                    if CODE_RE.match(c):
                        code = c
                        break
                entries.append((cur_head, member, code, group, fn))
    return entries


def main():
    entries = parse()
    print("解析到的删除条目总数：%d" % len(entries))
    print()
    print("=== 按来源文件 ===")
    for fn, n in collections.Counter(e[4] for e in entries).most_common():
        print("  %-70s %d" % (fn, n))
    print()
    print("=== 按原因代码 ===")
    for c, n in collections.Counter(e[2] for e in entries).most_common():
        print("  %-6s %d" % (c or "(无)", n))
    print()

    # 用当前 relation() 重新判级
    rel_cnt = collections.Counter()
    suspicious = []  # 判 derived/root 的（疑似误删）
    for h, d, code, grp, fn in entries:
        try:
            r = relation(h, d)
        except Exception:
            r = "?"
        rel_cnt[r] += 1
        if r in ("derived", "root"):
            suspicious.append((h, d, r, code, grp, fn))

    print("=== 用当前 relation() 重新判级结果 ===")
    for r, n in rel_cnt.most_common():
        print("  %-10s %d" % (r, n))
    print()
    print("=== 疑似误删（relation 判 derived/root，却被删了）共 %d 条 ===" % len(suspicious))
    print("按原因代码分布：")
    for c, n in collections.Counter(s[3] for s in suspicious).most_common():
        print("  %-6s %d" % (c or "(无)", n))
    print()
    print("按来源文件分布：")
    for f, n in collections.Counter(s[5] for s in suspicious).most_common():
        print("  %-70s %d" % (f, n))
    print()

    out = os.path.join(BASE, "改进", "_chk_del_suspect.tsv")
    with open(out, "w", encoding="utf-8") as f:
        f.write("head\tmember\trelation\tcode\tgroup\tsrcfile\n")
        for h, d, r, c, g, fn in suspicious:
            f.write("%s\t%s\t%s\t%s\t%s\t%s\n" % (h, d, r, c, g, fn))
    print("明细已写：%s" % out)
    print()
    print("=== 前 40 条疑似误删样例 ===")
    for h, d, r, c, g, fn in suspicious[:40]:
        print("  %-18s → %-18s [%s] 原因%s 组:%s (%s)" % (h, d, r, c, g, fn[:28]))


if __name__ == "__main__":
    main()
