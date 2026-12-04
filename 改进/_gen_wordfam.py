# -*- coding: utf-8 -*-
"""
生成「派生词 · 同根词族（word family）」md 数据。

模型：词族（word family）。我（AI）审校的词族源数据 + 库内同根交叉，
合成「父 → 派生成员」的边；再反推兄弟关系，使族内成员互相可见。
每个词条都出条目，确无派生的写「已检查：无常见派生词」。

用法：
  python _gen_wordfam.py all --i-know-this-wipes-06   跑全部 138 个分片（须带确认参数）
  python _gen_wordfam.py A --i-know-this-wipes-06     只跑 A_ 开头的分片
  python _gen_wordfam.py A --only-hit --i-know-this-wipes-06   只输出有派生的词条（调试用）

⚠⚠ 防误触闸门（2026-11-17 加）：
  本脚本一运行会**先清空 拓展/06_派生词/ 整个目录**，而那里有 115 个文件、
  6000 多行是后来人工后处理修出来的、还没提交进 git。误跑 = 全部冲掉且难恢复。
  所以现在必须显式带 --i-know-this-wipes-06 参数才会真正运行；不带则直接退出。
  交接文档 112 号也写明「绝不重跑」。真要重跑前，先把 06_派生词/ 的修正提交 git。
"""
import re, os, sys, glob, datetime

# ---- 防误触闸门：不带确认参数立即退出，绝不走到清空目录那一步 ----
_GATE = "--i-know-this-wipes-06"
if __name__ == "__main__" and _GATE not in sys.argv:
    sys.stderr.write(
        "\n[拒绝运行] _gen_wordfam.py 会先清空 拓展/06_派生词/（115 个文件、6000+ 行未提交的人工修正）。\n"
        "          确定要重跑，请显式加参数：\n"
        "              python _gen_wordfam.py all --i-know-this-wipes-06\n"
        "          重跑前务必先把 06_派生词/ 的修正提交 git。详见交接文档 112。\n\n"
    )
    sys.exit(2)

ROOT = r"D:/软件实现/单词记忆软件"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fam_level import relation, affix_of, sibling_worth   # noqa: E402

BASE = os.path.join(ROOT, "拓展/00_基础词条/00_基础词条_全量.md")
FAMDIR = os.path.join(ROOT, "改进/词族源数据")
OUTDIR = os.path.join(ROOT, "拓展/06_派生词")
EXCL = os.path.join(ROOT, "改进/_fam_exclude.txt")

# 被判定「不值得作为同根词展示」而丢弃的边，供 main 写进回收站
DROPPED = []

_INF_CACHE = {}


def _inflect_set(word):
    """某个词的全部屈折形式（小写）。同根词组里再列一遍 plateaus / potatoes
    纯属重复，屈折表已经写过了。"""
    w = word.lower()
    if w in _INF_CACHE:
        return _INF_CACHE[w]
    s = set()
    try:
        import _gen_inflect as gi
        pl, _ = gi.noun_plural(w)
        if pl and pl not in ("—", ""):
            s.add(pl.lower())
        past, pp, ing, third, _ = gi.verb_forms(w)
        for x in (past, pp, ing, third):
            if x:
                s.add(str(x).lower())
    except Exception:
        pass
    _INF_CACHE[w] = s
    return s


def _is_inflect(head, form):
    return form.lower() in _inflect_set(head)


def load_excl():
    """伪词排除表：派生形式就是本词屈折形式、且英语里没有独立用法的行。

    ⚠ 判据是「英语里存不存在这个形式」，不是「是不是 -ing/-ed 结尾」也不是
      「中文像不像原词」。两条错误路子的教训：
        · 按词尾判 → building 建筑物 / advanced 高级的 / stunned 震惊的 会被一起删掉，
          它们是词典单列的分词形容词，正经派生。
        · 按中文相似度判 → season→seasoned 中文完全不像（该留），ally→leagued
          中文也不像（该删），这个信号方向随机，判不干净。
      所以这条线只能人工过，2640 行判掉 977 行，表在 改进/_fam_exclude.txt。
      要改判据请改那张表，别在这个文件里加例外。
    """
    s = set()
    if not os.path.exists(EXCL):
        return s
    for ln in open(EXCL, encoding="utf-8"):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        c = ln.split("\t")
        if len(c) >= 2:
            s.add((c[0].strip().lower(), c[1].strip().lower()))
    return s

POS_RE = re.compile(r"\b(n|v|vi|vt|a|adj|adv|prep|pron|conj|int|num|art|abbr)\.", re.I)
POS_LABEL = {"n": "n.", "v": "v.", "adj": "adj.", "adv": "adv.", "prep": "prep.",
             "pron": "pron.", "conj": "conj.", "int": "int.", "num": "num."}
SHORT2POS = {"n": "n", "v": "v", "a": "adj", "adj": "adj", "adv": "adv"}
GROUP_ORDER = ["root", "n", "v", "adj", "adv"]
GROUP_TITLE = {"root": "词根 · 词基", "n": "名词", "v": "动词", "adj": "形容词",
               "adv": "副词", "neg": "否定 · 反义", "sib": "同根词"}

# 词性订正表（2026-11-12 用户拍板，从源头改）。
# 根因：load_app_corpus() 只取 App 词库第一条义项的 text 当 meanings，
# 不少词第一条是「/」占位或纯中文，first_pos_of() 取不到词性，
# 自动交叉补录就走 `or "n"` 兜底，把副词/动词/形容词一律写成 n.。
# 通用兜底牵一发动全身（重跑会把已经人工修对的 addressable adj. 又改回 n.），
# 所以这里只显式钉死这 5 个确凿的词；下次全量生成会自动应用。
POS_FIX = {
    "usually": "adv",        # 主词库 adv. 通常, 大抵；fam_U.md 也写 adv
    "destination": "n",      # 主词库 / 基础词条 / fam_D.md 全是 n.
    "abbreviate": "v",       # abbreviation 的词根，动词
    "calibrate": "v",        # 主词库 v. 校准；标定
    "easterly": "adj",       # 向东的；主词库首义项 adj.（text 是「/」脏占位）
}

# 这些关系本来就不是「词缀派生」，但确实是本词家族的一部分：
#   合成词（home + work）、拼写变体（organise / organize）、缩略（ad = advertisement）
# 即使层级判据说「不是派生」，也留在原词性组里，照实写构词。
KEEP_IN_FAMILY = {"复合", "合成", "异写", "英式拼写", "全称", "省略", "变体",
                  "美式拼写", "旧拼法", "现代拼法", "缩略", "缩写",
                  "不规则", "复数", "单数", "短语"}

# 否定 / 反义 / 对抗前缀（归入单独一组，需命中词根才算）
NEG_PREFIXES = ["un", "in", "im", "il", "ir", "dis", "non", "mis",
                "anti", "counter", "de", "ab", "mal", "pseudo"]

# 强语义前缀：加在词根上不改变词根本义，即使中文无共同字也保留
STRONG_PREFIXES = {"re", "un", "dis", "mis", "non", "anti", "over", "under",
                   "pre", "post", "co", "inter", "counter", "super", "sub",
                   "out", "de", "fore", "self", "cross", "semi", "multi"}

# 已确认的假派生黑名单（形似非同根）
FALSE_DERIV = {"career", "caress", "busy", "read", "beer", "ample", "apply"}

VOWELS = set("aeiou")

SUFFIXES = [
    "ability", "ibility", "ically", "ation", "ition", "ution", "fully", "lessly",
    "iveness", "lessness", "fulness", "wards", "ward", "wise", "ship", "hood",
    "ness", "ment", "tion", "sion", "ance", "ence", "ancy", "ency", "ible",
    "able", "ical", "ism", "ity", "ility", "ivity", "ize", "ise", "ify", "ate",
    "ative", "atory", "ious", "eous", "ish", "ern", "ary", "dom", "age", "ure",
    "ant", "ent", "eer", "ics", "ess", "ually", "ual", "ally",
    "ion", "ive", "ous", "ful", "less", "ist",
    "er", "or", "al", "en", "th", "cy", "ry", "ly", "y", "fy", "ic",
]
SUFFIXES = list(dict.fromkeys(SUFFIXES))

PREFIXES = ["re", "un", "in", "im", "il", "ir", "dis", "en", "em", "over", "under",
            "pre", "post", "anti", "non", "mis", "co", "de", "sub", "super", "inter",
            "trans", "semi", "multi", "bi", "micro", "macro", "out", "up", "down",
            "fore", "self", "cross", "mid", "ultra", "extra", "vice", "ex", "counter"]

BLOCK_BASES = {"ass", "arse", "damn", "hell", "fuck", "shit", "cock", "dick", "sex", "tit", "fag"}

CJK = re.compile(r"[\u4e00-\u9fff]")


def is_vowel(c):
    return c.lower() in VOWELS


def try_suffix_variants(base):
    out = []
    b = base.lower()
    for s in SUFFIXES:
        out.append((b + s, "-" + s))
        if b.endswith("e"):
            out.append((b[:-1] + s, "-" + s))
        if b.endswith("y") and len(b) > 1 and not is_vowel(b[-2]):
            out.append((b[:-1] + "i" + s, "-" + s))
        if len(b) >= 3 and b[-1] not in "wxy" and is_vowel(b[-2]) and not is_vowel(b[-1]) and not is_vowel(b[-3]):
            out.append((b + b[-1] + s, "-" + s))
    return out


def detect_pos(meanings):
    poss = set()
    for seg in re.split(r"[；;]", meanings):
        for mm in POS_RE.findall(seg):
            g = mm.lower()
            if g in ("vi", "vt"):
                g = "v"
            elif g == "a":
                g = "adj"
            poss.add(g)
    return poss


def first_pos_of(meanings):
    segs = [s.strip() for s in re.split(r"[；;]", meanings) if s.strip()]
    if not segs:
        return ""
    m = POS_RE.match(segs[0])
    if not m:
        return ""
    g = m.group(1).lower()
    if g in ("vi", "vt"):
        return "v"
    return "adj" if g == "a" else g


def clean_mean(meanings, n=0):
    segs = [s.strip() for s in re.split(r"[；;]", meanings) if s.strip()]
    if not segs:
        return ""
    s = re.sub(r"^[a-z]+\./", "", segs[0])
    s = re.sub(r"^[a-z]+\.", "", s).strip()
    if n and len(s) > n:
        s = s[:n] + "…"
    return s


def related(zh_a, zh_b):
    sa = set(CJK.findall(zh_a))
    sb = set(CJK.findall(zh_b))
    if not sa or not sb:
        return True
    return bool(sa & sb)


def accept_relation(word, rel, kind, zh_a, zh_b, cand=""):
    """放行规则：语义相关直接过；否则后缀需 ≥3 字母、前缀需在强语义表内。"""
    if cand and cand.lower() in FALSE_DERIV:
        return False
    if related(zh_a, zh_b):
        return True
    if kind == "suffix":
        return len(rel) - 1 >= 3
    return rel.rstrip("-") in STRONG_PREFIXES


# ---------------- 基础词条 ----------------
def parse_base(path):
    sections, cur = {}, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("## "):
                m = re.match(r"##\s+(\S+)", line)
                if m:
                    cur = m.group(1)
                    sections[cur] = []
                continue
            if not cur or not line.strip() or line.startswith("#") or line.startswith(">"):
                continue
            p = line.split("|")
            if len(p) < 5:
                continue
            w = p[0].strip()
            if not w or not re.match(r"^[A-Za-z]", w):
                continue
            sections[cur].append((w, p[1].strip(), p[3].strip(), p[4].strip(), detect_pos(p[4])))
    return sections


# ---------------- 我审校的词族源数据 ----------------
def parse_fam():
    """格式：词头:派生 词性 中文 构词;派生 词性 中文 构词
    例：act:action n 行动 -ion;active a 活跃的 -ive;inactive a 不活跃的 in-否定
    """
    data = {}
    if not os.path.isdir(FAMDIR):
        return data
    for path in sorted(glob.glob(os.path.join(FAMDIR, "*.md"))):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#") or line.startswith(">") or ":" not in line:
                continue
            head, rest = line.split(":", 1)
            head = head.strip().lower()
            items = []
            for seg in rest.split(";"):
                seg = seg.strip()
                if not seg:
                    continue
                parts = seg.split()
                if len(parts) < 3:
                    continue
                dw = parts[0].strip()
                dpk = parts[1].strip().lower().rstrip(".")
                # 词性必须是已知标记，否则说明这段是多词短语（in the midst of 等），丢弃
                if dpk not in SHORT2POS:
                    continue
                zh = parts[2].strip()
                # 中文列若仍是纯英文，说明解析错位，丢弃
                if re.fullmatch(r"[A-Za-z'.,!?]+", zh):
                    continue
                rel = parts[3].strip() if len(parts) > 3 else ""
                # 「同义」不是构词派生（outset→start 之类），剔除
                if "同义" in rel:
                    continue
                # 派生词必须是合法单词（允许连字符），不带撇号、不含空格
                if not re.fullmatch(r"[A-Za-z][A-Za-z\-]*", dw):
                    continue
                # 两字母及以下的只保留真实缩略/拼写变体（ad/ax/dr/hq），
                # 其余 on/up/as/ox 之类一律丢弃
                if len(dw) < 3 and rel not in ("缩略", "缩写", "美式拼写", "变体",
                                               "旧拼法", "现代拼法", "复数", "-s", "-es"):
                    continue
                dp = SHORT2POS[dpk]
                items.append((dw, dp, zh, rel))
            if items:
                data.setdefault(head, []).extend(items)
    return data


# ---------------- 构词关系类型判定 ----------------
# 非「词缀派生」的关系：只表示同族/组成/拼写变体，不参与兄弟互传
# ⚠ 2026-10-25 补入 近义 / 对应 / 同根异写 —— 这几个标签原先被默认当成 "affix"，
#   于是 aunt 与 uncle、royal 与 king 之间互传兄弟词，把不相干的词拉进同一族。
#   拼写变体类（异写 / 英式拼写 / 全称 / 省略）必须继续传播：
#   organise 的兄弟词要能看到 organization，否则「异写」这一族的派生就断了。
NON_AFFIX_REL = {"词根", "同根", "同根异写", "合成", "复合", "缩略", "缩写", "变体",
                 "美式拼写", "旧拼法", "现代拼法", "不规则", "复数", "单数",
                 "短语", "同义", "近义", "对应",
                 # ⚠ 2026-10-25：反义词原先被当成词缀派生，会跟着共享兄弟 ——
                 #   fam_O 里 `open: …;close v 关闭 反义` 一句，就让 close 的族里
                 #   长出 opener / opening / openly / openness 四行（101 条错族的大头）。
                 #   反义/近义只是语义对照，绝不能再往外传兄弟。
                 "反义"}
PREFIX_SET = set(PREFIXES) | set(NEG_PREFIXES) | set(STRONG_PREFIXES) | {
    "up", "down", "with", "with-", "a", "be", "en", "em", "mid", "half", "step", "god"}


def rel_kind(rel):
    """判定构词关系类型：affix=词缀派生（可共享兄弟） / compound=合成 / other=其他"""
    r = (rel or "").strip()
    if not r:
        return "other"
    if r.startswith("-") or r.endswith("否定"):
        return "affix"
    if "+" in r:
        pre = r.split("+")[0].rstrip("-").lower()
        return "affix" if pre in PREFIX_SET else "compound"
    if r in NON_AFFIX_REL:
        return "other"
    # 拼写变体（异写 / 英式拼写 / 全称 / 省略 …）与词缀派生一样共享兄弟词
    return "affix"


# ---------------- 明确挂错族的边（2026-10-25 复核）----------------
# 判据：派生词去掉后缀得到的真实词干在 7181 库内、与词头公共前缀=0、且无 3 字重叠
#       → 必属另一词族。绝大多数是**反义词**被写进同族（latter/former、outer/inner、
#       old/elderly、individual/collective），另有同类并列（mouthful/handful）。
#       Oxford word family 盒子不收反义词；放这儿只会让学习者把词族和反义搞混。
# 清单来源：改进/权威核对表/fix_deriv_wrongfam.tsv（101 条，逐条人工核过）
BAD_EDGE = set()
_p = os.path.join(ROOT, "改进/权威核对表/fix_deriv_wrongfam.tsv")
if os.path.exists(_p):
    for _line in open(_p, encoding="utf-8"):
        _s = _line.rstrip("\n")
        if not _s.strip() or _s.startswith("#"):
            continue
        _c = _s.split("\t")
        if len(_c) >= 2:
            BAD_EDGE.add((_c[0].strip().lower(), _c[1].strip().lower()))


# ---------------- 组装 ----------------
def build_families(sections, fam_data, corpus):
    """返回 {词头: {派生词小写: (原形, 词性, 中文, 构词, 来源)}}"""
    # parent -> children 边
    edges = {}

    # 1) 我审校的数据
    for head, items in fam_data.items():
        for dw, dp, zh, rel in items:
            # 来源判定：派生词在本词典语料内 → 「词典」（零幻觉）；语料外 → 「AI整理」
            src = "词典" if dw.lower() in corpus else "AI整理"
            if (head.lower(), dw.lower()) in BAD_EDGE:
                continue          # 明确挂错族的边，从源头就不建
            if rel.strip() == "反义":
                # 反义词不是同根词（male/female、latitude/longitude、maximum/minimum）
                # 「词形家族」里放反义词只会让学习者误以为它们同源；
                # 反义对照已经在「近义词辨析」的反档里有了。
                continue
            edges.setdefault(head, {}).setdefault(dw.lower(), (dw, dp, zh, rel, src))

    # 2) 库内同根交叉（补充）
    for _, words in sections.items():
        for w, ph, tg, mn, ps in words:
            wl = w.lower()
            if wl in BLOCK_BASES:
                continue
            # 词头太短（f / mr. / ms. 等）不做自动交叉，否则会拿后缀拼出 fancy/fence/fist 这类假派生
            if len(wl) < 3 or not wl.isalpha():
                continue
            zh_w = clean_mean(mn)
            for cand, rel in try_suffix_variants(wl):
                if cand == wl or cand not in corpus:
                    continue
                if len(cand) < 4 or len(cand) - len(wl) < 2:
                    continue
                if (wl, cand) in BAD_EDGE:
                    continue
                w2, ph2, tg2, mn2, ps2 = corpus[cand]
                zh2 = clean_mean(mn2)
                if not accept_relation(wl, rel, "suffix", zh_w, zh2, cand):
                    continue
                p = first_pos_of(mn2) or ("v" if "v" in ps2 else "n")
                edges.setdefault(wl, {}).setdefault(cand, (w2, p, zh2, rel, "词典"))
            for pre in PREFIXES:
                cand = pre + wl
                if cand == wl or cand not in corpus:
                    continue
                # ⚠ 这一步以前没查 BAD_EDGE，导致黑名单只对人工审校的数据生效。
                # 而「后缀够长就放行 / 强前缀就放行」恰恰是自动交叉最会出错的出口：
                # sole→solution（sol + ution）、late→relate（re + late）全从这里漏进去。
                if (wl, cand) in BAD_EDGE:
                    continue
                w2, ph2, tg2, mn2, ps2 = corpus[cand]
                zh2 = clean_mean(mn2)
                if not accept_relation(wl, pre, "prefix", zh_w, zh2, cand):
                    continue
                p = first_pos_of(mn2) or ("v" if "v" in ps2 else "n")
                edges.setdefault(wl, {}).setdefault(cand, (w2, p, zh2, pre + "-", "词典"))

    # 3) 反推兄弟：X 的派生里有 W → W 的家族加入 X 及 X 的其他派生
    parents = {}
    for parent, children in edges.items():
        for c in children:
            parents.setdefault(c, []).append(parent)

    fam = {}
    for parent, children in edges.items():
        tgt0 = fam.setdefault(parent, {})
        for k, v in children.items():
            tgt0.setdefault(k, v)
        for c, cval in children.items():
            tgt = fam.setdefault(c, {})
            pform = corpus[parent][0] if parent in corpus else parent
            if c in corpus:
                tgt.setdefault(parent, (pform, "", "", "词根", "词典" if parent in corpus else "AI整理"))
            # 只有靠「词缀派生」入族的词才共享兄弟；
            # 合成词（home+work）与组成成分（rain/bow）不再向外传播兄弟，避免跨族噪音
            if rel_kind(cval[3]) == "affix":
                for c2, val in children.items():
                    if c2 != c:
                        tgt.setdefault(c2, val)

    # 4) 统一清洗：剔除自指、非法词形、超短词、以及语料外的高风险生造组合
    #    （guitar-like / jupiter-like 之类临时拼的复合形容词）
    FAKE_SUFFIX = ("-like", "-minded", "-sized", "-edged", "-wise", "-fold",
                   "-oriented", "-based", "-free", "-proof", "-dominated",
                   "-strung", "-looking", "-style", "-type")
    clean = {}
    for h, mem in fam.items():
        d2 = {}
        for k, v in mem.items():
            kl = k.lower()
            if kl == h:
                continue
            if (h.lower(), kl) in BAD_EDGE:
                continue      # 兄弟传播带过来的错族边
            if str(v[3]).strip() == "反义":
                continue      # 反义词不进词形家族（见表头注释）
            if not re.fullmatch(r"[a-z][a-z\-]*", kl) or len(kl) < 3:
                continue
            if kl not in corpus and kl.endswith(FAKE_SUFFIX):
                continue
            d2[k] = v
        if d2:
            clean[h] = d2

    # 5) 层级判定：把「兄弟」从本词的派生命中摘出去（用户 2026-10-25 报的核心问题）
    #    actually 的家族里躺着 act / action / activity / actor / actress —— 它们是 act 的
    #    派生，跟 actually 是兄弟，不是 actually 的派生。挂在本词名下、还标着「-ion」，
    #    等于宣称「actually 加 -ion 得到 action」。判据见 改进/_fam_level.py。
    #    兄弟不删，改挂到「同根词」组：信息还在，但不再冒充本词的派生。
    fam, sib = {}, {}
    for h, mem in clean.items():
        keep, sibs = {}, {}
        for k, v in mem.items():
            rel = str(v[3] or "").strip()
            r = relation(h, k)
            # 词族源数据里派生词可能是小写存的（spanish），所以 relation() 里那条
            # 大小写规则看不到原始写法。这里用 v[0] 的原始写法再兜一次：
            # span→Spanish / franc→France / frank→Frankish 都是拼写巧合，不是派生。
            if r != "sibling" and str(v[0])[:1].isupper() and h[:1].islower():
                r = "sibling"
            if r == "sibling" and rel not in KEEP_IN_FAMILY:
                # 同根词组默认收起，但塞满拼写巧合和复合构件就是纯噪音：
                # football 名下挂 foot / ball 等于告诉学生「足球 = 脚 + 球」。
                # 判据见 _fam_level.sibling_worth，被丢的原样进回收站。
                ok, why = sibling_worth(h, k, corpus, is_inflect=_is_inflect)
                if not ok:
                    DROPPED.append((h, v[0], v[2], why))
                    continue
                sibs[k] = v
                continue
            # 构词列按实际词形差重算（数据里 5000+ 条是硬套后缀的：
            # economy→economic 标「词根」其实 -ic，able→ability 标「-ility」其实 -ity）
            if r == "root":
                aff = "词根"
            else:
                aff = affix_of(h, k) or rel
            keep[k] = (v[0], v[1], v[2], aff, v[4])
        if keep:
            fam[h] = keep
        if sibs:
            sib[h] = sibs
    return fam, sib, edges, parents


def pos_of_member(corpus, word, given):
    if given:
        return given
    if word in corpus:
        p = first_pos_of(corpus[word][3])
        return "adj" if p == "a" else p
    return ""


def group_key(word, pos, rel, stems=()):
    """归组。
    「词根」行单独一组：act / actual 站在 actually 名下是「它的词根」，
      按词性塞进「名词」「形容词」组会让人误以为它们是 actually 的派生。
    「否定·反义」组：必须以否定前缀开头，且去掉前缀后命中本族词根。
    """
    if str(rel or "").strip() == "词根":
        return "root"
    wl = word.lower()
    for p in NEG_PREFIXES:
        if wl.startswith(p) and len(wl) > len(p) + 2:
            stem = wl[len(p):]
            if stem in stems or wl[len(p):].rstrip("e") in stems:
                return "neg"
    return pos if pos in GROUP_ORDER else ""


def render(sections, fam, sib, corpus, only_hit=False):
    os.makedirs(OUTDIR, exist_ok=True)
    excl = load_excl()
    stat = {"files": 0, "words": 0, "hit": 0, "rows": 0, "sib": 0, "excl": 0}
    for name, words in sections.items():
        lines = [f"# 派生词 · {name}\n",
                 f"> 生成日期：{datetime.date.today()}　词数：{len(words)}　"
                 "来源：`词典`=本词典真实词条，`AI整理`=按构词逐词审校，`规则生成`=构词规则推导\n",
                 "---\n"]
        hit = 0
        for w, ph, tg, mn, ps in words:
            wl = w.lower()
            members = fam.get(wl, {})
            rows = []
            for key, (dw, dp, zh, rel, src) in members.items():
                if dw.lower() == wl:
                    continue
                if (wl, dw.lower()) in excl:
                    stat["excl"] += 1
                    continue
                p = pos_of_member(corpus, dw.lower(), dp)
                if not p:
                    # 由后缀兜底
                    if dw.lower().endswith("ly"):
                        p = "adv"
                    elif dw.lower().endswith(("ous", "ful", "less", "ive", "able", "ible", "al", "ic", "ical", "ant", "ent")):
                        p = "adj"
                    else:
                        p = "n"
                p = POS_FIX.get(dw.lower(), p)
                if not zh and dw.lower() in corpus:
                    zh = clean_mean(corpus[dw.lower()][3], 18)
                rows.append((dw, p, zh, rel, src))
            stems = set(members.keys()) | {wl}
            rows = [(group_key(dw, p, rel, stems), dw, p, zh, rel, src) for dw, p, zh, rel, src in rows]
            # 同根词：同源但不是本词的派生，单独一组，不写构词
            sibrows = []
            for key, (dw, dp, zh, rel, src) in (sib.get(wl) or {}).items():
                if dw.lower() == wl:
                    continue
                if (wl, dw.lower()) in excl:
                    stat["excl"] += 1
                    continue
                p = POS_FIX.get(dw.lower(), pos_of_member(corpus, dw.lower(), dp) or "n")
                if not zh and dw.lower() in corpus:
                    zh = clean_mean(corpus[dw.lower()][3], 18)
                sibrows.append(("sib", dw, p, zh, "同根", src))
            if not rows and not sibrows:
                if only_hit:
                    continue
                lines.append(f"## {w}　{ph}　[{tg}]\n")
                lines.append("> 已检查：无常见派生词\n")
                continue
            hit += 1
            stat["rows"] += len(rows)
            stat["sib"] += len(sibrows)
            lines.append(f"## {w}　{ph}　[{tg}]\n")
            if not rows:
                lines.append("> 本词无常见派生词（同根词见下）\n")
            order = GROUP_ORDER + ["neg", "sib"]
            for g in order:
                sub = sorted([r for r in rows + sibrows if r[0] == g], key=lambda x: x[1].lower())
                if not sub:
                    continue
                if g == "sib":
                    lines.append(f"**{GROUP_TITLE[g]}**（同源，但不是本词加词缀变来的）\n")
                else:
                    lines.append(f"**{GROUP_TITLE[g]}**\n")
                lines.append("| 派生词 | 词性 | 中文 | 构词 | 来源 |")
                lines.append("|---|---|---|---|---|")
                for _, dw, p, zh, rel, src in sub:
                    lines.append(f"| {dw} | {POS_LABEL.get(p, p + '.')} | {zh} | {rel} | {src} |")
                lines.append("")
        lines.append("")
        with open(os.path.join(OUTDIR, name + ".md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        stat["files"] += 1
        stat["words"] += len(words)
        stat["hit"] += hit
    return stat


APP_BOOK = os.path.join(ROOT, "下方中文释义版/源码/词库数据.js")


def load_app_corpus(base):
    """App 词库（19582 词）里、基础词条没有的词，补进 corpus。

    2026-10-26 修根因：生成器原来只认基础词条（7178 词），于是 App 认识的真词
    （crux / unblock / unafraid / disagreement …）在生成器里「查无此词」，
    导致 ① 判据 NOTIN 当成非英语词删掉 ② 派生行的「来源」被标成 AI 整理
    ③ 补录的反义词因不在词表而被丢弃。这里把 App 词库并进 corpus 一并判定。
    只补基础词条里没有的，不覆盖已有条目（基础词条带分档标签，优先级更高）。
    """
    import re as _re
    if not os.path.exists(APP_BOOK):
        return base
    txt = open(APP_BOOK, encoding="utf-8").read()
    n = 0
    for m in _re.finditer(r'"word"\s*:\s*"([^"]+)"\s*,\s*"phonetic"\s*:\s*"([^"]*)"\s*,'
                          r'\s*"meanings"\s*:\s*\[\s*\{\s*"pos"\s*:\s*"([^"]*)"\s*,'
                          r'\s*"text"\s*:\s*"([^"]*)"', txt):
        w, ph, pos, zh = m.group(1), m.group(2), m.group(3), m.group(4)
        wl = w.lower()
        if wl in base:
            continue
        base[wl] = (w, ph, "", zh, {pos.rstrip(".")} if pos else set())
        n += 1
    print(f"  corpus 并入 App 词库补充：+{n} 词（共 {len(base)}）")
    return base


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    only_hit = "--only-hit" in sys.argv
    # 先清空输出目录再写：分片文件名带词数，词数一变就会生成新文件名，
    # 旧文件若残留会被编译器重复编译（reservior/st meant to be gone 又冒出来）。
    import shutil as _shutil
    if os.path.isdir(OUTDIR):
        for _fn in os.listdir(OUTDIR):
            _p = os.path.join(OUTDIR, _fn)
            if os.path.isfile(_p):
                os.remove(_p)
            else:
                _shutil.rmtree(_p)
    sections = parse_base(BASE)
    corpus = {w.lower(): (w, ph, tg, mn, ps) for _, ws in sections.items() for w, ph, tg, mn, ps in ws}
    corpus = load_app_corpus(corpus)
    fam_data = parse_fam()
    fam, sib, edges, parents = build_families(sections, fam_data, corpus)

    sel = {k: v for k, v in sections.items() if arg == "all" or k.startswith(arg + "_") or k.startswith(arg)}
    stat = render(sel, fam, sib, corpus, only_hit)
    print(f"词族源数据：{len(fam_data)} 条｜有族成员的词头：{len(fam)}｜有同根词的词头：{len(sib)}")
    print(f"分片 {stat['files']} 个｜词条 {stat['words']}｜有派生 {stat['hit']}｜"
          f"覆盖率 {stat['hit']/max(1,stat['words'])*100:.1f}%｜"
          f"派生行 {stat['rows']}｜同根词行 {stat['sib']}")

    # 被剔除的同根词边写进回收站（覆盖式，不是追加 —— 这是生成过程的完整记录，
    # 追加会让同一个词出现几十遍）。恢复办法见文件头。
    if DROPPED:
        import collections
        seen, uniq = set(), []
        for h, s, zh, why in DROPPED:
            k = (h.lower(), s.lower())
            if k in seen:
                continue
            seen.add(k)
            uniq.append((h, s, zh, why))
        uniq.sort(key=lambda x: (x[0].lower(), x[1].lower()))
        p = os.path.join(ROOT, "拓展/_已删除", f"派生词_同根词_{datetime.date.today()}.md")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        cnt = collections.Counter(u[3] for u in uniq)
        with open(p, "w", encoding="utf-8") as f:
            f.write("# 派生词 · 同根词组剔除记录\n\n")
            f.write("> 这些边原本挂在某词头的「同根词」组里，因为形态上证明不了亲戚关系而被剔除。\n")
            f.write("> 剔除不代表英语里没关系，只是「列出来对背单词没帮助」。判据见 改进/_fam_level.py\n")
            f.write("> 的 `sibling_worth()`。要恢复某条，把该行补回主题库 `词族源数据/fam_*.md` 对应词头即可。\n>\n")
            f.write("> 原因代码：" + "、".join(f"`{k}` {v}条" for k, v in cnt.most_common()) + "\n\n")
            for h, s, zh, why in uniq:
                f.write(f"- **{h}** ~ `{s}`　{zh or '—'}　原因 {why}\n")
        print(f"同根词剔除 {len(uniq)} 条 → {p}")


if __name__ == "__main__":
    main()
