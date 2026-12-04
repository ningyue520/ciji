# -*- coding: utf-8 -*-
"""把 _supp_data.json 的真实例句 ADDITIVE 插入到对应词 义1 块末。
不删任何已有例句（AI整理保留）。插入位置：义1块的最后一行之后、下一个 **义 / ## 之前。
用法：python _ins_v2.py [--apply]
"""
import re, json, sys, glob, os
BASE = r"D:\软件实现\单词记忆软件\拓展\02_例句"
DATA = r"D:\软件实现\单词记忆软件\改进\_supp_data.json"

H2 = re.compile(r'^##\s+(\S+)')
SENSE = re.compile(r'^\*\*义\s*(\d+)\*\*')

def find_section(lines, word):
    """返回 (义1起始行idx, 义1块结束行idx(插入位置, 在该行之前)) 或 None"""
    wi = None
    for i,l in enumerate(lines):
        m = H2.match(l)
        if m and m.group(1).strip().lower() == word.lower():
            wi = i; break
    if wi is None:
        return None
    # 找义1
    y1 = None
    for i in range(wi+1, len(lines)):
        m = SENSE.match(lines[i])
        if m:
            if int(m.group(1)) == 1:
                y1 = i; break
            else:
                return None  # 没有义1（异常）
    if y1 is None:
        return None
    # 义1块结束：下一个 **义 或 ## 或文件尾
    end = len(lines)
    for i in range(y1+1, len(lines)):
        if SENSE.match(lines[i]) or H2.match(lines[i]):
            end = i; break
    return (y1, end)

def normalize_heads(lines):
    """写盘前兜底：`## 词头` 前面必须有空行。

    只补 block 末尾是不够的 —— 插入点只要偏一行（比如锚点落在词块中间），
    就会在别处造出「- 源: 词典\n## xxx」这种紧贴，markdown 会把两个词块
    并成一段。统一在写盘前过一遍，比逐处算位置可靠。
    """
    out = []
    for ln in lines:
        if ln.startswith("## ") and out and out[-1].strip() != "":
            out.append("")
        out.append(ln)
    return out


def main():
    apply = "--apply" in sys.argv
    data = json.load(open(DATA, encoding="utf-8"))
    files = sorted(glob.glob(BASE + "/*.md"))
    # 文件 -> 词列表
    plan = {}  # file -> [(word, block, insert_at)]
    file_of = {}
    # 先定位每个词的归属文件与插入点
    for word in data:
        placed = False
        for f in files:
            if f.endswith("说明.md"):
                continue
            lines = open(f, encoding="utf-8").read().split("\n")
            r = find_section(lines, word)
            if r:
                y1, end = r
                d = data[word]
                # ⚠ 末尾那个 "" 不能少：插入点是「下一个 ## 词头」的行号，
                #   开头补空行只保证和上一段分开，末尾不补就是
                #       - 源: 词典
                #       ## converge      ← 紧贴，markdown 会把两个词块并成一段
                #   （_supp_insert.py 犯过同一个错，2026-10-25 又在这里踩一次）
                block = ["", "- EN: " + d["en"].strip(),
                              "- ZH: " + d["zh"].strip(),
                              "- 源: " + d["src"].strip(), ""]
                plan.setdefault(f, []).append((word, block, end, y1))
                file_of[word] = os.path.basename(f)
                placed = True
                break
        if not placed:
            print("  [未找到词] %s" % word)
    total = 0
    for f, items in plan.items():
        lines = open(f, encoding="utf-8").read().split("\n")
        # 从大到小插入（行号不偏移）
        for word, block, at, y1 in sorted(items, key=lambda x: x[2], reverse=True):
            # 校验双加粗
            en, zh = block[1][5:], block[2][5:]
            warn = ""
            if "**" not in en: warn += " EN未加粗"
            if "**" not in zh: warn += " ZH未加粗"
            # 防重复：若义1块已含该EN，跳过
            block_txt = "\n".join(lines[y1:at])
            if en.strip() in block_txt:
                print("  [已存在,跳过] %s" % word)
                continue
            if apply:
                lines[at:at] = block
            else:
                print("  (dry) %s @%s:%d +%s%s" % (word, os.path.basename(f), at, block, warn))
            total += 1
        if apply:
            open(f, "w", encoding="utf-8").write("\n".join(normalize_heads(lines)))
            print("  已写入 %s: %d 条" % (os.path.basename(f), len(items)))
    print("\n合计%s: %d 条" % ("已插入" if apply else "将插入", total))
    if not apply:
        print("(dry-run。加 --apply 才真正写入)")

if __name__ == "__main__":
    main()
