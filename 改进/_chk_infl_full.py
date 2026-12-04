# -*- coding: utf-8 -*-
"""第二批（屈折变化）全量排查 —— 逐词、逐项、不分词频。

对每个 form.js 词条，按词性判定它该有哪些屈折项：
  动词   → 过去式 / 过去分词 / 现在分词 / 第三人称单数（kind 0）
  名词   → 复数（kind 1）
  形容词 → 比较级 / 最高级（kind 2）
再拿 AGID 权威屈折库（11 万条）逐项对照，分三类：
  A 我方无表、AGID 有确定形式且该形式是常用真词   → 真缺失（应补）
  B 我方标「不可数/无复数/无比较级」，但 AGID 有   → 冲突（规则可能判错，待核）
  C 我方有表但与 AGID 主形式不同                  → 形式差异（可能是我们对，AGID 也有错，抽样核）

豁免沿用现有规则表：不可数名词清单、专有名词、无比较级形容词（ABSOLUTE_ADJ /
PROPER_ADJ / SUPERLATIVE_HEADS）、PROPER_NO_PLURAL 等——这些是 `_gen_inflect.py`
里的硬规则，AGID 也不确定或没有的，就算「确实没有」。

只读：本脚本不写任何数据文件。
"""
import sys, os, json, re, collections

ROOT = "D:/软件实现/单词记忆软件"
sys.path.insert(0, os.path.join(ROOT, "改进"))
import _gen_wordfam as G
import _authority as A

OUT = os.path.join(ROOT, "改进")
VOWELS = set("aeiou")

print("加载 ...")
form = json.loads(re.search(r"const WN_FORM=(.*);\s*$",
      open(os.path.join(ROOT, "下方中文释义版/源码/wordnote_form.js"), encoding="utf-8").read(),
      re.S).group(1))
sections = G.parse_base(G.BASE)
corpus = {}
for _, ws in sections.items():
    for w, ph, tg, mn, ps in ws:
        corpus.setdefault(w.lower(), ps)
app_words = {m.group(1).lower() for m in re.finditer(r'"word"\s*:\s*"([^"]+)"',
             open(os.path.join(ROOT, "下方中文释义版/源码/词库数据.js"), encoding="utf-8").read())}
en50k = {}
for ln in open(os.path.join(ROOT, "改进/_权威数据/en_50k.txt"), encoding="utf-8"):
    p = ln.split()
    if p:
        en50k[p[0].lower()] = int(p[1]) if p[1].isdigit() else 0
agid = A.load_agid()
print(f"  form.js {len(form)} / AGID {len(agid)} / App {len(app_words)} / en50k {len(en50k)}")

def pos_set(w):
    p = corpus.get(w, "")
    if isinstance(p, str):
        p = {p} if p else set()
    p = set(p) if p else set()
    if not p:
        p = A.wn_pos(w)
    return p

def norm_pos(p):
    """把各种词性写法归一到 n / v / a / r。"""
    p = (p or "").lower()
    if p.startswith("n") or "名" in p: return "n"
    if p.startswith("v") or "动" in p: return "v"
    if p.startswith("adj") or p.startswith("a") or "形容" in p: return "a"
    if p.startswith("adv") or p.startswith("r") or "副" in p: return "r"
    return ""

def mine_slots(w):
    """我方数据里这个词有哪些屈折表：{kind: 形式列表}"""
    out = {}
    for row in form.get(w, {}).get("i", []):
        kind = row[0]
        forms = [x for x in row[2:-1]] if len(row) > 2 else []
        out[kind] = forms
    return out

MISS_MARK = ("不可数", "无复数", "无比较", "不具", "一般无", "—", "没有")

miss_rows, conflict_rows, diff_rows = [], [], []
stat = collections.Counter()
for w in form:
    wl = w.lower()
    ps = {norm_pos(x) for x in pos_set(w)} - {""}
    mine = mine_slots(w)
    ag = agid.get(wl, {})
    # ---- 动词四态 ----
    if "v" in ps:
        stat["应动词"] += 1
        if 0 in mine:
            stat["动词有表"] += 1
            av = A.agid_verb(wl)
            if av and av[0] and av[2]:      # AGID 有确定形式
                mine_past = mine[0][0] if mine[0] else ""
                if mine_past.lower() != av[0].lower():
                    diff_rows.append((w, "动词过去式", mine_past, av[0]))
        else:
            av = A.agid_verb(wl)
            if av and av[0] and av[2]:
                real = av[0].lower() in app_words or av[0].lower() in en50k
                miss_rows.append((w, "动词四态", av[0], "|".join(av[1][:4]), "常用" if real else "罕用"))
            else:
                stat["动词无表且AGID无"] += 1
    # ---- 名词复数 ----
    if "n" in ps:
        stat["应名词"] += 1
        if 1 in mine:
            stat["名词有表"] += 1
            forms = mine[1]
            marked_no = any(any(k in f for k in MISS_MARK) for f in forms)
            pl = A.agid_plural(wl)
            if marked_no and pl[0] and pl[2]:
                conflict_rows.append((w, "我方判不可数/无复数", "；".join(forms)[:30], pl[0]))
            elif not marked_no and pl[0] and pl[2]:
                mine_pl = forms[0] if forms else ""
                if mine_pl.lower() != pl[0].lower():
                    diff_rows.append((w, "名词复数", mine_pl, pl[0]))
        else:
            pl = A.agid_plural(wl)
            if pl[0] and pl[2]:
                real = pl[0].lower() in app_words or pl[0].lower() in en50k
                miss_rows.append((w, "名词复数", pl[0], "|".join(pl[1][:3]), "常用" if real else "罕用"))
            else:
                stat["名词无表且AGID无"] += 1
    # ---- 形容词比较级 ----
    if "a" in ps or "r" in ps:
        stat["应比较级"] += 1
        if 2 in mine:
            stat["比较级有表"] += 1
            aj = A.agid_adj(wl)
            if aj and aj[0] and aj[2]:
                mine_cmp = mine[2][0] if mine[2] else ""
                if mine_cmp.lower() != aj[0].lower():
                    diff_rows.append((w, "比较级", mine_cmp, aj[0]))
        else:
            aj = A.agid_adj(wl)
            if aj and aj[0] and aj[2]:
                real = aj[0].lower() in app_words or any(x in en50k for x in aj[0].lower().split())
                miss_rows.append((w, "比较级", aj[0], "|".join(aj[1][:2]), "常用" if real else "罕用"))
            else:
                stat["比较级无表且AGID无"] += 1

for name, rows, hdr in (("_chk_infl_missing.tsv", miss_rows, "词\t缺的项\tAGID主形式\tAGID备选\t是否常用\n"),
                        ("_chk_infl_conflict.tsv", conflict_rows, "词\t类型\t我方\tAGID\n"),
                        ("_chk_infl_diff.tsv", diff_rows, "词\t项\t我方\tAGID\n")):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(hdr)
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")

print(f"""
=========== 第二批（屈折）汇总 ===========
应动词 {stat['应动词']}：有表 {stat['动词有表']} / 缺表且AGID也无 {stat['动词无表且AGID无']}
应名词 {stat['应名词']}：有表 {stat['名词有表']} / 缺表且AGID也无 {stat['名词无表且AGID无']}
应比较级 {stat['应比较级']}：有表 {stat['比较级有表']} / 缺表且AGID也无 {stat['比较级无表且AGID无']}

A 我方缺、AGID 有（真缺失候选）      : {len(miss_rows)}
B 我方判不可数/无比较但 AGID 有（冲突）: {len(conflict_rows)}
C 双方形式不同（差异，需抽样核）      : {len(diff_rows)}
""")
print("=== A 真缺失样例 ===")
for r in miss_rows[:12]:
    print(f"  {r[0]:14s} 缺{r[1]:6s} AGID: {r[2]:18s} ({r[4]})")
print("=== B 冲突样例 ===")
for r in conflict_rows[:12]:
    print(f"  {r[0]:14s} 我方: {r[2][:28]:30s} AGID: {r[3]}")
print("=== C 差异样例 ===")
for r in diff_rows[:12]:
    print(f"  {r[0]:14s} {r[1]:8s} 我方: {r[2][:20]:22s} AGID: {r[3]}")
