# -*- coding: utf-8 -*-
"""把 _chk_deriv_upgrade.tsv（逐项排查出的「应展开却折叠」对）写进 _fam_level.py，
作为 FORCE_DERIVED_AUTO 自动批次，并让 relation() 同时检查手工与自动两个白名单。

口径（四条全满足才收）：
  1. 源数据把该词标成这个词头的派生（fam 里词头行的成员）
  2. 当前被 relation() 判成 sibling → 藏进默认折叠的同根词组
  3. 形态上是「换后缀 / 加前缀」，且词头与派生词词性不同（同词性 = 真兄弟，保持折叠）
  4. 派生词是 App 词库或 5 万词频表里的常用真词
"""
import io, os, re

ROOT = "D:/软件实现/单词记忆软件"
TSV = os.path.join(ROOT, "改进/_chk_deriv_upgrade.tsv")
LVL = os.path.join(ROOT, "改进/_fam_level.py")

pairs = []
seen = set()
with io.open(TSV, encoding="utf-8") as f:
    next(f)
    for ln in f:
        p = ln.rstrip("\n").split("\t")
        if len(p) < 6:
            continue
        h, d = p[0].strip().lower(), p[1].strip().lower()
        if not h or not d or h == d:
            continue
        if (h, d) in seen:
            continue
        seen.add((h, d))
        pairs.append((h, d, p[4].strip(), p[5].strip()))
pairs.sort()
print("读入待升级对:", len(pairs))

src = io.open(LVL, encoding="utf-8").read()

# 已有手工白名单
manual = set()
m = re.search(r"FORCE_DERIVED = \{(.*?)\n\}", src, re.S)
if m:
    for a, b in re.findall(r"\('([^']+)',\s*'([^']+)'\)", m.group(1)):
        manual.add((a, b))
print("已有手工白名单:", len(manual))

fresh = [(h, d, suf, zh) for h, d, suf, zh in pairs if (h, d) not in manual]
print("新增（去掉与手工白名单重复的）:", len(fresh))

# 生成代码块
lines = ["# ---------------- 自动批次（2026-10-26 逐项排查，口径见 _apply_force_auto.py） ----------------",
         "# 这批是脚本按「源标派生 + 被判 sibling 折叠 + 换后缀且变词性 + 常用真词」四条口径筛出的，",
         "# 与上面手工白名单同效：让 relation() 直接判 derived，从折叠的同根词组移到默认展开的派生组。",
         "# ⚠ 未经逐条人工复核，若发现噪声直接删对应行即可（改完重跑 _gen_wordfam.py all + _gen_form_js.py）。",
         "FORCE_DERIVED_AUTO = {"]
for h, d, suf, zh in fresh:
    zh_s = zh.replace("'", "")[:12]
    lines.append("    ('%s', '%s'),          # %s %s" % (h, d, suf, zh_s))
lines.append("}")
block = "\n".join(lines) + "\n"

if "FORCE_DERIVED_AUTO" in src:
    # 已存在则替换旧块
    src = re.sub(r"# -+ 自动批次.*?\nFORCE_DERIVED_AUTO = \{.*?\n\}\n", block, src, flags=re.S)
    print("已替换既有 FORCE_DERIVED_AUTO 块")
else:
    src = src.replace("def relation(h, d):", block + "\ndef relation(h, d):", 1)
    print("已插入 FORCE_DERIVED_AUTO 块")

# relation 内提前返回同时检查两个白名单
old = "if (hl, dl) in FORCE_DERIVED:"
new = "if (hl, dl) in FORCE_DERIVED or (hl, dl) in FORCE_DERIVED_AUTO:"
if old in src:
    src = src.replace(old, new, 1)
    print("relation() 提前返回已扩到自动批次")
elif new in src:
    print("relation() 已含自动批次检查")
else:
    raise SystemExit("找不到 FORCE_DERIVED 提前返回语句，请检查 _fam_level.py")

io.open(LVL, "w", encoding="utf-8", newline="\n").write(src)
print("写入完成:", LVL)
