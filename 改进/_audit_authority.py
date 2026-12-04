# -*- coding: utf-8 -*-
"""按用户提供的教材表（动词 2/8~8/8、名词 1/3~3/3、比较级 1/5~5/5）核对屈折数据。

只读，不修改任何 md。输出问题清单到 stdout，供人工确认后再改生成器。
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

BASE = "拓展/00_基础词条/00_基础词条_全量.md"
INFLECT = "拓展/05_屈折变化"
AUTH_V = "改进/权威核对表/verbs_42_297.tsv"
AUTH_NC = "改进/权威核对表/nouns_comp.tsv"


# ---------- 基础词条 ----------
def load_base():
    d = {}
    order = []
    for line in open(BASE, encoding="utf-8"):
        s = line.strip()
        if not s or s.startswith("#") or s.startswith(">") or "|" not in s:
            continue
        p = s.split("|")
        if len(p) < 5:
            continue
        w = p[0].strip()
        d[w.lower()] = {"w": w, "ph": p[1].strip(), "lv": p[2].strip(),
                        "tag": p[3].strip(), "mean": p[4].strip()}
        order.append(w.lower())
    return d, order


# ---------- 屈折数据 ----------
def load_inflect():
    """{词小写: {verb:(过去式,过去分词,现在分词,三单,类型), noun:(复数,类型), comp:(比较级,最高级,类型)}}"""
    out = {}
    for p in sorted(glob.glob(os.path.join(INFLECT, "*.md"))):
        fn = os.path.basename(p)
        head = None
        cur_type = None
        for raw in open(p, encoding="utf-8"):
            line = raw.rstrip("\n")
            if line.startswith("## "):
                head = line[3:].split("\u3000")[0].strip()
                out.setdefault(head.lower(), {"file": fn, "w": head})
                cur_type = None
                continue
            if not head:
                continue
            m = re.match(r"\*\*(.+?)\*\*〔(.+?)〕", line)
            if m:
                cur_type = (m.group(1), m.group(2))
                continue
            if not line.startswith("| ") or not cur_type:
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[0] in ("原形", "单数", "原级"):
                continue
            e = out[head.lower()]
            if len(cells) == 5:
                e["verb"] = (cells[1], cells[2], cells[3], cells[4], cur_type[1])
            elif len(cells) == 3:
                e["comp"] = (cells[1], cells[2], cur_type[1])
            elif len(cells) == 2:
                e["noun"] = (cells[1], cur_type[1])
    return out


def vpos_set(mean):
    """释义里的词性标记集合"""
    s = set()
    for m in re.finditer(r"(?:^|[\s；;，,])(vi|vt|v|aux|n|a|adj|ad|adv|prep|conj|pron|num|art|int)\.",
                         mean or ""):
        g = m.group(1).lower()
        if g in ("vi", "vt", "v", "aux"):
            s.add("v")
        elif g == "a" or g == "adj":
            s.add("adj")
        elif g == "ad" or g == "adv":
            s.add("adv")
        else:
            s.add(g)
    return s


def alts(s):
    """`got/gotten` → {got, gotten}"""
    return {x.strip() for x in re.split(r"[/,，]", s or "") if x.strip()}


def load_auth_verbs():
    rows = []
    for line in open(AUTH_V, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        p = line.split("\t")
        if len(p) < 5:
            continue
        rows.append({"no": p[0], "base": p[1], "past": p[2], "pp": p[3],
                     "ing": p[4], "note": p[5] if len(p) > 5 else ""})
    return rows


def load_auth_nc():
    g = {"N:PLUS_S": [], "N:PLUS_ES": [], "N:Y_IES": [], "N:F_VES": [], "N:O_ES": [],
         "N:SPECIAL": [], "N:UNCOUNT": [], "C:IRREG": [], "C:NOCOMP": []}
    for line in open(AUTH_NC, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        p = line.split("\t")
        if len(p) < 2:
            continue
        k = p[0].strip()
        if k in g:
            g[k].append(tuple(x.strip() for x in p[1:]))
    return g


def double_check(base, ing):
    """权威表标「双写」时，检查现在分词是否真的双写了末辅音。

    ⚠ 教材标「可双写」的词（benefit / fuel / focus…）英美两种拼法都对：
       benefiting 和 benefitting 都在词典里。这类不能判错，否则每轮都是假报。
    """
    low = base.lower()
    if low in ALLOW_SINGLE:
        return None
    stem = ing[:-3] if ing.endswith("ing") else None
    if not stem:
        return None
    # 双写的形态：stem 末两字符相同，且该字符是辅音
    return len(stem) >= 2 and stem[-1] == stem[-2] and stem[-1] not in "aeiou"


# 美式不双写 / 英式双写都成立的词，教材标「可双写」
ALLOW_SINGLE = {"benefit", "fuel", "focus", "travel", "cancel", "label",
                "model", "total", "program", "worship", "bias", "kidnap"}


def main():
    base, order = load_base()
    inf = load_inflect()
    av = load_auth_verbs()
    anc = load_auth_nc()

    print("=" * 78)
    print("基础词条 %d ｜ 屈折词条 %d ｜ 权威动词表 %d" % (len(base), len(inf), len(av)))
    print("=" * 78)

    # ---------- 【1】权威动词表逐条核对 ----------
    err_v, miss_v, ok_v, notin = [], [], 0, []
    for r in av:
        k = r["base"].lower()
        if k not in base:
            notin.append(r)
            continue
        e = inf.get(k)
        if not e or "verb" not in e:
            if "v" in vpos_set(base[k]["mean"]):
                miss_v.append(r)
            continue
        past, pp, ing, third, kind = e["verb"]
        bad = []
        if not (alts(past) & alts(r["past"])):
            bad.append(("过去式", past, r["past"]))
        if not (alts(pp) & alts(r["pp"]) | alts(past) & alts(r["pp"])):
            if not (alts(pp) & alts(r["pp"])):
                bad.append(("过去分词", pp, r["pp"]))
        if not (alts(ing) & alts(r["ing"])):
            bad.append(("现在分词", ing, r["ing"]))
        if "双写" in r["note"] and alts(ing) & alts(r["ing"]):
            if double_check(r["base"], ing) is False:
                bad.append(("现在分词未双写", ing, r["ing"] + "（教材标双写）"))
        if bad:
            err_v.append((r, bad, kind))
        else:
            ok_v += 1

    print("\n【1】权威动词表 %d 条：一致 %d ｜ 有错 %d ｜ 库里没这个词 %d ｜ 缺动词表 %d"
          % (len(av), ok_v, len(err_v), len(notin), len(miss_v)))
    if err_v:
        print("\n--- 1a 形式错误 ---")
        for r, bad, kind in err_v:
            for col, mine, should in bad:
                print("  [V-ERR] %-12s %-6s 现=%-22s 应=%-22s (标记:%s, 教材#%s)"
                      % (r["base"], col, mine, should, kind, r["no"]))
    if miss_v:
        print("\n--- 1b 有动词词性但没有动词三态表 ---")
        for r in miss_v:
            print("  [V-MISS] %-14s 教材#%-4s 释义=%s" % (r["base"], r["no"], base[r["base"].lower()]["mean"][:40]))
    if notin:
        print("\n--- 1c 库内无此词条（不算错，仅记录）%d 条 ---" % len(notin))
        print("  " + " ".join(r["base"] for r in notin))

    # ---------- 【2】名词复数：权威例词 ----------
    n_err, n_miss, n_ok = [], [], 0
    for key in ("N:PLUS_S", "N:PLUS_ES", "N:Y_IES", "N:F_VES", "N:O_ES", "N:SPECIAL"):
        for t in anc[key]:
            w, expect = t[0], t[1]
            k = w.lower()
            if k not in base:
                continue
            e = inf.get(k)
            if not e or "noun" not in e:
                n_miss.append((key, w, expect, base[k]["mean"][:36]))
                continue
            got = e["noun"][0].replace("（单复同形）", "").strip().lower()
            ex = {x.lower() for x in alts(expect)}
            if got not in ex:
                n_err.append((key, w, got, expect, e["noun"][1]))
            else:
                n_ok += 1
    print("\n【2】名词权威例词：一致 %d ｜ 有错 %d ｜ 缺名词表 %d" % (n_ok, len(n_err), len(n_miss)))
    if n_err:
        print("\n--- 2a 复数错误 ---")
        for key, w, got, expect, kind in n_err:
            print("  [N-ERR] %-14s %-10s 现=%-20s 应=%-20s (%s)" % (w, key[2:], got, expect, kind))
    if n_miss:
        print("\n--- 2b 有名词义却没有复数表 / 词条无名词性 ---")
        for key, w, expect, mean in n_miss:
            print("  [N-MISS] %-14s 应=%-16s 释义=%s" % (w, expect, mean))

    # ---------- 【3】不可数名词 ----------
    u_err, u_miss = [], []
    for t in anc["N:UNCOUNT"]:
        w = t[0].lower()
        if w not in base:
            continue
        e = inf.get(w)
        if not e or "noun" not in e:
            u_miss.append(w)
            continue
        pl, kind = e["noun"]
        if kind != "不可数":
            u_err.append((w, pl, kind))
    print("\n【3】教材不可数清单 %d 条：标了不可数 %d ｜ 仍给出复数 %d ｜ 无名词表 %d"
          % (len(anc["N:UNCOUNT"]), len(anc["N:UNCOUNT"]) - len(u_err) - len(u_miss),
             len(u_err), len(u_miss)))
    if u_err:
        print("\n--- 3a 教材列为不可数，我们却给了复数（需逐个判断是硬不可数还是可转义）---")
        for w, pl, kind in u_err:
            print("  [N-UNC] %-14s 现=%s〔%s〕" % (w, pl, kind))
    if u_miss:
        print("\n--- 3b 教材列为不可数，但库内无名词表 ---")
        print("  " + " ".join(u_miss))

    # ---------- 【4】比较级：不规则 + 无比较级 ----------
    c_err, c_bad, c_ok = [], [], 0
    for t in anc["C:IRREG"]:
        w = t[0].lower()
        exp = t[1].split("|")
        if w not in base:
            continue
        e = inf.get(w)
        if not e or "comp" not in e:
            c_err.append((w, "无比较级表", "/".join(exp)))
            continue
        comp, sup, kind = e["comp"]
        e1, e2 = alts(exp[0]), alts(exp[1])
        # 两可形式（farther/further）要拆开比，不能拿整串跟集合比
        if not (alts(comp) & e1) or not (alts(sup) & e2):
            c_err.append((w, comp + " / " + sup, "/".join(exp)))
        else:
            c_ok += 1
    print("\n【4】比较级不规则表：一致 %d ｜ 有错 %d" % (c_ok, len(c_err)))
    for w, got, exp in c_err:
        print("  [C-IRR] %-10s 现=%-28s 应=%s" % (w, got, exp))

    for t in anc["C:NOCOMP"]:
        w = t[0].lower()
        if w not in base:
            continue
        e = inf.get(w)
        if e and "comp" in e:
            c_bad.append((w, e["comp"][0], e["comp"][1], e["comp"][2]))
    print("\n【5】教材「不具有比较级最高级」%d 词：我们却生成了 %d 个"
          % (len(anc["C:NOCOMP"]), len(c_bad)))
    for w, comp, sup, kind in c_bad:
        print("  [C-NOCOMP] %-12s 现=%s / %s〔%s〕  教材：无比较级" % (w, comp, sup, kind))

    # ---------- 【6】反向：库内标不规则的动词，权威表里没有的 ----------
    auth_set = {r["base"].lower() for r in av}
    extra = []
    for k, e in inf.items():
        if "verb" in e and e["verb"][4] == "不规则" and k not in auth_set:
            extra.append((e["w"], e["verb"][0], e["verb"][1], e["verb"][2]))
    print("\n【6】库内标「不规则」但不在教材 42-297 词表的动词 %d 个（需人工确认是否真不规则）"
          % len(extra))
    for w, p, pp, ing in sorted(extra):
        print("  [V-EXTRA] %-14s %-14s %-14s %-14s" % (w, p, pp, ing))


if __name__ == "__main__":
    main()
