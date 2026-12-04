# -*- coding: utf-8 -*-
"""去掉浅色装饰图里「假透明」的棋盘格底色。

ImageGen 出的透明底图其实把棋盘格画进了像素（两色交替：约 #F5F2EF / #E1DDD9），
贴到页面上就会透出方格。正文用的是 multiply 混合，纯白 = 完全透明，
所以只要把「亮且无明显色偏」的像素推到纯白，格子和纸底一起消失，
楼阁的墨线、桃枝的粉、远山的淡蓝（都带暗部/色偏）不受影响。

用法：python _deco_clean.py            # 生成预览，不覆盖
      python _deco_clean.py --write    # 覆盖 _assets/deco_ink.png
"""
import sys
from PIL import Image, ImageFilter

SRC = r"D:/软件实现/单词记忆软件/改进/_assets/deco_ink.png"
PRE = r"D:/软件实现/单词记忆软件/改进/_assets/deco_ink_clean.png"

LIGHT_FLOOR = 200      # 三个通道都要亮过它
CHROMA_MAX = 18        # 且三通道差距小于它（= 没有明显色偏）


def clean(im):
    im = im.convert("RGB")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if min(r, g, b) >= LIGHT_FLOOR and (max(r, g, b) - min(r, g, b)) <= CHROMA_MAX:
                px[x, y] = (255, 255, 255)
    # 白化边界会有硬边，轻微收缩让线描不被啃掉
    return im


def leak_score(im):
    """角落 40x40 的平均色偏，越接近 0 说明格子越干净。"""
    w, h = im.size
    tot = 0
    n = 0
    for x0, y0 in ((0, 0), (w - 40, 0), (0, h - 40), (w - 40, h - 40)):
        for y in range(y0, y0 + 40):
            for x in range(x0, x0 + 40):
                r, g, b = im.getpixel((x, y))
                tot += (255 - r) + (255 - g) + (255 - b)
                n += 1
    return tot / n / 3


im = Image.open(SRC)
print("原图:", im.size, " 角部残留:", round(leak_score(im), 2))
out = clean(im)
print("处理后角部残留:", round(leak_score(out), 2))

if "--write" in sys.argv:
    out.save(SRC, optimize=True)
    print("已覆盖", SRC)
else:
    out.save(PRE, optimize=True)
    print("预览:", PRE)
