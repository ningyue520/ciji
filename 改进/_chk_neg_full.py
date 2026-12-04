# -*- coding: utf-8 -*-
"""第三批（反义词 / 否定反义组）全量排查 —— 逐词、不分词频。

当前 7121 词条里只有 758 个有「否定·反义」组，是本轮四项里覆盖最低的一项。

做法：对每个词生成否定前缀候选（un-/in-/im-/il-/ir-/dis-/non-/mis-/anti-/de-，
按英语拼写规则选形），再用两道证据判定它是不是这个词的真反义：
  强证据 A：WordNet 的 lemma.antonyms() 直接登记了二者互为反义（人工编，最硬）
  弱证据 B：候选是 App 词库或 5 万词频表里的真词，且它的中文释义带否定
            （不/无/非/未/没/相反/缺乏/缺少），或它是「前缀 + 本词」的形态否定

只有强证据 A，或「弱证据 B 且候选在 App 词库里」才收进补录清单。
已存在于该词任何派生组的跳过（说明已经有了，只是可能没归到反义组）。

只读：本脚本不写任何数据文件。
"""
import sys, os, json, re, collections

ROOT = "D:/软件实现/单词记忆软件"
sys.path.insert(0, os.path.join(ROOT, "改进"))
import _gen_wordfam as G
import _authority as A

OUT = os.path.join(ROOT, "改进")

form = json.loads(re.search(r"const WN_FORM=(.*);\s*$",
      open(os.path.join(ROOT, "下方中文释义版/源码/wordnote_form.js"), encoding="utf-8").read(),
      re.S).group(1))

# App 词库：词 → 中文释义（用来取反义词的中文与判否定语义）
txt = open(os.path.join(ROOT, "下方中文释义版/源码/词库数据.js"), encoding="utf-8").read()
# 词库结构：{"id":"to","word":"to","phonetic":"...","meanings":[{"pos":"prep.","text":"到, 向"}...]}
app_mean, app_pos = {}, {}
for m in re.finditer(r'"word"\s*:\s*"([^"]+)"\s*,\s*"phonetic"\s*:\s*"[^"]*"\s*,\s*"meanings"\s*:\s*\[\s*\{\s*"pos"\s*:\s*"([^"]*)"\s*,\s*"text"\s*:\s*"([^"]*)"', txt):
    w, pos, zh = m.group(1).lower(), m.group(2), m.group(3)
    app_mean.setdefault(w, zh)
    app_pos.setdefault(w, pos)
app_words = set(app_mean) | {m.group(1).lower() for m in re.finditer(r'"word"\s*:\s*"([^"]+)"', txt)}
en50k = {}
for ln in open(os.path.join(ROOT, "改进/_权威数据/en_50k.txt"), encoding="utf-8"):
    p = ln.split()
    if p:
        en50k[p[0].lower()] = int(p[1]) if p[1].isdigit() else 0
print(f"form.js {len(form)} / App 词库 {len(app_words)} / 带释义 {len(app_mean)} / en50k {len(en50k)}")

NEG = ["un", "dis", "in", "im", "il", "ir", "non", "mis", "anti", "de"]
NEG_WORDS = re.compile(r"不|无|非|未|没|相反|缺乏|缺少|缺少|无关|反对|错误|坏|失")

def wn_antonyms(w):
    """WordNet 登记的反义词集合（人工编，最硬的依据）。"""
    out = set()
    try:
        from nltk.corpus import wordnet as wn
        for s in wn.synsets(w.lower()):
            for lm in s.lemmas():
                for a in lm.antonyms():
                    out.add(a.name().lower())
    except Exception:
        pass
    return out

def neg_candidates(w):
    """按英语拼写规则生成否定前缀候选。"""
    wl = w.lower()
    outs = []
    for p in NEG:
        outs.append(p + wl)
    # 同化形式：in- → im-/il-/ir-
    if wl and wl[0] in "pmb":
        outs.append("im" + wl)
    if wl.startswith("l"):
        outs.append("il" + wl)
    if wl.startswith("r"):
        outs.append("ir" + wl)
    return sorted(set(outs))

rows, weak = [], []
stat = collections.Counter()
for w in form:
    wl = w.lower()
    have = {r[1].lower() for r in form.get(w, {}).get("d", [])}
    ant = wn_antonyms(wl)
    for cand in neg_candidates(wl):
        if cand == wl or cand in have:
            continue
        if cand not in app_words and cand not in en50k:
            continue
        strong = cand in ant
        zh = app_mean.get(cand, "")
        negzh = bool(zh) and bool(NEG_WORDS.search(zh))
        if strong:
            rows.append((w, cand, zh[:24], "WordNet反义"))
            stat["强证据"] += 1
        elif cand in app_words and negzh:
            weak.append((w, cand, zh[:24], "前缀+释义含否定"))
            stat["弱证据"] += 1
        else:
            stat["证据不足"] += 1

with open(os.path.join(OUT, "_chk_neg_add.tsv"), "w", encoding="utf-8") as f:
    f.write("词头\t反义词\t中文\t证据\n")
    for r in rows + weak:
        f.write("\t".join(str(x) for x in r) + "\n")

print(f"""
=========== 第三批（反义词）汇总 ===========
现有否定反义组              : 758 / {len(form)} 词条
强证据（WordNet 登记互为反义）: {stat['强证据']} 条
弱证据（前缀 + 释义含否定）  : {stat['弱证据']} 条
证据不足（不补）             : {stat['证据不足']} 条
合计可补                    : {len(rows) + len(weak)} 条，涉及 {len({r[0] for r in rows + weak})} 个词头
""")
print("=== 强证据样例（WordNet 权威）===")
for r in rows[:18]:
    print(f"  {r[0]:14s} ↔ {r[1]:16s} {r[2]:20s} {r[3]}")
print("=== 弱证据样例 ===")
for r in weak[:12]:
    print(f"  {r[0]:14s} ↔ {r[1]:16s} {r[2]:20s} {r[3]}")
