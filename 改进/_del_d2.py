# -*- coding: utf-8 -*-
"""第 4 轮：把「实为屈折/纯复数」的派生行排除掉。

依据 _chk_d2_inflect.tsv（AGID 外部识别出 1606 行「派生形式其实是词头的屈折形式」），
逐条判定后只删 18 条 —— 其余 1588 条经 WordNet 证实是有独立词义的分词形容词/名词化
（applied 应用的 / adjoining 毗邻的 / gated 有门的 / chips 炸薯条 / customs 海关），
属于正经派生，一条不动。

删的 18 条分三类：
  A 释义自己就写着「(复数)」—— 明文是屈折，屈折表已经展示，派生表重复
  B 复数形式与词头释义完全相同，没有任何独立义项
  C 不规则过去式/过去分词被硬标成形容词，而该形式在英语里没有形容词用法

做法：写 改进/_fam_exclude.txt（生成器的排除层，源数据保持原样，随时可加回）
     + 原行留档到 拓展/_已删除/
"""
import os
import re
import shutil
import datetime

ROOT = r"D:/软件实现/单词记忆软件"
EXCL = os.path.join(ROOT, "改进/_fam_exclude.txt")
FAMDIR = os.path.join(ROOT, "改进/词族源数据")
BIN = os.path.join(ROOT, "拓展/_已删除")

# (词头, 派生形式, 代码, 理由)
DEL = [
    # A 释义自带「(复数)」
    ("plateau", "plateaux", "A", "释义写明「高原(复数)」，纯屈折，屈折表已展示"),
    ("stadium", "stadia", "A", "释义写明「体育场(复数)」，纯屈折"),
    ("spectrum", "spectra", "A", "释义写明「光谱(复数)」，纯屈折"),
    ("symposium", "symposia", "A", "释义写明「研讨会(复数)」，纯屈折"),
    ("utility", "utilities", "A", "释义写明「公用事业(复数)」，纯屈折"),
    ("strait", "straits", "A", "释义写明「海峡(复数)」，纯屈折"),
    # B 复数与词头同义，无独立义项
    ("resource", "resources", "B", "复数形式与词头同义（都是「资源」），无独立义项"),
    ("greeting", "greetings", "B", "复数形式与词头同义（都是「问候」），无独立义项"),
    # C 不规则过去式/过去分词硬标形容词
    ("get", "gotten", "C", "gotten 是 get 的过去分词，非形容词；「得到的」是硬套"),
    ("lie", "lain", "C", "lain 是 lie 的过去分词，英语无形容词用法"),
    ("shrink", "shrank", "C", "shrank 是过去式，形容词应为 shrunken"),
    ("kneel", "knelt", "C", "knelt 是过去式，无形容词用法"),
    ("kneel", "kneeled", "C", "kneeled 是过去式，无形容词用法"),
    ("leap", "leapt", "C", "leapt 是过去式，无形容词用法"),
    ("leap", "leaped", "C", "leaped 是过去式，无形容词用法"),
    ("overhang", "overhung", "C", "overhung 是过去分词，释义只是动词直译，非独立形容词义"),
    ("overhear", "overheard", "C", "overheard 是过去分词，释义只是动词直译，非独立形容词义"),
    # D 形态存在但根本不作形容词
    ("diagram", "diagrammed", "C", "diagrammed 是过去式，「图解的」应是 diagrammatic"),
]


def main():
    # 1) 记录原行（源数据里的原始写法 + 已生成的 md 表格行）
    src_lines = {}
    for fn in os.listdir(FAMDIR):
        if not fn.endswith(".md"):
            continue
        for ln in open(os.path.join(FAMDIR, fn), encoding="utf-8"):
            s = ln.strip()
            if not s or s.startswith("#") or ":" not in s:
                continue
            head = s.split(":")[0].strip().lower()
            src_lines.setdefault(head, []).append((fn, s))

    today = datetime.date.today().isoformat()
    out = [
        "# 派生表移除 · 实为屈折形式（第4轮 AGID 外部核对）",
        "# 生成时间 %s" % today,
        "#",
        "# 来源：_chk_d2_inflect.tsv 用 AGID 识别出 1606 行「派生形式 = 词头屈折形式」。",
        "# 逐条判定只移除 18 条，其余 1588 条经 WordNet 证实有独立词义，予以保留：",
        "#   applied 应用的 / adjoining 毗邻的 / gated 有门的 / chips 炸薯条 / customs 海关",
        "# 代码：A 释义自带(复数) / B 复数与词头同义 / C 非形容词的动词形式",
        "",
    ]
    n = 0
    for head, form, code, why in DEL:
        n += 1
        out.append("## %s → %s   [%s]" % (head, form, code))
        out.append("理由：%s" % why)
        for fn, s in src_lines.get(head, []):
            for seg in s.split(":")[1].split(";"):
                parts = seg.split()
                if parts and parts[0].strip().lower() == form:
                    out.append("原始行（%s）：%s" % (fn, seg.strip()))
        out.append("")

    os.makedirs(BIN, exist_ok=True)
    p = os.path.join(BIN, "派生词_实为屈折形式_第4轮AGID核对_%s.md" % today)
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("留档 →", os.path.relpath(p, ROOT), "（%d 条）" % n)

    # 2) 追加到排除表
    exist = set()
    for ln in open(EXCL, encoding="utf-8"):
        c = ln.strip().split("\t")
        if len(c) >= 2:
            exist.add((c[0].strip().lower(), c[1].strip().lower()))
    add = [(h, f) for h, f, _, _ in DEL if (h.lower(), f.lower()) not in exist]
    if add:
        with open(EXCL, "a", encoding="utf-8") as fh:
            fh.write("\n# --- 第4轮 AGID 核对：实为屈折形式（%s）---\n" % today)
            for h, fm in add:
                fh.write("%s\t%s\n" % (h, fm))
    print("排除表新增 %d 行（原有 %d）" % (len(add), len(exist)))

    # 3) 校验：命中源数据的条数
    hit = sum(1 for h, f, _, _ in DEL if any(
        f in [x.split()[0].strip().lower() for x in s.split(":")[1].split(";") if x.split()]
        for _, s in src_lines.get(h, [])))
    print("在源数据里找到 %d / %d 条" % (hit, len(DEL)))
    for h, f, code, _ in DEL:
        ok = any(f in [x.split()[0].strip().lower() for x in s.split(":")[1].split(";") if x.split()]
                 for _, s in src_lines.get(h, []))
        if not ok:
            print("  ⚠ 源数据里没找到:", h, f)


if __name__ == "__main__":
    main()
