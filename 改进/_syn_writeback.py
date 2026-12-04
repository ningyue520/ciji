# -*- coding: utf-8 -*-
"""把 7000 条档次回写进 拓展/03_近义词/*.md 的「可替换」列（改为「级别」，值 ≈/≈?/≠ → 【同/高/基】）。
用法: python _syn_writeback.py [--apply]
不加 --apply 只做 dry-run 统计。
"""
import io, os, re, json, sys, glob
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "拓展", "03_近义词")
QB = os.path.join(ROOT, "改进", "_syn_q")
LABEL = {"同": "【同】", "高": "【高】", "基": "【基】", "反": "【反】"}
RE_ROW = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|")


def load_ranks():
    allrec = json.load(io.open(os.path.join(QB, "_all.json"), encoding="utf-8"))
    auto = json.load(io.open(os.path.join(QB, "_auto.json"), encoding="utf-8"))
    rank = {int(k): v for k, v in auto.items()}
    for txt in sorted(glob.glob(os.path.join(QB, "*.txt"))):
        nb = os.path.basename(txt)[:-4]
        ans = os.path.join(QB, nb + ".ans")
        if not os.path.exists(ans):
            continue
        idxs = [int(l.split("\t")[0]) for l in io.open(txt, encoding="utf-8").read().splitlines() if l.strip()]
        s = "".join(io.open(ans, encoding="utf-8").read().split())
        assert len(idxs) == len(s), (nb, len(idxs), len(s))
        for i, ch in zip(idxs, s):
            rank[i] = ch
    miss = 0
    for i, r in enumerate(allrec, 1):
        if not r["rank"]:
            r["rank"] = rank.get(i, "")
        if not r["rank"]:
            miss += 1
    return allrec, miss


def main():
    apply = "--apply" in sys.argv
    allrec, miss = load_ranks()
    print("记录 %d 条；无档次 %d 条；有档次 %d 条" % (len(allrec), miss, len(allrec) - miss))
    from collections import Counter
    print("档次分布：", dict(Counter(r["rank"] for r in allrec)))

    bucket = defaultdict(list)
    for r in allrec:
        bucket[(r["file"], r["main"].strip().lower(), r["syn"].strip().lower())].append(r["rank"])

    tot = hit = 0
    left = []
    for fn in sorted(set(r["file"] for r in allrec)):
        path = os.path.join(MD, fn)
        if not os.path.exists(path):
            print("缺文件", fn)
            continue
        lines = io.open(path, encoding="utf-8").read().splitlines()
        cur = ""
        new = []
        for l in lines:
            if l.startswith("## "):
                cur = re.split(r"[（(\s]", l[3:].strip().lower())[0]
            elif l.startswith("| 近义词"):
                l = l.replace("可替换", "级别")
            m = RE_ROW.match(l)
            if m and cur:
                tot += 1
                q = bucket.get((fn, cur, m.group(1).strip().lower()))
                if q:
                    rk = q.pop(0) if q else ""
                    if rk and l.count("|") >= 6:
                        cells = l.split("|")
                        cells[3] = " " + LABEL.get(rk, rk) + " "
                        l = "|".join(cells)
                        hit += 1
                    elif not rk:
                        left.append((fn, cur, m.group(1)))
            new.append(l)
        if apply:
            io.open(path, "w", encoding="utf-8").write("\n".join(new) + "\n")

    print("表格数据行 %d；改写成【级别】%d 行（%.1f%%）" % (tot, hit, 100.0 * hit / max(tot, 1)))
    # 落盘一份「档次已合并」的总表：_gen_syn_js.py 就是读它（_all.json 里 rank 只有 82 条）
    dump = os.path.join(QB, "_all_ranked.json")
    io.open(dump, "w", encoding="utf-8").write(json.dumps(allrec, ensure_ascii=False))
    print("已写 %s（%d 条）" % (dump, len(allrec)))
    if left:
        print("未改 %d 行，示例：" % len(left))
        for x in left[:8]:
            print("   ", x)
    if not apply:
        print("（dry-run，未写文件）")


if __name__ == "__main__":
    main()
