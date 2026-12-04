# -*- coding: utf-8 -*-
"""把「与屈折表重复」的逐条判定落盘：剪进回收站 + 追加排除表。

判定来源：改进/_inf_judge_p1..p6.tsv（词头 TAB 形式 TAB 代码）
落盘目标：拓展/_已删除/派生词_屈折重复_<日期>.md
         改进/_fam_exclude.txt
"""
import os
import glob
import re
import datetime
import collections

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "拓展/06_派生词")
OUT_DIR = os.path.join(ROOT, "拓展/_已删除")
EXCL = os.path.join(ROOT, "改进/_fam_exclude.txt")

CODE = {
    "M": "M 纯机械（动词 + 的 直译 / 纯动名词，英语无独立定信用法）",
    "X": "X 生僻不成词",
    "P": "P 纯复数（屈折表已有，派生表重复）",
    "D": "D 重复行或词性标错",
    "W": "W 词性 / 释义错",
    "R": "R 关系判错",
    "F": "F 形态错误",
}


def load_judge():
    """{ (词头小写, 形式小写): 代码 }"""
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "改进/_inf_judge_p*.tsv"))):
        for line in open(p, encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if len(c) >= 3 and c[0].strip() and c[1].strip():
                out[(c[0].strip().lower(), c[1].strip().lower())] = c[2].strip()
    return out


ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")


def scan(judge):
    """在派生词分片里找判定命中的原始行。"""
    found = {}
    for p in sorted(glob.glob(os.path.join(SRC, "*.md"))):
        shard = os.path.basename(p)
        head, grp = None, None
        for line in open(p, encoding="utf-8"):
            line = line.rstrip("\n")
            if line.startswith("## "):
                head = line[3:].split("\u3000")[0].strip()
                grp = None
                continue
            if line.startswith("**") and line.endswith("**"):
                grp = line.strip("*").strip()
                continue
            if not line.startswith("|"):
                continue
            m = ROW.match(line)
            if not m:
                continue
            form, pos, zh, affix, src = [x.strip() for x in m.groups()]
            if form in ("派生词", "---", "") or set(form) <= set("-: "):
                continue
            if not head:
                continue
            k = (head.lower(), form.lower())
            if k in judge and k not in found:
                found[k] = dict(shard=shard, head=head, form=form, pos=pos,
                                zh=zh, affix=affix, src=src, grp=grp,
                                code=judge[k])
    return found


def main():
    judge = load_judge()
    print("判定条数：%d" % len(judge))
    found = scan(judge)
    print("在分片里命中：%d / 未找到：%d" % (len(found), len(judge) - len(found)))
    miss = [k for k in judge if k not in found]
    for k in miss[:15]:
        print("  未找到", k, judge[k])

    # 排除表已有条目
    have = set()
    for line in open(EXCL, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        have.add((c[0].strip().lower(), c[1].strip().lower()))

    new = {k: v for k, v in found.items() if k not in have}
    print("排除表已有 %d，本次新增 %d" % (len(have), len(new)))

    # ① 剪进回收站
    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    out = os.path.join(OUT_DIR, "派生词_屈折重复_%s.md" % datetime.date.today())
    cnt = collections.Counter(v["code"] for v in found.values())
    rows = sorted(found.values(), key=lambda x: (x["head"].lower(), x["form"].lower()))
    with open(out, "w", encoding="utf-8") as f:
        f.write("# 派生词 · 与屈折表重复的行（第 2 轮逐条复核）\n\n")
        f.write("> 生成日期：%s　共 %d 条\n" % (datetime.date.today(), len(rows)))
        f.write("> 判定口径：该形式在英语里**有没有独立的定信用法**。没有 = 纯屈折，派生表重复一遍纯属噪音。\n")
        f.write("> 保留的典型：stun→stunned 震惊的、season→seasoned 经验丰富的、advance→advanced 高级的、chip→chips 炸薯条、custom→customs 海关。\n")
        f.write("> 恢复办法：把 `词头<TAB>形式` 一行从 `改进/_fam_exclude.txt` 删掉，重跑 `_gen_wordfam.py all`。\n\n")
        f.write("## 原因代码统计\n\n")
        for k, n in cnt.most_common():
            f.write("- `%s`：%d 条\n" % (k, n))
        f.write("\n## 明细\n\n")
        cur = None
        for r in rows:
            if r["head"] != cur:
                cur = r["head"]
                f.write("\n### %s\n\n" % cur)
                f.write("| 派生词 | 词性 | 中文 | 构词 | 来源 | 分组 | 分片 | 代码 |\n")
                f.write("|---|---|---|---|---|---|---|---|\n")
            f.write("| %s | %s | %s | %s | %s | %s | %s | %s |\n" % (
                r["form"], r["pos"], r["zh"], r["affix"], r["src"],
                r["grp"], r["shard"], r["code"]))
    print("回收站：%s（%d 条）" % (out, len(rows)))

    # ② 追加排除表
    if new:
        with open(EXCL, "a", encoding="utf-8") as f:
            f.write("\n# ---- 第 2 轮：与屈折表重复的行（%s，%d 条）----\n" % (
                datetime.date.today(), len(new)))
            f.write("# 口径：该形式在英语里没有独立的定信用法，只是本词的屈折形态。\n")
            f.write("# 恢复：删掉对应行，重跑 _gen_wordfam.py all。\n")
            for k in sorted(new):
                f.write("%s\t%s\n" % (new[k]["head"], new[k]["form"]))
        print("排除表追加 %d 条 → %s" % (len(new), EXCL))
    else:
        print("排除表无需追加（全部已存在）")


if __name__ == "__main__":
    main()
