# -*- coding: utf-8 -*-
"""通用剪除器：把逐条判定表落盘到「回收站 + 排除表」。

用法：
    python 改进/_apply_fam_del.py 改进/_neg_judge.tsv "派生词 · 否定反义组第 2 轮"

判定表格式：词头 <TAB> 派生形式 <TAB> 代码 [<TAB> 说明]
代码：M 纯机械 / X 英语里不存在或语源判错 / W 词性释义错 / D 重复 / R 关系判错 / F 形态错误
"""
import os
import sys
import glob
import re
import datetime
import collections

ROOT = r"D:/软件实现/单词记忆软件"
SRC = os.path.join(ROOT, "拓展/06_派生词")
OUT_DIR = os.path.join(ROOT, "拓展/_已删除")
EXCL = os.path.join(ROOT, "改进/_fam_exclude.txt")

CODE_NAME = {
    "M": "纯机械（词尾拼出来的，英语无独立定信用法）",
    "X": "英语里不存在 / 语源判错（前缀另有其义）",
    "W": "词性 / 释义错",
    "D": "重复（该形式属另一个词头）",
    "R": "关系判错",
    "F": "形态错误（拼写 / 大小写）",
}

ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|")
GRP = re.compile(r"^\*\*([^*]+)\*\*")


def load_judge(path):
    out = {}
    # utf-8-sig：Windows 编辑器存盘常带 BOM，会让第一行词头匹配不上
    for line in open(path, encoding="utf-8-sig"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        if len(c) >= 3 and c[0].strip() and c[1].strip():
            out[(c[0].strip().lower(), c[1].strip().lower())] = (
                c[2].strip(), c[3].strip() if len(c) > 3 else "")
    return out


def scan(judge):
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
            m0 = GRP.match(line)
            if m0:
                grp = m0.group(1).strip()
                continue
            if not line.startswith("|"):
                continue
            m = ROW.match(line)
            if not m:
                continue
            form, pos, zh, affix, src = [x.strip() for x in m.groups()]
            if form == "派生词" or not form or set(form) <= set("-: "):
                continue
            if not head:
                continue
            k = (head.lower(), form.lower())
            if k in judge and k not in found:
                found[k] = dict(shard=shard, head=head, form=form, pos=pos, zh=zh,
                                affix=affix, src=src, grp=grp,
                                code=judge[k][0], note=judge[k][1])
    return found


def main():
    if len(sys.argv) < 2:
        print("用法：python _apply_fam_del.py <判定表.tsv> [标题]")
        return
    judge_path = sys.argv[1]
    title = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(judge_path)
    judge = load_judge(judge_path)
    print("判定条数：%d" % len(judge))

    found = scan(judge)
    miss = [k for k in judge if k not in found]
    print("在分片命中：%d / 未找到：%d" % (len(found), len(miss)))
    for k in miss:
        print("  未找到", k, judge[k][0], judge[k][1])

    have = set()
    for line in open(EXCL, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        have.add((c[0].strip().lower(), c[1].strip().lower()))
    new = {k: v for k, v in found.items() if k not in have}
    print("排除表已有 %d，本次新增 %d" % (len(have), len(new)))

    if not os.path.isdir(OUT_DIR):
        os.makedirs(OUT_DIR)
    out = os.path.join(OUT_DIR, "派生词_%s_%s.md" % (
        title.replace(" ", "").replace("·", "").replace("/", "_"), datetime.date.today()))
    cnt = collections.Counter(v["code"] for v in found.values())
    gcnt = collections.Counter(v["grp"] for v in found.values())
    rows = sorted(found.values(), key=lambda x: (x["head"].lower(), x["form"].lower()))
    with open(out, "w", encoding="utf-8") as f:
        f.write("# 派生词 · %s（逐条复核）\n\n" % title)
        f.write("> 生成日期：%s　共 %d 条\n" % (datetime.date.today(), len(rows)))
        f.write("> 恢复办法：把 `词头<TAB>形式` 一行从 `改进/_fam_exclude.txt` 删掉，重跑 `_gen_wordfam.py all`。\n\n")
        f.write("## 原因代码\n\n")
        for k, n in cnt.most_common():
            f.write("- `%s` %s：%d 条\n" % (k, CODE_NAME.get(k, ""), n))
        f.write("\n## 涉及分组\n\n")
        for k, n in gcnt.most_common():
            f.write("- %s：%d 条\n" % (k, n))
        f.write("\n## 明细\n\n")
        cur = None
        for r in rows:
            if r["head"] != cur:
                cur = r["head"]
                f.write("\n### %s\n\n" % cur)
                f.write("| 派生词 | 词性 | 中文 | 构词 | 来源 | 分组 | 代码 | 判定依据 |\n")
                f.write("|---|---|---|---|---|---|---|---|\n")
            f.write("| %s | %s | %s | %s | %s | %s | %s | %s |\n" % (
                r["form"], r["pos"], r["zh"], r["affix"], r["src"],
                r["grp"], r["code"], r["note"]))
    print("回收站：%s（%d 条）" % (out, len(rows)))

    if new:
        with open(EXCL, "a", encoding="utf-8") as f:
            f.write("\n# ---- %s：%s，%d 条 ----\n" % (title, datetime.date.today(), len(new)))
            f.write("# 恢复：删掉对应行，重跑 _gen_wordfam.py all。\n")
            for k in sorted(new):
                f.write("%s\t%s\n" % (new[k]["head"], new[k]["form"]))
        print("排除表追加 %d 条" % len(new))
    else:
        print("排除表无需追加")


if __name__ == "__main__":
    main()
