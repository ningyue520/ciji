# -*- coding: utf-8 -*-
"""把「遮盖中文」候选样式的原始截图拼成对照页（内嵌 base64，避免 file:// 相对路径被挡）。
   生成的 _tmp/*.html 再用 _shot_eval.js 截成 PNG。"""
import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / '遮盖样式截图'
SRC = ROOT / '原图'
# 「B 加长版」重截的图放这里；同名优先取新图（2026-11-09 用户选定 B 并要求加长）
SRC2 = ROOT / '原图2'
OUT = ROOT / '_tmp'
OUT.mkdir(parents=True, exist_ok=True)

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#EFE9DA;font-family:"Microsoft YaHei","PingFang SC",sans-serif;color:#3A342B;}
.hd{background:#3A342B;color:#FFF9EC;padding:15px 22px;}
.hd h1{margin:0;font-size:19px;letter-spacing:.3px;}
.hd p{margin:5px 0 0;font-size:12px;opacity:.82;line-height:1.6;}
.grid{display:flex;flex-wrap:wrap;gap:14px;padding:15px 20px;align-items:flex-start;}
.c{background:#FBF7EA;border:1px solid #D8CCAC;border-radius:10px;padding:9px;
   display:flex;flex-direction:column;gap:7px;}
.cap{font-size:12.5px;font-weight:700;color:#5B4A2C;min-height:18px;line-height:1.5;}
.cap small{font-weight:400;color:#8A7C60;font-size:11px;}
img{display:block;border:1px solid #E3D8BA;border-radius:6px;background:#fff;}
.note{background:#FBF7EA;border:1px solid #D8CCAC;border-radius:10px;padding:12px 14px;
      font-size:12px;line-height:1.85;color:#4A4238;}
.note b{color:#8A5A18;}
.ft{padding:0 22px 18px;font-size:11.5px;color:#6B5B3E;line-height:1.75;}
"""


def im(name, w=None, h=None):
    p = (SRC2 / name) if (SRC2 / name).exists() else (SRC / name)
    b = 'data:image/png;base64,' + base64.b64encode(p.read_bytes()).decode()
    style = ('width:%dpx' % w) if w else ('height:%dpx' % h)
    return '<img src="%s" style="%s">' % (b, style)


def col(cap, body, fixed=None):
    st = ('width:%dpx;' % fixed) if fixed else ''
    return '<div class="c" style="%s"><div class="cap">%s</div>%s</div>' % (st, cap, body)


def page(title, sub, cols, width, foot=''):
    h = ('<!doctype html><html><head><meta charset="utf-8"><style>%s'
         'body{width:%dpx;}</style></head><body>'
         '<div class="hd"><h1>%s</h1><p>%s</p></div>'
         '<div class="grid">%s</div>'
         '<div class="ft">%s</div></body></html>') % (CSS, width, title, sub, ''.join(cols), foot)
    return h


def save(name, h):
    (OUT / (name + '.html')).write_text(h, encoding='utf-8')
    print(name, len(h) // 1024, 'KB')


PLAN = [
    ('现状 · 铺满的虚线空框', 'now', '324 宽真机比例 · 浅色'),
    ('A · 小胶囊', 'a', '最省地方'),
    ('B · 斜纹遮罩条', 'b', '最像「被盖住」'),
    ('C · 骨架短线', 'c', '最轻'),
    ('D · 居中按钮', 'd', '最好按'),
]

NOTE = ('<div class="note" style="width:324px">'
        '<b>这次要解决的就一件事</b><br>'
        '现状那个空框在 324 宽下量到 <b>172 / 174 px</b>，等于把释义栏整个铺满，'
        '还跟行一样高，一屏看下去像一排没填的表格。<br><br>'
        'A / C / D 都<b>不再画大框</b>，宽度只占 49% ~ 68%：'
        'A 86px、C 119px、D 91px。<br><br>'
        '<b>B 已按你选的加长</b>：斜纹条从 132px 拉到 <b>174px</b>，'
        '跟点开后的释义框一样长；但只有 26px 高、里面有斜纹，'
        '不会变回原来那个整行高的空框。<br><br>'
        '点开之后（预览一行 / 全部释义）四个版本完全一样，'
        '只有「全盖」这一态长相不同。</div>')

for th, tag in [('light', '01_五方案对照_浅色'), ('dark', '02_五方案对照_深色')]:
    cols = [col('%s<br><small>%s</small>' % (n, s), im('%s_%s.png' % (k, th), w=324), 344)
            for n, k, s in PLAN]
    cols.append(col('怎么看这张图<br><small>数字是 324 宽下量出来的</small>', NOTE, 344))
    save(tag, page('遮盖中文 · 五个样子一次看完（%s）' % ('浅色' if th == 'light' else '深色'),
                   '左上是现在被吐槽的样子，其余四个是候选。每张都是 324 宽真机比例；点开 A~D 的任一行会照常展开释义。',
                   cols, 1120,
                   '四套主题都跟着主程序取色走，深色这张是同一组图换主题拍的。'))

save('03_自适应_五档宽度', page(
    '自适应 · 同一套版式拖过 280 ~ 460',
    'A 方案不变任何代码，只改屏宽。按钮不换行、遮盖键不被挤出、单词列和释义列不挤压、右边箭头都在。',
    [col('%d px 宽<br><small>按真实屏宽等比缩到 60%%</small>' % w,
         im('A_w%d.png' % w, w=round(w * .6)), round(w * .6) + 20)
     for w in (280, 324, 360, 412, 460)],
    1320,
    '字号、按钮内边距、骨架/斜纹宽度都按「模拟屏宽」算，不写死像素，也不依赖浏览器视口；'
    '30 组（5 版本 × 6 档宽度）自动量测无越界、无换行、无横向溢出。'))

save('04_三态点击', page(
    '点一下会怎么变 · 以 A 为例',
    '顶部「遮盖中文」键和每一行都是同一个三态循环；这次改的只是第一态，后两态跟现在完全一样。',
    [col(n, im('A_st%d.png' % i, w=324), 344)
     for i, n in enumerate(('① 全盖 · 小胶囊', '② 预览一行 · 第一条释义', '③ 全部释义 · 展开每个义项'))],
    1120,
    '再点一下回到 ①。行级状态各管各的，点某一行不会把整页都掀开。'))

save('05_四主题', page(
    '四套主题都跟得上',
    'A 方案在浅色 / 深色 / 海军蓝 / 冰蓝下的样子。颜色一律读主题变量，没有写死任何一套底色。',
    [col(n, im('a_%s.png' % k, w=270) if k in ('light', 'dark') else im('A_%s.png' % k, w=270), 290)
     for k, n in [('light', '浅色'), ('dark', '深色'), ('navy', '海军蓝'), ('ice', '冰蓝')]],
    1270))

save('06_极窄极宽_BC', page(
    '最容易出问题的两个版本，在最窄和最宽屏',
    'B 加长后按释义栏宽度铺满（不是写死像素），C 的骨架线按屏宽算；280 极窄和 460 极宽下都左右对齐、不会溢出。',
    [col('%s · %d px 宽' % (v, w), im('%s_w%d.png' % (v, w), h=300))
     for v in ('B', 'C') for w in (280, 460)],
    1120,
    '统一按 300px 高展示，宽度按原图比例自动算，所以宽屏那两张明显更宽 —— 这正是自适应该有的样子。'))

# 07 · 用户选定 B 后要求「再长一点，跟展开之后一样长」的专门对照
save('07_B加长_跟展开一样长', page(
    'B · 斜纹条已加长：盖住多长，点开就多长',
    '左起：改前的短斜纹（132px）→ 改后（174px）→ 预览一行（174px）→ 全部释义（174px）。'
    '四张都是 324 宽真机比例，释义栏左右边缘完全对齐。',
    [col('%s<br><small>%s</small>' % (n, s), im(f, w=324), 344)
     for n, s, f in [
        ('① 改前 · 短斜纹', '只有 132px，右边空一截', 'B_old_light.png'),
        ('② 改后 · 已加长', '174px，从左边盖到右边', 'b_light.png'),
        ('③ 点一下 · 预览一行', '释义框也是 174px', 'B_st1.png'),
        ('④ 再点 · 全部释义', '同一块地方，不跳宽', 'B_st2.png'),
     ]],
    1460,
    '只把横向拉长，高度仍是 26px 的一条窄带，里面有斜纹填充 —— 不会变回被吐槽的整行高虚线空框。'
    '实测 280 / 324 / 412 / 460 四档屏宽 × 浅色 / 深色 / 海军蓝 / 冰蓝四主题，'
    '遮条宽度与预览框、完整释义框逐像素相等，16 组全绿；另跑 5 版本 × 6 档宽度 30 组自适应量测也全绿。'))

# 08 · 加长后四主题 + 极窄极宽
save('08_B加长_四主题与窄宽屏', page(
    'B 加长后 · 四套主题、最窄最宽都跟得上',
    '斜纹条宽度只用 100% + max-width:100%，跟着释义栏走，不写死像素，所以换主题、换屏宽都不会错位。',
    [col(n, im('b_%s.png' % k, w=270), 290)
     for k, n in [('light', '浅色'), ('dark', '深色'), ('navy', '海军蓝'), ('ice', '冰蓝')]]
    + [col('%d px 宽' % w, im('B_w%d.png' % w, h=300), 300) for w in (280, 460)],
    1320,
    '四主题的颜色一律读主题变量；窄宽两张按 300px 高展示，宽度按原图比例自动算。'))
