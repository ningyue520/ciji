# -*- coding: utf-8 -*-
"""
生成「词形家族」数据 wordnote_form.js（第 4 步）。

输入（md 是唯一真相源）：
  拓展/05_屈折变化/*.md   动词三态 / 名词复数 / 比较级·最高级
  拓展/06_派生词/*.md     派生词 5 组（名词/动词/形容词/副词/否定·反义）

输出：下方中文释义版/源码/wordnote_form.js
  const WN_FORM={"词":{"i":[...屈折表...],"d":[...派生行...]}}

紧凑格式（省体积）：
  i（屈折）：[0,原形,过去式,过去分词,现在分词,三单,标记]   标记 0=规则 1=不规则
             [1,单数,复数,标记]
             [2,原级,比较级,最高级,标记]
  d（派生）：[组号,派生词,词性,中文,构词,来源]
             组号 0=名词 1=动词 2=形容词 3=副词 4=否定·反义 5=词根·词基 6=同根词
             词性 0=n 1=v 2=adj 3=adv
             来源 0=词典 1=AI整理

用法：python 改进/_gen_form_js.py
"""
import re, os, glob, json

ROOT = r"D:/软件实现/单词记忆软件"
INF_DIR = os.path.join(ROOT, "拓展/05_屈折变化")
FAM_DIR = os.path.join(ROOT, "拓展/06_派生词")
OUT = os.path.join(ROOT, "下方中文释义版/源码/wordnote_form.js")

GROUP_NAME = {"名词": 0, "动词": 1, "形容词": 2, "副词": 3, "否定 · 反义": 4,
              "词根 · 词基": 5,
              # ⚠ 同根词 = 同源但不是本词的派生（act / action / actor 之于 actually）。
              #   前端整组默认收起，别当普通派生组渲染。
              "同根词": 6}
POS_ID = {"n.": 0, "v.": 1, "adj.": 2, "adv.": 3, "a.": 2, "n": 0, "v": 1, "adj": 2, "adv": 3}
SRC_ID = {"词典": 0, "AI整理": 1, "规则生成": 2}

data = {}


def cell(row):
    return [x.strip() for x in row.strip().strip("|").split("|")]


def word_of(head_line):
    """## act　ækt　[高考]  →  act"""
    s = head_line[3:].strip()
    return s.split("　")[0].strip().lower()


# ---------- 1) 屈折 ----------
n_inf = 0
for path in sorted(glob.glob(os.path.join(INF_DIR, "*.md"))):
    cur = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("## "):
            cur = word_of(line)
            continue
        if not cur:
            continue
        # ⚠ 2026-10-25：原先只认〔规则/不规则〕，〔不可数〕〔专有〕两种表头被整段跳过，
        #   于是 information / furniture / Italy 在 App 里看不到名词复数那一行。
        #   这两种的「复数」格本身写的是「—（不可数，一般无复数）」，标记沿用 0 即可，
        #   前端无需改动。
        m = re.match(r"\*\*(.+?)\*\*〔(规则|不规则|不可数|专有|无复数|复数形)〕", line)
        if m:
            # kind: 0 规则 / 1 不规则 / 2 不可数 / 3 专有名词
            #       4 仅用复数(无单数) / 5 本身即复数形(单数另有其词)
            cur_kind = {"不规则": 1, "不可数": 2, "专有": 3,
                        "无复数": 4, "复数形": 5}.get(m.group(2), 0)
            cur_type = m.group(1)
            continue
        if not line.startswith("|"):
            continue
        c = cell(line)
        if not c or c[0] in ("原形", "单数", "原级", ""):
            continue
        if set(c[0]) <= set("-: "):
            continue
        if len(c) == 5 and cur_type == "动词三态":
            data.setdefault(cur, {}).setdefault("i", []).append(
                [0, c[0], c[1], c[2], c[3], c[4], cur_kind])
            n_inf += 1
        elif len(c) == 2 and cur_type == "名词复数":
            data.setdefault(cur, {}).setdefault("i", []).append([1, c[0], c[1], cur_kind])
            n_inf += 1
        elif len(c) == 3 and cur_type == "比较级 · 最高级":
            data.setdefault(cur, {}).setdefault("i", []).append([2, c[0], c[1], c[2], cur_kind])
            n_inf += 1

# ---------- 2) 派生 ----------
n_der = 0
for path in sorted(glob.glob(os.path.join(FAM_DIR, "*.md"))):
    cur = None
    grp = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("## "):
            cur = word_of(line)
            grp = None
            continue
        if not cur:
            continue
        m = re.match(r"^\*\*(.+?)\*\*", line)
        if m:
            grp = GROUP_NAME.get(m.group(1).strip(), -1)
            continue
        if not line.startswith("|") or grp is None:
            continue
        c = cell(line)
        if len(c) < 5 or c[0] in ("派生词", "") or set(c[0]) <= set("-: "):
            continue
        pos = POS_ID.get(c[1], 0)
        src = SRC_ID.get(c[4], 1)
        data.setdefault(cur, {}).setdefault("d", []).append(
            [grp, c[0], pos, c[2], c[3], src])
        n_der += 1

# ---------- 写出 ----------
body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
head = ("/* 词形家族数据（屈折变化 + 派生词）· 由 改进/_gen_form_js.py 从"
        "《05_屈折变化》《06_派生词》生成，勿手改\n"
        "   词 => { i:屈折表, d:派生行 }\n"
        "   i: [0,原形,过去式,过去分词,现在分词,三单,标记] / [1,单数,复数,标记] / [2,原级,比较级,最高级,标记]  标记 0规则 1不规则\n"
        "   d: [组号,派生词,词性,中文,构词,来源]  组号 0名词 1动词 2形容词 3副词 4否定反义 5词根词基 6同根词；词性 0n 1v 2adj 3adv；来源 0词典 1AI整理 */\n")
with open(OUT, "w", encoding="utf-8") as f:
    f.write(head + "const WN_FORM=" + body + ";\n")

print(f"词条 {len(data)}｜屈折表 {n_inf}｜派生行 {n_der}")
print(f"输出 {OUT}　{os.path.getsize(OUT)/1048576:.2f} MB")
