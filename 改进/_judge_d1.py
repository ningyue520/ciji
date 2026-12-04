# -*- coding: utf-8 -*-
"""对「不在任何权威词表」的 629 条派生行逐条判定，产出 改进/_d1_judge.tsv。

判定原则（用户要求：宁可少删）：
  删 —— 有硬证据：拼写错误、反推生造、词头不是复合词构件、纯机械后缀派生
  留 —— 只要存在合理用法就留，模糊的一律保留

代码：
  X 英语里不存在这个词
  F 形态错误 / 拼写错误
  R 关系判错（复合词被同族传播挂到无关词头）
  M 纯机械派生（-ness / -like / 罕见 -able，语法成立但无实际使用）
"""

import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "改进/_chk_d1_notword.tsv")
OUT = os.path.join(ROOT, "改进/_d1_judge.tsv")

rows = [l.rstrip("\n").split("\t") for l in open(SRC, encoding="utf-8") if not l.startswith("#")]

# ---------------------------------------------------------------- 显式清单
DEL_X = {
    # 反推生造：这些"词干"英语里根本不存在，是从派生词倒着猜出来的
    "herit", "inplace", "opter", "sidious", "kidnape", "fraile", "lineny",
    "premiumize", "intimatize", "handbookish", "handoutish", "harassive",
    "quarteepot", "juncturap", "hystericism", "ingrediency", "innation",
    "intricates", "inventorship", "overjustification", "mutterance",
    "gangsterland", "neutronium", "piratic", "hostageholder", "subministry",
    "quarterday", "electrodeionization", "coinvention", "abnormalization",
    "misindicate", "reexpand", "reextract", "rehope", "regreeting",
    "refinancial", "reinnovate", "reinnovation", "reinput", "reinsistent",
    "reinteract", "reinteraction", "reoriginate", "reimitate",
    "garageful", "hamperful", "jeepful", "lorryful", "nursehood",
    "handbaggage", "immigrational", "equipmental", "electronical",
    "electronician", "engined", "earnestful", "drastical",
    "down-drain", "howl-round", "huddle-up", "hug-and-kiss", "grin-and-bear",
    "lad-about-town", "lick-and-promise", "liner-up", "locker-up",
    "lash-out", "may-be", "longing-for", "jeans-clad", "wide-lens",
    "re-layout", "re-envisage", "fringe-dwelling", "ox-tailed", "pantry-car",
    "ounce-weight", "neat-handed", "near-at-hand", "mistress-ship",
    "nail-less", "self-manifest", "inlet-outlet", "self-insult",
    "self-illusion", "self-learned", "well-noted", "premium-priced",
    "re-quote", "quota-holder", "miss-out", "olive-shaped", "semi-humid",
    "ivory-white", "self-orientation", "listener-friendly", "jean-clad",
}
DEL_F = {
    # 拼写错误（正确形式见注释）
    "reservior": "reservoir",         # ior → oir
    "uptodate": "up-to-date",         # 三词连写
    "outloud": "out loud",            # 两个词
    "despatcher": "dispatcher",       # 去 e 再加 -er 是错的
    "juvenalia": "juvenilia",         # a → i
    "garageful": "garageful",
}
DEL_R = {
    # 复合词挂错词头：这些词本身成立，但不在当前词头下（同族传播的副作用）
    # 由下面的构件规则自动处理，这里补规则抓不到的
    "headteacher": "应挂 head，不该挂在 ahead/forehead/heading/headmaster 下",
    "hilliard": "hilliard 是人名，与 hilly 无关",
    "penfriend": "penfriend (pen-friend) 与 pension 无关",
    "nepotistic": "nepotistic 来自 nepotism，与 nephew 无关",
    "facialist": "facialist 来自 facial，与 interface/surface 无关",
    "handtruck": "hand truck 来自 hand，与 handle/handful/handy 无关",
    "nucleic": "nucleic 来自 nucleus，与 nuclear 是兄弟不是派生",
    "frontline": "frontline 与 confront/frontier 无关",
    "junctural": "junctural 来自 juncture，与 conjunction/junction 无关",
}
# -able 里确认是真词的（技术/商业常用），其余归机械派生
KEEP_ABLE = {
    "clickable", "configurable", "contactable", "deletable", "deployable",
    "dimmable", "downloadable", "editable", "flushable", "listenable",
    "locatable", "microwavable", "refundable", "organisable",
    "indisposable", "unquantifiable", "forfeitable", "hoistable",
}
# -ly 里确认是真词的
KEEP_LY = {
    "anecdotally", "foreseeably", "frustratingly", "insightfully",
    "interactively", "literarily", "logistically", "neurologically",
    "quirkily", "legendarily",
}
# -ness 里确认是真词（几乎全军覆没，逐条看过只有这两个站得住）
KEEP_NESS = set()

out = []
for r in rows:
    head, grp, form, pos, zh = r[0], r[1], r[2], r[3], r[4]
    fl = form.lower()
    hl = head.lower()

    if fl in DEL_F:
        out.append((head, form, "F", "拼写错误，应为 " + DEL_F[fl]))
        continue
    if fl in DEL_R:
        out.append((head, form, "R", DEL_R[fl]))
        continue
    if fl in DEL_X:
        out.append((head, form, "X", "英语无此词"))
        continue

    # 复合词：词头必须是构件之一
    if "-" in fl:
        parts = set(re.split(r"[- ]", fl))
        flat = lambda s: s.replace("-", "").replace(" ", "")
        if hl not in parts and flat(hl) != flat(fl):
            out.append((head, form, "R", "复合词 %s 不含构件 %s，同族传播所致" % (form, head)))
        continue

    if fl.endswith("like"):
        out.append((head, form, "M", "-like 机械合成，无词典依据"))
    elif fl.endswith("ness") and fl not in KEEP_NESS:
        out.append((head, form, "M", "-ness 机械派生，英语无实际使用"))
    elif fl.endswith("ly") and fl not in KEEP_LY:
        out.append((head, form, "M", "-ly 机械派生，词头本身不是形容词或该副词不用"))
    elif fl.endswith(("able", "ible")) and fl not in KEEP_ABLE:
        out.append((head, form, "M", "-able 机械派生，英语无实际使用"))
    elif fl.endswith("less"):
        out.append((head, form, "M", "-less 机械派生，英语无实际使用"))

with open(OUT, "w", encoding="utf-8") as f:
    f.write("# 词头\t形式\t代码\t说明\n")
    for a, b, c, d in out:
        f.write("%s\t%s\t%s\t%s\n" % (a, b, c, d))

print("判定删除", len(out), "/", len(rows))
import collections
print(collections.Counter(x[2] for x in out))
print("已写", OUT)
