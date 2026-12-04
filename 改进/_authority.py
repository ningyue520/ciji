# -*- coding: utf-8 -*-
"""权威数据接口层 —— 所有校验脚本统一从这里取外部依据。

三个数据源，全部离线：
  1. AGID  (改进/_权威数据/infl.txt, 112505 条)  → 屈折形式（名词复数/动词四态/形容词比较级）
  2. WordNet (nltk corpus)                      → 派生关系、词义、词性
  3. nltk words (236736 词)                      → 这个词在不在英语词表里

⚠ 核心原则：AGID 和 WordNet 都是自动产物，本身也有错
（AGID 会给出 beautifuler、WordNet 的 press 派生里混着 adjuration）。
所以它们**只作否证，不作肯定**：
  - 我们的数据和权威主形式不符 → 高度可疑，值得复查
  - 我们的数据和权威一致 → 只说明没冲突，不代表一定对
  - 权威自己标了 ? < ~ ! 或变体等级 ≥1 → 视为「无意见」，不作为否证依据
"""

import os
import re

ROOT = r"D:/软件实现/单词记忆软件"
AGID_PATH = os.path.join(ROOT, "改进/_权威数据/infl.txt")

# ---------------------------------------------------------------- AGID

_AGID = None


def _tokens(seg):
    """把一个槽位串拆成 [(form, level, flag)]。

    AGID 原始形态举例：
        quizzes, quizes< 1          → [('quizzes',0,''), ('quizes',1,'<')]
        lied {fib}, lay {recline}   → [('lied',0,''), ('lay',0,'')]
        AARPs?                      → [('AARPs',0,'?')]
    level 0 是主形式，≥1 是次选/存疑；flag 里的 ? < ~ ! 都表示「不确定」。
    """
    seg = re.sub(r"\{[^}]*\}", " ", seg)
    out = []
    for part in seg.split(","):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"[A-Za-z'\-\. ]+", part)
        if not m:
            continue
        form = m.group(0).strip()
        rest = part[m.end():]
        lm = re.search(r"\d+(?:\.\d+)?", rest)
        level = float(lm.group(0)) if lm else 0.0
        flag = "".join(ch for ch in rest if ch in "?<~!")
        out.append((form, level, flag))
    return out


def load_agid(path=AGID_PATH):
    """返回 {词小写: {POS: [槽位, ...]}}，POS ∈ N/V/A。

    动词槽位按 AGID 约定：
        4 段 → past | pastpart | ing | 3sg
        3 段 → past(=pastpart) | ing | 3sg
    """
    global _AGID
    if _AGID is not None:
        return _AGID
    d = {}
    if not os.path.exists(path):
        _AGID = d
        return d
    pat = re.compile(r"^(.+?) ([NVA])([?!<~]*): (.*)$")
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\n")
        m = pat.match(line)
        if not m:
            continue
        head, pos, flag, body = m.group(1).strip(), m.group(2), m.group(3), m.group(4)
        slots = [s.strip() for s in body.split("|")]
        d.setdefault(head.lower(), {})[pos] = (slots, flag)
    _AGID = d
    return d


def _primary(seg):
    """取一个槽位的主形式（level 0 且无 flag）。没有就返回空。"""
    for form, level, flag in _tokens(seg):
        if level == 0 and not flag:
            return form
    return ""


def _all_forms(seg):
    """一个槽位的全部形式（含次选），用于宽松比对。"""
    return [f for f, lv, fl in _tokens(seg)]


def agid_plural(word):
    """名词复数。返回 (主形式, 全部形式, 是否确定)。

    第三项 False 表示 AGID 自己就不确定（带 ? < ~ ! 或只有次选形式），
    这种不要拿来当否证依据。
    """
    e = load_agid().get(word.lower(), {}).get("N")
    if not e:
        return "", [], False
    slots, flag = e
    if not slots:
        return "", [], False
    allf = _all_forms(slots[0])
    prim = _primary(slots[0])
    return prim, allf, (bool(prim) and not flag)


def agid_verb(word):
    """动词四态。返回 (past, pastpart, ing, 3sg, 是否确定)。"""
    e = load_agid().get(word.lower(), {}).get("V")
    if not e:
        return "", "", "", "", False
    slots, flag = e
    if len(slots) >= 4:
        past, pp, ing, third = slots[0], slots[1], slots[2], slots[3]
    elif len(slots) == 3:
        past = pp = slots[0]
        ing, third = slots[1], slots[2]
    elif len(slots) == 2:
        past = pp = slots[0]
        ing, third = slots[1], ""
    else:
        return "", "", "", "", False
    p, ppf = _primary(past), _primary(pp)
    i, t = _primary(ing), _primary(third)
    sure = bool(p) and not flag
    return p, ppf, i, t, sure


def agid_adj(word):
    """形容词比较级/最高级。返回 (comp, sup, 是否确定)。"""
    e = load_agid().get(word.lower(), {}).get("A")
    if not e:
        return "", "", False
    slots, flag = e
    if len(slots) >= 2:
        comp, sup = slots[0], slots[1]
    elif len(slots) == 1:
        parts = slots[0].split("|")
        comp = parts[0]
        sup = parts[1] if len(parts) > 1 else ""
    else:
        return "", "", False
    c, s = _primary(comp), _primary(sup)
    return c, s, (bool(c) and not flag)


def agid_slots(word, pos):
    """返回该词该词性的每个槽位 (全部形式列表, 是否确定)。

    比对时必须用「全部形式」而不是主形式：
    我们的数据常把英美双式写在一格里（got/gotten、bureaus/bureaux），
    AGID 也常并列多个变体（lied {fib}, lay {recline}）。只比主形式会大量误报。
    """
    e = load_agid().get(word.lower(), {}).get(pos)
    if not e:
        return []
    slots, flag = e
    return [(_all_forms(s), not flag) for s in slots]



# ---------------------------------------------------------------- WordNet / 词表

_WN = None
_WORDS = None


def _wn():
    global _WN
    if _WN is None:
        from nltk.corpus import wordnet as wn
        _WN = wn
    return _WN


def wordlist():
    """nltk 的 236736 词表（小写集合）。"""
    global _WORDS
    if _WORDS is None:
        from nltk.corpus import words as W
        _WORDS = {w.lower() for w in W.words()}
    return _WORDS


def in_wordlist(w):
    return w.lower() in wordlist()


def wn_exists(w):
    """WordNet 里有没有这个词义。"""
    try:
        return bool(_wn().synsets(w.lower()))
    except Exception:
        return False


def wn_derived(w):
    """WordNet 登记的派生相关词（小写集合）。

    act → {action, actor, acting, actuate, actable}
    这是判「两个词是不是真派生」最硬的依据：WordNet 的
    derivationally_related_forms 是人工编的形态派生关系。
    """
    out = set()
    try:
        for s in _wn().synsets(w.lower()):
            for lm in s.lemmas():
                for d in lm.derivationally_related_forms():
                    out.add(d.name().lower())
    except Exception:
        pass
    return out


def wn_pos(w):
    """WordNet 给出的词性集合（n/v/a/s/r）。"""
    out = set()
    try:
        for s in _wn().synsets(w.lower()):
            out.add(s.pos())
    except Exception:
        pass
    return out


def is_inflection_of(head, form):
    """form 是不是 head 的屈折形式。

    用 AGID 判而不是用我们自己的规则判 —— 这是外部依据。比如
    stun→stunned 会被 AGID 的 V 槽位证实是屈折，而 action 不在 act 的
    任何槽位里，所以 act→action 是派生。返回 (是否, 依据)。
    """
    h, f = head.lower(), form.lower()
    if h == f:
        return True, "同形"
    for pos, label in (("N", "名词复数"), ("V", "动词三态"), ("A", "比较级")):
        for allf, _ in agid_slots(h, pos):
            if f in {x.lower() for x in allf}:
                return True, label
    return False, ""


# ---------------------------------------------------------------- 词频

_FREQ = None
FREQ_PATH = os.path.join(ROOT, "改进/_权威数据/en_50k.txt")


def _freq():
    """OpenSubtitles 2018 词频，返回 {词: 排名}（越小越常用）。"""
    global _FREQ
    if _FREQ is None:
        d = {}
        if os.path.exists(FREQ_PATH):
            for i, line in enumerate(open(FREQ_PATH, encoding="utf-8", errors="replace")):
                parts = line.split()
                if parts:
                    d[parts[0].lower()] = i + 1
        _FREQ = d
    return _FREQ


def freq_rank(w):
    """词频排名，0 表示不在 5 万高频表内。"""
    return _freq().get(w.lower(), 0)


if __name__ == "__main__":
    a = load_agid()
    print("AGID 词条数", len(a))
    print()
    for w in ("break", "go", "house", "child", "happy", "box", "quiz", "lie", "beautiful"):
        print("%-10s N=%s V=%s A=%s" % (w, agid_plural(w), agid_verb(w), agid_adj(w)))
    print()
    print("words 词表", len(wordlist()))
    print("wn_derived(act)", sorted(wn_derived("act"))[:8])
