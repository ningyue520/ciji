# -*- coding: utf-8 -*-
"""扫描 03_近义词 目录，统计到底有几种排版格式。
输出：每种格式的文件数、示例、以及级别标识的分布（【同】【高】【基】 vs ≈ ≈? ≠ 等）。
"""
import os, re, glob, collections

D = r"D:/软件实现/单词记忆软件/拓展/03_近义词"
files = sorted(glob.glob(os.path.join(D, "*.md")))
print("文件总数:", len(files))

kind_cnt = collections.Counter()          # 格式种类
kind_files = collections.defaultdict(list)
lv_cnt = collections.Counter()            # 级别标识
lv_files = collections.defaultdict(list)
odd_lines = []                            # 认不出格式的行

RE_HEAD = re.compile(r"^##\s+(.+?)\s*$")
RE_TABLE_SYN = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|")     # | **deed** | 行为 | ≈? | ...
RE_TABLE_HEAD = re.compile(r"^\|\s*近义词\s*\|")            # 表头
RE_LINE = re.compile(r"^-\s+(.+?)\s*$")                     # - xx【同】...
RE_BRACKET = re.compile(r"^-\s*([^*|【]+?)【(.)】(.*)$")     # - jointly【高】中文|辨析
RE_BULLET_PLAIN = re.compile(r"^-\s*([A-Za-z][A-Za-z' \-]*)\s+(.+)$")  # - word 中文（无级别）

for f in files:
    txt = open(f, encoding="utf-8").read()
    has_table_head = bool(re.search(r"^\|\s*近义词\s*\|", txt, re.M))
    has_bracket = bool(re.search(r"【[同高基]】", txt))
    has_symbol = bool(re.search(r"[≈≠]", txt))
    has_line = bool(re.search(r"^-\s+[^*|].*【", txt, re.M))

    if has_table_head and has_symbol:
        k = "表格版（| 近义词 | 中文 | 可替换 ≈/≈?/≠ | 辨析 |）"
    elif has_bracket and has_line:
        k = "行版（- 英文【级别】中文|辨析）"
    elif has_symbol and not has_table_head:
        k = "其它含 ≈/≠ 但无表头"
    else:
        k = "其它/未知"
    kind_cnt[k] += 1
    kind_files[k].append(os.path.basename(f))

    # 级别标识统计
    for sym in set(re.findall(r"【(.)】", txt)):
        lv_cnt["【%s】" % sym] += 1
        lv_files["【%s】" % sym].append(os.path.basename(f))
    for sym in set(re.findall(r"[≈≠]\??", txt)):
        lv_cnt[sym] += 1
        lv_files[sym].append(os.path.basename(f))

print("\n=== 格式分布 ===")
for k, v in kind_cnt.most_common():
    print("%-46s %3d 个文件" % (k, v))
    print("     例:", ", ".join(kind_files[k][:6]))

print("\n=== 级别/可替换 标识出现情况（按文件计） ===")
for k, v in lv_cnt.most_common():
    print("%-6s 出现在 %3d 个文件里   例: %s" % (k, v, ", ".join(sorted(set(lv_files[k]))[:5])))

# 逐行抽检：找出既不是表格行也不是【x】行的内容行
print("\n=== 抽检：认不出的内容行（前 20 条） ===")
n = 0
for f in files:
    for ln in open(f, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.startswith("- "):
            continue
        if "【" in ln or "**" in ln:
            continue
        n += 1
        if n <= 20:
            odd_lines.append("%s :: %s" % (os.path.basename(f), ln[:80]))
for o in odd_lines:
    print(" ", o)
print("  （共 %d 条不含【】的 - 行）" % n)
