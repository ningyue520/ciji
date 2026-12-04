# -*- coding: utf-8 -*-
"""把 _chk_neg_add.tsv 里的反义词补录进 词族源数据/fam_*.md。

写入格式遵循源数据约定（词头:派生 词性 中文 构词，中文与构词内不能有空格）：
    happy:unhappy a 不快乐的 un+否定
构词列写「前缀+否定」，生成器的 group_key() 会据此把它归到「否定·反义」组。

准入：
  强证据（WordNet 登记互为反义）—— 全收
  弱证据（前缀 + App 词库释义含否定）—— 词头需 ≥4 字母（挡掉 ad↔dead 这类形态巧合）
中文取自 App 词库释义，去掉空格/分号并截断，保证不破坏源数据格式。
"""
import io, os, re, glob, collections

ROOT = "D:/软件实现/单词记忆软件"
FAMDIR = os.path.join(ROOT, "改进/词族源数据")
TSV = os.path.join(ROOT, "改进/_chk_neg_add.tsv")

# ---- App 词库：取中文与词性 ----
txt = io.open(os.path.join(ROOT, "下方中文释义版/源码/词库数据.js"), encoding="utf-8").read()
app_mean, app_pos = {}, {}
for m in re.finditer(r'"word"\s*:\s*"([^"]+)"\s*,\s*"phonetic"\s*:\s*"[^"]*"\s*,\s*"meanings"\s*:\s*\[\s*\{\s*"pos"\s*:\s*"([^"]*)"\s*,\s*"text"\s*:\s*"([^"]*)"', txt):
    app_mean.setdefault(m.group(1).lower(), m.group(3))
    app_pos.setdefault(m.group(1).lower(), m.group(2))

def short_pos(w, fallback="n"):
    p = (app_pos.get(w.lower(), "") or "").lower()
    if p.startswith("n"): return "n"
    if p.startswith("v"): return "v"
    if p.startswith("adv"): return "adv"
    if p.startswith("a") or p.startswith("adj"): return "a"
    return fallback

def clean_zh(w, zh):
    """中文去空格、去分号、截断（源数据要求中文列不能有空格）。"""
    zh = re.sub(r"[\s;；,，]+", "", zh or "")
    zh = zh[:14]
    return zh or w

# ---- 读入候选 ----
items = collections.defaultdict(list)   # 词头 -> [(反义词, 证据)]
with io.open(TSV, encoding="utf-8") as f:
    next(f)
    for ln in f:
        p = ln.rstrip("\n").split("\t")
        if len(p) < 4:
            continue
        h, d, zh, ev = p[0].strip().lower(), p[1].strip().lower(), p[2].strip(), p[3].strip()
        if ev == "WordNet反义":
            ok = True
        else:
            ok = len(h) >= 4          # 弱证据：挡短词形态巧合
        if ok:
            items[h].append((d, ev, zh))
print("待补词头:", len(items), " 条数:", sum(len(v) for v in items.values()))

# ---- 定位 fam 分片 ----
def fam_file_for(head):
    """词头已存在 → 它所在的文件；否则按首字母挑一个分片。"""
    for fp in sorted(glob.glob(os.path.join(FAMDIR, "*.md"))):
        with io.open(fp, encoding="utf-8") as f:
            for ln in f:
                if ln.startswith(head + ":"):
                    return fp
    ini = head[0].upper()
    cands = sorted(glob.glob(os.path.join(FAMDIR, "fam_%s*.md" % ini)))
    return cands[0] if cands else None

by_file = collections.defaultdict(lambda: collections.defaultdict(list))
miss_file = []
for h, lst in items.items():
    fp = fam_file_for(h)
    if not fp:
        miss_file.append(h); continue
    for d, ev, zh in lst:
        by_file[fp][h].append((d, ev, zh))
print("找不到分片文件的词头:", miss_file[:10], len(miss_file))

added = skipped = 0
for fp, heads in by_file.items():
    lines = io.open(fp, encoding="utf-8").read().split("\n")
    exist_head = {}
    for i, ln in enumerate(lines):
        m = re.match(r"^([a-zA-Z\-']+):", ln)
        if m:
            exist_head.setdefault(m.group(1).lower(), i)
    new_lines = []
    for h, lst in heads.items():
        segs = []
        for d, ev, zh in lst:
            pos = short_pos(d)
            zhn = clean_zh(d, app_mean.get(d, zh))
            # 构词列：前缀 + 否定
            for p in ("anti", "non", "dis", "mis", "un", "im", "il", "ir", "in", "de"):
                if d.startswith(p) and d[len(p):] == h:
                    affix = p + "+否定"
                    break
            else:
                affix = "否定"
            segs.append("%s %s %s %s" % (d, pos, zhn, affix))
        block = ";".join(segs)
        if h in exist_head:
            idx = exist_head[h]
            old = lines[idx]
            have = set(re.findall(r"([a-zA-Z\-']+) [nvad]", old))
            add = [s for s in segs if s.split()[0] not in have]
            if not add:
                skipped += len(segs); continue
            lines[idx] = old.rstrip() + ";" + ";".join(add)
            added += len(add)
        else:
            new_lines.append("%s:%s" % (h, block))
            added += len(segs)
    if new_lines:
        # 插到文件末尾（保持注释在前、数据在后）
        lines = lines + new_lines
    io.open(fp, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

print(f"写入完成：新增/追加 {added} 条，已存在跳过 {skipped} 条")
