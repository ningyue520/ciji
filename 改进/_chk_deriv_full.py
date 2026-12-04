# -*- coding: utf-8 -*-
"""第一批（派生词）全量排查 —— 逐词、逐项、不分词频。

判定单位是「词 × 源数据标出的每一条派生」，不是「这个词有没有派生组」：
  对词条 w，取源数据里 w 作为族根标出的派生表 fam[w]，逐条看它有没有进 w 的
  派生组（0 名词/1 动词/2 形容词/3 副词/4 否定反义）。
    - 进了            → 正常
    - 落在同根词组(6) → 「被折叠」：若是换后缀变词性，按用户原则该展开（升级候选）
    - 完全不见        → 「被删除」：查是不是误删（NOTIN 类 / 排除表误伤）

w 不是族根（只是别族的成员）时，它没有自己的直接派生——同族兄弟留在同根词组是
设计如此，不算缺口（activity 与 actually 同属 act 族，就该折叠）。

w 既不是族根也不是任何族的成员 = 源数据完全空白（C 类），用 WordNet 派生
∩ 形态可验证 ∩ 权威词表 交叉，产出可补源数据的候选。

只读：本脚本不写任何数据文件。
"""
import sys, os, json, re, collections

ROOT = "D:/软件实现/单词记忆软件"
sys.path.insert(0, os.path.join(ROOT, "改进"))
import _gen_wordfam as G
import _fam_level as L
import _authority as A

OUT = os.path.join(ROOT, "改进")
VOWELS = set("aeiou")

print("加载 ...")
form = json.loads(re.search(r"const WN_FORM=(.*);\s*$",
      open(os.path.join(ROOT, "下方中文释义版/源码/wordnote_form.js"), encoding="utf-8").read(),
      re.S).group(1))
fam = G.parse_fam()
rev = collections.defaultdict(list)
for h, items in fam.items():
    for dw, dp, zh, rel in items:
        rev[dw.lower()].append((h, dp, zh, rel))

sections = G.parse_base(G.BASE)
corpus = {}
for _, ws in sections.items():
    for w, ph, tg, mn, ps in ws:
        corpus.setdefault(w.lower(), ps)

txt = open(os.path.join(ROOT, "下方中文释义版/源码/词库数据.js"), encoding="utf-8").read()
app_words = {m.group(1).lower() for m in re.finditer(r'"word"\s*:\s*"([^"]+)"', txt)}
en50k = {}
for ln in open(os.path.join(ROOT, "改进/_权威数据/en_50k.txt"), encoding="utf-8"):
    p = ln.split()
    if p:
        en50k[p[0].lower()] = int(p[1]) if p[1].isdigit() else 0
print(f"  form.js {len(form)} / 源词头 {len(fam)} / 成员 {len(rev)} / App {len(app_words)} / en50k {len(en50k)}")

ALL_SUF = list(L.CORE_SUFFIXES) + list(L.SUFFIXES)

def stem_variants(h):
    s = {h}
    if h.endswith("e"):
        s.add(h[:-1])
    if h.endswith("y") and len(h) > 2:
        s.add(h[:-1] + "i")
    if len(h) > 2 and h[-1] not in VOWELS and h[-2] not in VOWELS and h[-3] in VOWELS:
        s.add(h + h[-1])
    return s

def head_stems(h):
    outs = {h}
    for s in ALL_SUF:
        if h.endswith(s) and len(h) - len(s) >= 3:
            outs.add(h[:-len(s)])
    res = set()
    for x in outs:
        res |= stem_variants(x)
    return res

def suffix_swap(h, m):
    hs = head_stems(h)
    for suf in ALL_SUF:
        if m.endswith(suf) and len(m) - len(suf) >= 3:
            for v in stem_variants(m[:-len(suf)]):
                if v in hs:
                    return "-" + suf.lstrip("-")
    return None

def prefix_add(h, m):
    for p in list(L.NEG_PREFIXES) + list(L.PREFIXES):
        if m.startswith(p) and m[len(p):] == h and len(h) >= 3:
            return p + "-"
    return None

def pos_of(w):
    p = corpus.get(w.lower())
    if isinstance(p, str) and p:
        return p
    if isinstance(p, (set, list, tuple)) and p:
        return sorted(p)[0]
    wn = A.wn_pos(w)
    return sorted(wn)[0] if wn else ""

# ---------------- 逐项核对 ----------------
folded, deleted, ok_head, member_only, blank = [], [], 0, [], []
for w, v in form.items():
    wl = w.lower()
    d = v.get("d", [])
    in_deriv = {r[1].lower() for r in d if r[0] in (0, 1, 2, 3, 4)}
    in_other = {r[1].lower() for r in d if r[0] in (5, 6)}
    exp = fam.get(wl, [])
    if exp:
        miss = []
        for dw, dp, zh, rel in exp:
            dl = dw.lower()
            if dl in in_deriv:
                continue
            miss.append((dw, dp, zh, rel, dl in in_other))
        if not miss:
            ok_head += 1
        else:
            for dw, dp, zh, rel, is_folded in miss:
                (folded if is_folded else deleted).append((w, dw, dp, zh, rel))
    elif wl in rev:
        member_only.append(w)
    else:
        blank.append(w)

print(f"""
逐项核对结果（{len(form)} 词条）
  族根且源标派生全部在派生组      : {ok_head}
  源标派生被折叠到同根词组        : {len(folded)} 条
  源标派生完全不见（被删除）      : {len(deleted)} 条
  非族根（只有同族兄弟，设计如此）: {len(member_only)}
  源数据完全空白                  : {len(blank)}""")

# ---------------- 折叠项：哪些该升级为展开 ----------------
print("\n分析折叠项（换后缀 + 变词性 = 按用户原则该展开）...")
up, keep = [], []
for w, dw, dp, zh, rel in folded:
    dl = dw.lower()
    if rel in ("词根", "同根", "反义", "近义", "同义", "对应"):
        keep.append((w, dw, rel)); continue
    suf = suffix_swap(w.lower(), dl) or prefix_add(w.lower(), dl)
    if not suf:
        keep.append((w, dw, "形态不符")); continue
    ph, pd = pos_of(w), pos_of(dl)
    if not ph or not pd:
        keep.append((w, dw, "词性不明")); continue
    if ph == pd:
        keep.append((w, dw, "同词性=真兄弟")); continue
    # 真词闸门：必须是 App 词库或 5 万词频表里的常用真词，挡住 aviate / axially 这类罕见形式
    if dl not in app_words and dl not in en50k:
        keep.append((w, dw, "非常用词")); continue
    up.append((w, dw, ph, pd, suf, zh, dl in app_words))

with open(os.path.join(OUT, "_chk_deriv_upgrade.tsv"), "w", encoding="utf-8") as f:
    f.write("词头\t派生词\t词性头\t词性派生\t构词\t中文\t在App词库\n")
    for r in up:
        f.write("\t".join(str(x) for x in r) + "\n")
with open(os.path.join(OUT, "_chk_deriv_keep_folded.tsv"), "w", encoding="utf-8") as f:
    f.write("词头\t派生词\t保持折叠原因\n")
    for r in keep:
        f.write("\t".join(str(x) for x in r) + "\n")
print(f"  升级(应展开) {len(up)} 条 / 保持折叠 {len(keep)} 条")

# ---------------- 被删除项：查是否误删 ----------------
print("\n分析被删除项（源标了却在产物里完全不见）...")
del_susp = []
for w, dw, dp, zh, rel in deleted:
    dl = dw.lower()
    reason = []
    if dl in app_words:
        reason.append("在App词库")
    if dl in en50k:
        reason.append("在en50k")
    if A.wn_exists(dl):
        reason.append("WordNet有")
    suf = suffix_swap(w.lower(), dl) or prefix_add(w.lower(), dl)
    if suf:
        reason.append("形态" + suf)
    del_susp.append((w, dw, dp, zh, rel, "|".join(reason)))
with open(os.path.join(OUT, "_chk_deriv_deleted.tsv"), "w", encoding="utf-8") as f:
    f.write("词头\t派生词\t词性\t中文\t构词\t证据\n")
    for r in del_susp:
        f.write("\t".join(str(x) for x in r) + "\n")
strong_del = [r for r in del_susp if "在App词库" in r[5] and "形态" in r[5]]
print(f"  被删除 {len(del_susp)} 条，其中「App词库有 + 形态成立」的强候选 {len(strong_del)} 条")

# ---------------- 完全空白：WordNet 补候选 ----------------
print("\n分析完全空白（源数据没这个词，用 WordNet 交叉）...")
add = []
for i, w in enumerate(blank):
    wl = w.lower()
    have = {r[1].lower() for r in form.get(w, {}).get("d", [])} | {wl}
    for row in form.get(w, {}).get("i", []):
        for x in row[2:]:
            if isinstance(x, str):
                have.add(x.lower())
    for dn in sorted(A.wn_derived(wl)):
        if dn in have or not re.fullmatch(r"[a-z][a-z\-]*", dn):
            continue
        if A.is_inflection_of(wl, dn)[0]:
            continue
        suf = suffix_swap(wl, dn) or prefix_add(wl, dn)
        if not suf:
            continue
        if dn not in app_words and dn not in en50k:
            continue
        add.append((w, dn, pos_of(dn), suf, dn in app_words, en50k.get(dn, 0)))
    if (i + 1) % 100 == 0:
        print(f"  blank {i+1}/{len(blank)}")
with open(os.path.join(OUT, "_chk_deriv_add.tsv"), "w", encoding="utf-8") as f:
    f.write("词头\t建议补的派生\t词性\t构词\t在App词库\ten50k词频\n")
    for r in add:
        f.write("\t".join(str(x) for x in r) + "\n")
print(f"  可补候选 {len(add)} 条（涉及 {len({r[0] for r in add})} 词头）")

print("\n=== 升级样例（应展开却折叠，按 App 词库命中优先）===")
for r in sorted(up, key=lambda x: (not x[6], x[0]))[:30]:
    print(f"  {r[0]:14s} → {r[1]:16s} {r[2]}→{r[3]}  {r[4]:10s} {r[5][:8]}  app={r[6]}")
print("=== 强删除候选样例 ===")
for r in strong_del[:10]:
    print(f"  {r[0]:14s} → {r[1]:16s} {r[5]}")
print("=== 空白补数据样例 ===")
for r in add[:10]:
    print(f"  {r[0]:14s} → {r[1]:16s} {r[2]:4s} {r[3]:10s} app={r[4]} freq={r[5]}")
