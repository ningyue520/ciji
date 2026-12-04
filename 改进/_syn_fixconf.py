# -*- coding: utf-8 -*-
"""统一 8 组「同一对词、同一中文却判了不同档」的矛盾。

判断依据是各自的辨析原文：
  说对方「更通用 / 更口语 / 更随意」 → 对方是【基】
  说对方「更正式 / 更书面」         → 对方是【高】
  只讲语义差别、不提语体           → 两者【同】

改动清单（文件:行  旧→新  理由）：
  A_1.md:189   高→基  辨析写「aid 更正式」→ help 是基础词
  C_1.md:554   同→基  辨析写「order 更通用」→ 同文件 546 行已判基
  D_1.md:496   同→基  辨析写「cut 语气随意」→ 同文件 488 行已判基
  D_4.md:91    高→同  resolve 与 determination 语体相当，只是语义侧重不同
  D_4.md:195   同→高  vanish 明显更书面/文学，够得上「作文加分」档
  H_1.md:225   基→同  「hunt 更口语」是描述主词，不构成 search 更高档
  H_3.md:468   同→基  drag 是日常基础词，同文件 460 行已判基
  R_1.md:333   同→基  辨析写「control 更泛」→ 同文件 341 行已判基
"""
import io
import os
import re

QB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "拓展", "03_近义词")

FIX = [
    ("A_1.md", 189, "高", "基"),
    ("C_1.md", 554, "同", "基"),
    ("D_1.md", 496, "同", "基"),
    ("D_4.md", 91, "高", "同"),
    ("D_4.md", 195, "同", "高"),
    ("H_1.md", 225, "基", "同"),
    ("H_3.md", 468, "同", "基"),
    ("R_1.md", 333, "同", "基"),
]

# 按文件分组，行号从大到小改，避免行号错位
byfile = {}
for f, ln, old, new in FIX:
    byfile.setdefault(f, []).append((ln, old, new))

ok = 0
for f, items in byfile.items():
    p = os.path.join(QB, f)
    lines = io.open(p, encoding="utf-8").read().split("\n")
    for ln, old, new in sorted(items, reverse=True):
        i = ln - 1
        l = lines[i]
        # 表格行：第 3 个单元格是档次
        m = re.match(r"^(\|\s*\*\*.+?\*\*\s*\|[^|]*\|\s*)【(.)】(\s*\|.*)$", l)
        if m:
            if m.group(2) != old:
                print("跳过 %s:%d 期望【%s】实际【%s】" % (f, ln, old, m.group(2)))
                continue
            lines[i] = m.group(1) + "【" + new + "】" + m.group(3)
            ok += 1
            continue
        # 行版：- 词【x】中文|辨析
        m = re.match(r"^(-\s*.+?)【(.)】(.*)$", l)
        if m:
            if m.group(2) != old:
                print("跳过 %s:%d 期望【%s】实际【%s】" % (f, ln, old, m.group(2)))
                continue
            lines[i] = m.group(1) + "【" + new + "】" + m.group(3)
            ok += 1
            continue
        print("跳过 %s:%d 不是可识别的档次行" % (f, ln))
    io.open(p, "w", encoding="utf-8", newline="").write("\n".join(lines))

print("已改 %d / %d 处" % (ok, len(FIX)))
