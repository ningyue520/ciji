# -*- coding: utf-8 -*-
"""短语单行字号实测（只读）。

用法：python 改进/_phrase_fit.py

用 Georgia Bold 真实字宽，计算每条短语在给定可用宽度下“单行放得下的最大整数字号”。
不依赖浏览器，不修改任何文件。
"""
import json
import re
from PIL import ImageFont

SRC = r"D:/软件实现/单词记忆软件/下方中文释义版/源码/wordnote_ph.js"
FONT_PATH = r"C:/Windows/Fonts/georgiab.ttf"

raw = open(SRC, encoding="utf-8").read()
m = re.search(r"WN_PH\s*=\s*(\{.*\})\s*;?\s*$", raw, re.S)
PH = json.loads(m.group(1))


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"\*\*", "", s).lower()).strip()


# 只量真短语：去掉“短语==父词”的裸词占位（2,329 条）
PHRASES = [
    re.sub(r"\*\*", "", a[0])
    for w, arr in PH.items()
    for a in arr
    if norm(a[0]) != norm(w)
]

FONT = ImageFont.truetype(FONT_PATH, 100)


def width(text, px):
    return FONT.getlength(text) * px / 100.0


def needed(text, avail):
    lo, hi = 8, 40
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if width(text, mid) <= avail:
            lo = mid
        else:
            hi = mid - 1
    return lo


def report(avail):
    sizes = [needed(t, avail) for t in PHRASES]
    sizes.sort()
    print(
        "可用宽 %.1fpx：最差 %dpx｜<18px %d 条｜<16px %d 条｜<14px %d 条"
        % (avail, sizes[0],
           sum(1 for x in sizes if x < 18),
           sum(1 for x in sizes if x < 16),
           sum(1 for x in sizes if x < 14))
    )


if __name__ == "__main__":
    print("真短语条数:", len(PHRASES))
    # 274.5 = 360dp 屏卡片英文可用宽（视口 360 - view 左右各 10 - 卡片 6.6% - padding 40 - 边框 3）
    # 237.2 = 320dp 屏同口径
    for avail in (274.5, 260, 237.2, 220):
        report(avail)
    print("\n样例（单行最小字号，可用宽 274.5px）:")
    for t in [
        "take part in",
        "look forward to",
        "the early bird catches the worm",
        "from the bottom of one's heart",
        "cleanliness is next to godliness",
        "the last straw breaks the camel",
    ]:
        print("  %-42s %dpx" % (t, needed(t, 274.5)))