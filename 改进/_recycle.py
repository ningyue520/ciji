# -*- coding: utf-8 -*-
"""删除回收站 —— 所有「剪切」操作必须走这里，禁止直接删行。

为什么要有这东西：
    派生词 / 屈折是「生成器产物」，改 md 会被下次重跑覆盖。
    所以真正的删除动作是「写进排除表」，让生成器不再产出。
    但排除表只有 `词头<TAB>形式` 两列，判错时看不出为什么删、原文长什么样。
    于是把删掉的原行完整抄进 `拓展/_已删除/`，想加回来看这个文件就能原样贴回去。

用法：
    from _recycle import cut, load_excl
    cut("派生词", shard="A_1", head="action", form="act", raw="| act | n. | 行动 | 词根 | 词典 |",
        reason="M 纯动名词：本词屈折形式，无独立义项")

命令行：
    python 改进/_recycle.py list 派生词        # 看待删/已删记录
    python 改进/_recycle.py find action       # 查某个词头删过什么
"""
import os, sys, datetime

ROOT = r"D:/软件实现/单词记忆软件"
RECYCLE = os.path.join(ROOT, "拓展/_已删除")
EXCL_DERIV = os.path.join(ROOT, "改进/_fam_exclude.txt")
EXCL_INFLECT = os.path.join(ROOT, "改进/_inflect_exclude.txt")

HEADER = """# {kind} · 已删除记录

> 用途：所有从 {src} 剪切出来的行原样存在这里，判错可以贴回去。
> 恢复方式见文末「恢复办法」。
>
> 去掉原因代码：`M` 纯机械派生（本词屈折形式，无独立义项）/ `X` 英语里不存在这个形式
>   / `W` 词性标错 / `D` 重复或释义残缺 / `R` 关系判错 / `F` 形态错误（拼写、音变不对）
"""


def _path(kind):
    os.makedirs(RECYCLE, exist_ok=True)
    d = datetime.date.today().isoformat()
    return os.path.join(RECYCLE, f"{kind}_{d}.md")


def cut(kind, shard, head, form, raw, reason):
    """把一行剪进回收站。kind = 派生词 / 屈折"""
    p = _path(kind)
    new = not os.path.exists(p)
    with open(p, "a", encoding="utf-8") as f:
        if new:
            src = "06_派生词" if kind == "派生词" else "05_屈折变化"
            f.write(HEADER.format(kind=kind, src=src))
        f.write(f"\n- **{head}** → `{form}`　分片 {shard}\n  - 原文 `{raw}`\n  - 原因 {reason}\n")
    return p


def load_excl(path):
    """读排除表：返回 {(词头小写, 形式小写)} 或加了块的集合"""
    out = set()
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        c = line.split("\t")
        if len(c) >= 2:
            out.add((c[0].strip().lower(), c[1].strip().lower()))
    return out


def add_excl(path, rows, note=""):
    """往排除表追加，自动去重 + 保持文件头注释"""
    old = load_excl(path)
    new = [r for r in rows if (r[0].lower(), r[1].lower()) not in old]
    if not new:
        return 0
    with open(path, "a", encoding="utf-8") as f:
        if note:
            f.write(f"\n# {note}\n")
        for a, b in new:
            f.write(f"{a}\t{b}\n")
    return len(new)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        kind = sys.argv[2] if len(sys.argv) > 2 else "派生词"
        p = _path(kind)
        if not os.path.exists(p):
            print("今天还没有删除记录：", p)
            return
        print(open(p, encoding="utf-8").read())
    elif cmd == "find":
        key = sys.argv[2].lower()
        for kind in ("派生词", "屈折"):
            p = _path(kind)
            if not os.path.exists(p):
                continue
            for line in open(p, encoding="utf-8"):
                if f"**{key}**" in line.lower() or f"**{sys.argv[2]}**" in line:
                    print(kind, line.rstrip())
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
