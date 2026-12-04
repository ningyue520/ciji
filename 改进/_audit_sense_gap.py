#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
审计 v2：卡面释义（wordnote_books.js 的 base meanings）比详情页释义（wordnote_eg.js）少了什么。

v1 把词性缩写当成义项比了（v./adj./a./vt. 混在一起），53.6% 是假数。
v2 先把词性归成大类再逐义项切分比对。

产出：
  base 缺义项的词数 / 占比 / 样例
  其中「base 只有 1 个义项、EG 有 2 个以上」的严重档
只读。
"""
import json, os, re
from collections import Counter, defaultdict

SRC = r"D:\软件实现\单词记忆软件\下方中文释义版\源码"
SENSE_SPLIT = re.compile(r"[；;、，,/]")

POS_MAP = {
    "n": "n", "noun": "n",
    "v": "v", "vt": "v", "vi": "v", "verb": "v",
    "a": "a", "adj": "a", "adjective": "a",
    "ad": "adv", "adv": "adv", "adverb": "adv",
    "prep": "prep", "conj": "conj", "pron": "pron",
    "num": "num", "art": "art", "int": "int", "interj": "int",
    "aux": "aux", "abbr": "abbr", "pl": "n",
}


def pos_cat(p):
    p = str(p or "").strip().lower()
    p = p.replace(".", "").replace("/", " ").replace("＆", "&").strip()
    if not p:
        return "?"
    first = re.split(r"[\s&]+", p)[0]
    return POS_MAP.get(first, first)


def pos_list(p):
    """'v. / prep.' → {'v','prep'}"""
    p = str(p or "").strip().lower().replace(".", "")
    out = set()
    for part in re.split(r"[\s/&、,]+", p):
        if part:
            out.add(POS_MAP.get(part, part))
    return out or {"?"}


def senses(text):
    return [s.strip() for s in SENSE_SPLIT.split(str(text or "")) if s.strip()]


def norm(s):
    s = re.sub(r"\s+", "", str(s or ""))
    return s.replace("（", "(").replace("）", ")")


def load_js(path):
    raw = open(path, encoding="utf-8").read()
    return json.loads(raw[raw.index("{"): raw.rindex("}") + 1])


def main():
    books = load_js(os.path.join(SRC, "wordnote_books.js"))
    eg = load_js(os.path.join(SRC, "wordnote_eg.js"))

    seen = {}
    for w in books["top2w"]:
        seen.setdefault(w["id"], w)

    # base：按词性大类聚合义项（保持原顺序）
    rows = []
    for wid, w in seen.items():
        groups = eg.get(wid)
        if not isinstance(groups, list) or not groups:
            continue
        base = defaultdict(list)
        base_raw = defaultdict(list)
        for m in w.get("meanings") or []:
            c = pos_cat(m.get("pos"))
            base[c].extend(senses(m.get("text")))
            base_raw[c].append("%s %s" % (m.get("pos") or "", m.get("text") or ""))
        egm = defaultdict(list)
        eg_extra = []
        for g in groups:
            if not isinstance(g, list) or len(g) < 2:
                continue
            for c in pos_list(g[0]):
                egm[c].extend(senses(g[1]))
        for c, lst in egm.items():
            bl = base.get(c) or []
            if not bl:
                for s in lst:
                    eg_extra.append((c, s, "<整个词性缺失>"))
                continue
            bn = [norm(x) for x in bl]
            for s in lst:
                sn = norm(s)
                if sn in bn:
                    continue
                if any(sn in b or b in sn for b in bn):
                    continue
                eg_extra.append((c, s, "；".join(bl)))
        if eg_extra:
            rows.append({
                "id": wid, "word": w.get("word"), "tags": w.get("tags") or [],
                "base": {c: v for c, v in base_raw.items()},
                "base_n": sum(len(v) for v in base.values()),
                "eg_n": sum(len(v) for v in egm.values()),
                "extra": [{"pos": c, "sense": s} for c, s, _ in eg_extra],
            })

    checked = sum(1 for wid in seen if isinstance(eg.get(wid), list) and eg.get(wid))
    print("参与比对 %d 词" % checked)
    print("base 比 EG 少义项：%d 词（%.1f%%）" % (len(rows), 100.0 * len(rows) / checked))
    sev = [r for r in rows if r["base_n"] == 1]
    print("其中 base 只有 1 个义项（最刺眼）：%d 词" % len(sev))
    c = Counter()
    for r in rows:
        for t in r["tags"]:
            c[t] += 1
    print("按词书：", dict(c))

    print("\n=== base 只有 1 个义项、EG 有多个（前 50）===")
    for r in sev[:50]:
        b = " / ".join("%s %s" % (k, "；".join(v)) for k, v in r["base"].items())
        e = " / ".join("%s %s" % (x["pos"], x["sense"]) for x in r["extra"])
        print("%-18s %-34s  → EG 多: %s" % (r["word"], b, e))

    print("\n=== 缺得多（base_n>=2 且多出 3 条以上，前 20）===")
    more = [r for r in rows if r["base_n"] >= 2 and len(r["extra"]) >= 3]
    for r in more[:20]:
        b = " / ".join("%s %s" % (k, "；".join(v)) for k, v in r["base"].items())
        e = " / ".join("%s %s" % (x["pos"], x["sense"]) for x in r["extra"])
        print("%-18s %-40s → %s" % (r["word"], b[:40], e))

    json.dump(rows, open(r"D:\软件实现\单词记忆软件\改进\_audit_sense_gap.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\n已写 改进/_audit_sense_gap.json  (%d 条)" % len(rows))


if __name__ == "__main__":
    main()
