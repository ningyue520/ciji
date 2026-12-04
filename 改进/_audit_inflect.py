# -*- coding: utf-8 -*-
"""屈折变化合规审计 v2
关键改动：
  1. 表头不再当数据（按列数判定：名词2列/比较级3列/动词6列）
  2. 词性判断与生成脚本解耦：另写一套解析，并单独统计「释义根本没标词性」的词
  3. 规则变形用第二实现复算
  4. 不可数名词分级：硬不可数 / 可转义（有复数但少见）
用法：python 改进/_audit_inflect.py
"""
import re, glob, collections

# ---- 生成器的「预期不给」名单 ----
# 审计二是想发现「该给却没给」，但生成器按教材和词性主动跳过一批词
# （绝对值形容词、无比较级副词、国籍词、副词误收的名词）。
# 这些如果不在审计里认下来，【2】段永远会挂着一串假报，人也就懒得看了。
import importlib.util as _ilu
_gs = _ilu.spec_from_file_location("_gi", r"D:/软件实现/单词记忆软件/改进/_gen_inflect.py")
_gi = _ilu.module_from_spec(_gs)
_gs.loader.exec_module(_gi)
EXPECT_NO_COMP = (set(_gi.ABSOLUTE_ADJ) | set(_gi.ADV_NO_COMP)
                  # ⚠ 2026-10-25：句子副词 / 连接副词 / 程度副词（actually、probably、
                  #   similarly、completely、slightly…）本来就不该有比较级。生成器已拦，
                  #   审计这边不认就会一直挂着 72 条假报「比较级真缺」。
                  | set(_gi.ADV_NO_COMP_LY)
                  | set(_gi.SUPERLATIVE_HEADS) | set(_gi.PROPER_ADJ)
                  | set(_gi.IRREG_COMP))
EXPECT_NO_NOUN = set(_gi.ADV_NO_NOUN)
EXPECT_NO_VERB = set(_gi.NOT_A_LEMMA)
# 生成器的块级排除表：{词头小写: {块名}}，块名 ∈ verb/pl/comp/all
_EXCL = _gi.load_excl()

BASE = r"D:/软件实现/单词记忆软件/拓展/00_基础词条/00_基础词条_全量.md"
INFDIR = r"D:/软件实现/单词记忆软件/拓展/05_屈折变化"

# ---- 独立词性解析（不复用生成脚本的 POS_RE） ----
TAG_PAT = re.compile(r"(?<![A-Za-z])(n|v|vt|vi|adj|adv|a|prep|pron|conj|interj|num|art|aux|abbr|pl|int)\.", re.I)


def first_pos_of(mean):
    """释义里第一个出现的词性标记（用 TAG_PAT 独立解析，不复用生成脚本）"""
    m = TAG_PAT.search(mean or "")
    if not m:
        return None
    g = m.group(1).lower()
    if g in ("vi", "vt", "aux"):
        return "v"
    if g == "a":
        return "adj"
    return "n" if g == "pl" else g


def poss_of(mean):
    s = set()
    for g in TAG_PAT.findall(mean):
        g = g.lower()
        if g in ("vt", "vi", "aux"):
            g = "v"
        if g == "a":
            g = "adj"
        if g == "pl":
            g = "n"
        s.add(g)
    return s


def parse_base():
    out = {}
    for line in open(BASE, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#") or not line.strip():
            continue
        p = line.split("|")
        if len(p) < 5:
            continue
        w = p[0].strip()
        if not re.fullmatch(r"[A-Za-z][A-Za-z'\-\. ]*", w):
            continue
        d = out.setdefault(w, {"mean": p[4].strip(), "poss": set()})
        d["poss"] |= poss_of(p[4])
    return out


def parse_inflect():
    """返回 (word, kind, flag, cells) —— 只认真数据行"""
    rows = []
    for path in sorted(glob.glob(INFDIR + "/*.md")):
        txt = open(path, encoding="utf-8").read()
        for blk in re.split(r"^## ", txt, flags=re.M)[1:]:
            lines = blk.split("\n")
            head = lines[0].split("　")[0].strip()
            kind = flag = None
            for ln in lines[1:]:
                m = re.match(r"^\*\*(.+?)\*\*〔(.+?)〕", ln)
                if m:
                    kind, flag = m.group(1).strip(), m.group(2).strip()
                    continue
                if not ln.startswith("|") or not kind:
                    continue
                c = [x.strip() for x in ln.strip("|").split("|")]
                if set("".join(c)) <= set("-: "):
                    continue          # 分隔行
                need = {"名词复数": 2, "比较级 · 最高级": 3, "动词三态": 5}[kind]
                if len(c) != need:
                    continue          # 表头（列名与数据同宽，靠首列已排除）
                if c[0] in ("单数", "原级", "原形"):
                    continue
                rows.append((head, kind, flag, c))
                kind = None
    return rows


# ---------------- 独立第二实现 ----------------
def syl(w):
    l = w.lower()
    if l.endswith("e") and not l.endswith(("le", "ee", "ye", "oe")):
        l = l[:-1]
    return max(1, len(re.findall(r"[aeiouy]+", l)))


def dbl(w):
    l = w.lower()
    if len(l) < 3 or l[-1] in "wxy":
        return False
    return (l[-2] in "aeiou") and (l[-1] not in "aeiou") and (l[-3] not in "aeiou") and syl(l) == 1


def exp_past(w):
    l = w.lower()
    if l.endswith("e"): return w + "d"
    if l.endswith("y") and l[-2] not in "aeiou": return w[:-1] + "ied"
    if dbl(w): return w + l[-1] + "ed"
    return w + "ed"


def exp_ing(w):
    l = w.lower()
    if l.endswith("ie"): return w[:-2] + "ying"
    if l.endswith("e") and not l.endswith("ee"): return w[:-1] + "ing"
    if dbl(w): return w + l[-1] + "ing"
    return w + "ing"


def exp_3rd(w):
    l = w.lower()
    if l.endswith(("s", "x", "z", "ch", "sh", "o")): return w + "es"
    if l.endswith("y") and l[-2] not in "aeiou": return w[:-1] + "ies"
    return w + "s"


def exp_plural(w):
    l = w.lower()
    if l.endswith(("s", "x", "z", "ch", "sh")): return w + "es"
    if l.endswith("y") and l[-2] not in "aeiou": return w[:-1] + "ies"
    return w + "s"


# 硬不可数：加了复数就是错
HARD_UNCOUNT = set("""advice furniture information equipment homework housework knowledge
baggage luggage clothing machinery poetry jewelry jewellery software hardware feedback
evidence research news music weather progress traffic rubbish garbage trash
happiness sadness anger courage patience honesty wealth health strength
bread rice money sugar salt wool cotton scenery transport electricity""".split())
# 可转义：日常可数/有固定复数用法，加了不算错（仅提示）
SOFT_UNCOUNT = set("""water air milk coffee tea juice oil gas glass paper wood iron gold silver
light heat ice steam smoke dust sand soil meat fish chicken beef pork blood
oxygen hydrogen carbon nitrogen rain snow wind fire land space time work
beauty silence danger difficulty experience business industry""".split())


def main():
    base = parse_base()
    rows = parse_inflect()
    print("基础词条 %d 词｜屈折数据行 %d" % (len(base), len(rows)))

    kinds = collections.Counter(r[1] for r in rows)
    flags = collections.Counter((r[1], "不规则" in (r[2] or "")) for r in rows)
    print("表类型:", dict(kinds))
    print("不规则:", {k[0]: v for k, v in flags.items() if k[1]})

    # ---- 1 释义无词性标注 ----
    noposs = [w for w, d in base.items() if not d["poss"]]
    print("\n【1】释义里完全没有词性标注：%d 词" % len(noposs))
    print("   ", " ".join(noposs[:40]), "..." if len(noposs) > 40 else "")

    # ---- 2 该有却没有 ----
    have = collections.defaultdict(set)
    for w, k, f, c in rows:
        have[w].add(k)
    miss = collections.defaultdict(list)
    for w, d in base.items():
        p = d["poss"]
        lw = w.lower()
        # 生成器按 改进/_inflect_exclude.txt 故意不给的块，不算「该有却没有」。
        # 不加这一步，删掉一个不该有复数表的名词，审计就会把它报成「缺复数」——
        # 口径错了，修完数据反而挂一串假报。
        skip = _EXCL.get(lw, set())
        if "n" in p and "名词复数" not in have[w] and lw not in EXPECT_NO_NOUN \
                and "pl" not in skip and "all" not in skip:
            miss["名词复数"].append(w)
        if "v" in p and "动词三态" not in have[w] and lw not in EXPECT_NO_VERB \
                and "verb" not in skip and "all" not in skip:
            miss["动词三态"].append(w)
        if (p & {"adj", "adv"}) and "比较级 · 最高级" not in have[w] \
                and lw not in EXPECT_NO_COMP \
                and "comp" not in skip and "all" not in skip:
            miss["比较级"].append(w)
    print("\n【2】按释义词性判断，该有却没有")
    for k in ("名词复数", "动词三态"):
        v = miss[k]
        print("   %s 缺 %d：%s" % (k, len(v), " ".join(v[:20]) + ("…" if len(v) > 20 else "")))
    # 比较级要分两类：首义就是形容词的是「真缺」；首义是名/动、形义只是
    # 「…的」式定语形容词（American / assistant / advance）本身没有比较级，
    # 生成器按闸门②主动跳过，属预期。
    real, denom = [], []
    for w in miss["比较级"]:
        fp = first_pos_of(base[w]["mean"])
        (real if fp in ("adj", "adv") else denom).append(w)
    # 生成器明确不给比较级的不算缺（教材「不具有比较级」17 词等）
    real = [w for w in real if w.lower() not in EXPECT_NO_COMP]
    print("   比较级 缺 %d：其中首义即形/副的真缺 %d 个%s；"
          "首义是名/动的定语形容词 %d 个（预期跳过）"
          % (len(miss["比较级"]), len(real),
             "（" + " ".join(real[:20]) + "）" if real else "",
             len(denom)))

    # ---- 3 有表但词性不符 ----
    print("\n【3】有表但释义里没有对应词性")
    b1 = [(w, base[w]["mean"][:34]) for w, k, f, c in rows
          if k == "名词复数" and "n" not in base.get(w, {"poss": set()})["poss"]]
    b2 = [(w, base[w]["mean"][:34]) for w, k, f, c in rows
          if k == "动词三态" and "v" not in base.get(w, {"poss": set()})["poss"]]
    b3 = [(w, base[w]["mean"][:34]) for w, k, f, c in rows
          if k == "比较级 · 最高级" and not (base.get(w, {"poss": set()})["poss"] & {"adj", "adv"})]
    for nm, b in (("名词复数表但无 n.", b1), ("动词三态表但无 v.", b2), ("比较级表但无形/副", b3)):
        print("   %s：%d" % (nm, len(b)))
        for x in b[:15]:
            print("       ", x)

    # ---- 4 规则复算 ----
    print("\n【4】标记『规则』的，独立复算比对")
    # 只对「纯常规」词严格复算：词尾落在 -f/-fe/-o/-man/-is/-um/-us/-on/-a/-ex、
    # 或需要双写末辅音的，属于特殊类，由 _audit_forms_detail.py 逐条列出供人工核对。
    # 否则第二实现（只会 -s/-es/-ies 与 -ed/-ing）会把正确的 special 变换全报成错。
    SPECIAL_TAIL = ("f", "fe", "o", "man", "is", "um", "us", "on", "a", "ex", "ix",
                    "ouse", "z", "s", "x", "ch", "sh", "y")

    def is_special(w):
        l = w.lower()
        # qu + 元音 + 辅音（quit / quiz / squat）：拼写像双元音、读音是单元音，仍需双写
        if l in {"quit", "quiz", "squat"}:
            return True
        # -l 结尾英式双写、美式单写，两可都合法：dial→dialled/dialed、
        # equal→equalled/equaled、fuel→fuelled/fueled、travel→travelled/traveled
        if l.endswith("l"):
            return True
        # 重音在末的多音节词（equip→equipped / prefer→preferred），第二实现不懂
        if l in _gi.POLY_DOUBLE:
            return True
        if l.endswith(SPECIAL_TAIL):
            return True
        # 单音节 CVC（stop→stopped）或多音节重音在末（admit→admitted）
        return bool(re.search(r"[^aeiou][aeiou][bcdfgklmnprstvz]$", l))

    bad, skipped = [], 0
    for w, k, f, c in rows:
        if f and f.strip() != "规则":
            continue
        if is_special(w):
            skipped += 1
            continue
        if k == "名词复数":
            if c[0] != w: bad.append((w, "单数列≠词头", c)); continue
            e = exp_plural(c[0])
            if e != c[1]: bad.append((w, "复数应为 %s" % e, c[1]))
        elif k == "动词三态":
            if c[0] != w: bad.append((w, "原形≠词头", c)); continue
            for idx, e, nm in ((1, exp_past(w), "过去式"), (2, exp_past(w), "过去分词"),
                               (3, exp_ing(w), "现在分词"), (4, exp_3rd(w), "三单")):
                if c[idx] != e: bad.append((w, "%s应为 %s" % (nm, e), c[idx]))
        elif k == "比较级 · 最高级":
            if c[0] != w: bad.append((w, "原级≠词头", c)); continue
    print("   不符 %d 条（另有 %d 条属特殊变换类，见 _audit_forms_detail.py）" % (len(bad), skipped))
    for x in bad[:50]:
        print("       ", x)

    # ---- 5 不可数被加复数 ----
    # ⚠ 只报「复数格真的填了词」的。标成「—（不可数…）」的本来就是对的，
    #   原先不分青红皂白全报，46 条正确数据被挂成「确认为错」。
    hard = [(w, c[1]) for w, k, f, c in rows
            if k == "名词复数" and w.lower() in HARD_UNCOUNT and not c[1].startswith("—")]
    soft = [(w, c[1]) for w, k, f, c in rows
            if k == "名词复数" and w.lower() in SOFT_UNCOUNT and not c[1].startswith("—")]
    print("\n【5】不可数名词却给了复数")
    print("   硬不可数（确认为错）%d：%s" % (len(hard), ", ".join("%s→%s" % x for x in hard)))
    print("   可转义（有复数用法，留着也行）%d：%s" % (len(soft), ", ".join("%s→%s" % x for x in soft[:30])))


if __name__ == "__main__":
    main()
