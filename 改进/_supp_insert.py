# -*- coding: utf-8 -*-
"""把已校对的 DATA({word:{en,zh,src}}) 插入对应词的 义1 块末。
候选锚点来自 _supp_candidates.json（file + anchor）。
用法：python _supp_insert.py [--apply] [data.json]
默认 dry-run：只打印将插入的内容与校验。
"""
import re, json, sys, glob, os

BASE = r"D:\软件实现\单词记忆软件\拓展\02_例句"
CAND = r"D:\软件实现\单词记忆软件\改进\_supp_candidates.json"

def load():
    cands = json.load(open(CAND, encoding="utf-8"))
    by_word = {}
    for c in cands:
        if c.get("skip"):
            continue
        by_word[c["word"]] = c
    return by_word


def normalize_heads(lines):
    """兜底：每个 `## 词头` 前必须是空行，否则 markdown 会把两个词块并成一段。

    写盘前统一过一遍，比事后拿脚本再补一遍可靠 —— 锚点只要偏一行，
    上面那个 block 末尾空行就救不回来。
    """
    out = []
    for ln in lines:
        if ln.startswith("## ") and out and out[-1].strip() != "":
            out.append("")
        out.append(ln)
    return out

def main():
    apply = "--apply" in sys.argv
    data_path = None
    for a in sys.argv[1:]:
        if a != "--apply":
            data_path = a
    data = json.load(open(data_path or r"D:\软件实现\单词记忆软件\改进\_supp_data.json", encoding="utf-8"))
    by_word = load()

    # 按文件分组
    by_file = {}
    for w, d in data.items():
        c = by_word.get(w)
        if not c:
            print(f"  [跳过] 候选里没有 {w}")
            continue
        by_file.setdefault(c["file"], []).append((w, d, c["anchor"]))

    total = 0
    for f, items in by_file.items():
        lines = open(f, encoding="utf-8").read().split("\n")
        # 从底向上插，保证行号有效
        items_sorted = sorted(items, key=lambda x: x[2], reverse=True)
        ok = 0
        for w, d, anchor in items_sorted:
            if anchor < 0 or anchor >= len(lines):
                print(f"  [锚点无效] {w} anchor={anchor}")
                continue
            en = d["en"].strip()
            zh = d["zh"].strip()
            src = d["src"].strip()
            # ⚠ 末尾那个 "" 不能少：anchor 落在词块末的空行上，只给开头空行的话
            #   插完会变成「- 源: 词典」紧贴下一行「## 下一个词头」，
            #   markdown 渲染时两个词块会并成一段（2026-10-25 修，全库攒了 675 处）。
            block = ["", "- EN: " + en, "- ZH: " + zh, "- 源: " + src, ""]
            # 校验双加粗
            if "**" not in en:
                print(f"  [警告] {w} EN 未加粗: {en}")
            if "**" not in zh:
                print(f"  [警告] {w} ZH 未加粗: {zh}")
            if apply:
                lines[anchor+1:anchor+1] = block
            else:
                print(f"  (dry) {w} @行{anchor}: +{block}")
            ok += 1
        if apply:
            lines = normalize_heads(lines)
            open(f, "w", encoding="utf-8").write("\n".join(lines))
            print(f"  已写入 {os.path.basename(f)}: {ok} 条")
        total += ok
    print(f"\n合计将插入(或已插入): {total} 条")
    if not apply:
        print("(dry-run，未改动文件。加 --apply 才真正写入)")

if __name__ == "__main__":
    main()
