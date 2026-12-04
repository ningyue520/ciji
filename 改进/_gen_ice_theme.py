# -*- coding: utf-8 -*-
"""生成第 4 套外观「浅蓝」(theme-ice) 的颜色覆盖块。

思路：浅蓝是**浅色**的冷色变体，结构与浅色完全一样，只是把暖米/棕/金
换成蓝白/蓝灰/蓝。所以不手写几百条规则，而是把样式表里「所有浅色规则」
按色相自动重映射一份，前面加 `body.theme-light.theme-ice`。

映射规则（HSL）：
  · 色相 25°~68°（米、纸、棕、金、橙）→ 改到 212°（蓝），饱和度略降
  · 明度 >88% 的（纸张面）再提亮一点，显得干净
  · 其他色相（红笔 0-10°、绿 120°、蓝 213°）全部不动 —— 它们是语义色
  · 红笔 #C64032(5°) / 详情砖红 #B5524D(2°) 因此保持原样

⚠ 2026-10-24 修订（重要，别再犯）：
  旧版把命中的**整条规则 body 原样复制**，于是 body 的
  `padding:22px 14px 60px` 也进了 `body.theme-light.theme-ice{}`——
  它的优先级压过 `body.mobile-mode{padding:0}`，手机端凭空多出
  左右 14px、上 22px、下 60px 内边距，整页看起来「缩水」了一圈；
  `.card` 的 padding / border-radius 也被一起带过去，卡片被压成胶囊。
  现在改成**逐条声明过滤**：只保留颜色类属性，border 简写只提炼成
  `*-color`，padding/width/font-size/display/transform 等一律丢弃。
  浅蓝永远只能改颜色，改不动布局。

运行：python _gen_ice_theme.py            # 只打印统计，不写文件
      python _gen_ice_theme.py --write    # 写回源码（替换已有的 ICE 块）
"""
import io, re, sys, colorsys

SRC = r"D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html"
MARK_B = "/* ===== ICE-THEME-BEGIN 自动生成，别手改（见 改进/_gen_ice_theme.py） ===== */"
MARK_E = "/* ===== ICE-THEME-END ===== */"

# 只允许出现在 ice 块里的属性（纯颜色类）
KEEP = {
    "color", "background", "background-color", "background-image",
    "box-shadow", "text-shadow", "outline-color",
    "fill", "stroke", "stop-color", "caret-color", "accent-color",
    "border-color", "border-top-color", "border-right-color",
    "border-bottom-color", "border-left-color",
    "column-rule-color", "text-decoration-color",
    "-webkit-text-fill-color", "-webkit-text-stroke-color",
}
# 含颜色的简写：只提炼颜色，宽度/线型丢掉
BORDER_SHORT = {
    "border": "border-color",
    "border-top": "border-top-color",
    "border-right": "border-right-color",
    "border-bottom": "border-bottom-color",
    "border-left": "border-left-color",
    "outline": "outline-color",
    "column-rule": "column-rule-color",
    "text-decoration": "text-decoration-color",
}

COLOR_TOKEN = re.compile(
    r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b|rgba?\([^)]*\)|hsla?\([^)]*\)"
)

# 人工补丁位（当前为空）。
# 曾经这里要补 `.btn.primary`：因为旧前缀特异性过高，把组合选择器的底色压掉，
# 出现「白底白字空框」。改用 :where() 前缀后这类反超不再发生，补丁已移除。
# 以后若真遇到个别组合选择器仍需单独指定，写在这里。
FIXUPS = ""


def hex2rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def remap_one(r, g, b):
    hh, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    deg = hh * 360.0
    if not (25.0 <= deg <= 68.0):
        return None
    nh = 212.0 / 360.0
    ns = min(0.60, s * 0.88)
    nl = l
    if l > 0.88:
        nl = min(0.985, l + 0.02)
    elif l < 0.35:
        nl = min(0.40, l + 0.04)      # 深棕文字稍提亮，蓝底上才不发闷
    rr, gg, bb = colorsys.hls_to_rgb(nh, nl, ns)
    return int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255))


def fix_hex(m):
    r, g, b = hex2rgb(m.group(0))
    out = remap_one(r, g, b)
    if not out:
        return m.group(0)
    return "#%02X%02X%02X" % out


def fix_rgb(m):
    try:
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        a = m.group(4)
    except Exception:
        return m.group(0)
    out = remap_one(r, g, b)
    if not out:
        return m.group(0)
    a = ("," + a) if a is not None else ""
    return "rgba(%d,%d,%d%s)" % (out[0], out[1], out[2], a)


def remap(val):
    val = re.sub(r"#[0-9A-Fa-f]{6}\b", fix_hex, val)
    val = re.sub(r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(?:,\s*([\d.]+)\s*)?\)",
                 fix_rgb, val)
    return val


def strip_comments(css):
    """把 /* */ 换成等长空白（保留换行），免得注释里的括号/花括号干扰解析。"""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    return re.sub(r"/\*.*?\*/", blank, css, flags=re.S)


def split_decls(body):
    """按顶层分号切声明（忽略 url()/rgba() 里的分号）。"""
    out, depth, cur = [], 0, ""
    for ch in body:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == ";" and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return out


def pick_colors(body):
    """只挑颜色声明，返回 (声明列表, 是否真的有颜色被改)。"""
    kept, changed, seen = [], False, set()
    for decl in split_decls(body):
        decl = decl.strip()
        if not decl or ":" not in decl:
            continue
        prop, val = decl.split(":", 1)
        prop = prop.strip()
        val = val.strip()
        if not prop:
            continue

        # 组件级自定义属性（--mean-bg 这类）本身可能就是颜色，照映射
        if prop.startswith("--"):
            if prop in seen:
                continue
            seen.add(prop)
            nv = remap(val)
            if nv != val:
                changed = True
            kept.append(prop + ":" + nv)
            continue

        low = prop.lower()
        if low in BORDER_SHORT:
            m = COLOR_TOKEN.search(val)
            if not m:
                continue
            nv = remap(m.group(0))
            if nv == m.group(0):
                continue
            target = BORDER_SHORT[low]
            if target in seen:
                continue
            seen.add(target)
            changed = True
            kept.append(target + ":" + nv)
            continue

        if low not in KEEP:
            continue          # 布局/尺寸/字体/变换：一律不进 ice 块
        if low in seen:
            continue
        seen.add(low)
        nv = remap(val)
        if nv != val:
            changed = True
        kept.append(prop + ":" + nv)

    return kept, changed


def prefix(sel):
    """给选择器加 ice 前缀，用 :where() 把主题链的特异性清零。

    关键（2026-10-24 第二次踩坑）：
      ice 块在样式表最末尾。如果前缀写成 `body.theme-light.theme-ice .chip`，
      特异性 (0,3,1) 会**压过** `.chip.active`(0,2,0) —— 于是选中的书/排序
      胶囊从「深底白字」变成「白底」，按钮、徽标这些状态类全被冲掉，
      表现就是「浅蓝下一堆控件都变白了」。
      换成 `:where(body.theme-light.theme-ice) .chip`，特异性仍是 (0,1,0)，
      与原规则同权重、只靠「在后面」胜出；`.chip.active` 照样赢。
      布局类同理：`body.mobile-mode{padding:0}` 的特异性 (0,1,1) 也压得住它，
      再不会把 body 的内边距改回桌面值。
    """
    sel = sel.strip()
    if not sel:
        return None
    if "theme-dark" in sel or "theme-navy" in sel or "theme-ice" in sel:
        return None
    if ":root" in sel or re.search(r"(^|[\s,>])html\b", sel):
        return None
    if sel.startswith("@"):
        return None
    if re.match(r"^body\b", sel):
        # body 自己的颜色规则：保留元素选择器 (0,0,1)，同级撞序赢
        return "body:where(.theme-light.theme-ice)" + sel[4:]
    if re.match(r"^\*\b", sel) or sel.startswith("*"):
        return None
    return ":where(body.theme-light.theme-ice) " + sel


def parse_rules(css):
    """切出顶层规则 [(selector, body)]；@media 等整块跳过。"""
    rules, i, n, buf = [], 0, len(css), ""
    while i < n:
        ch = css[i]
        if ch == "{":
            sel = buf.strip()
            depth, j = 1, i + 1
            while j < n and depth:
                if css[j] == "{":
                    depth += 1
                elif css[j] == "}":
                    depth -= 1
                j += 1
            body = css[i + 1:j - 1]
            buf = ""
            if sel and not sel.startswith("@"):
                rules.append((sel, body))
            i = j
            continue
        buf += ch
        i += 1
    return rules


def main():
    s = io.open(SRC, encoding="utf-8").read()
    # 去掉旧块
    if MARK_B in s:
        a = s.index(MARK_B)
        b = s.index(MARK_E) + len(MARK_E)
        s = s[:a] + s[b:]
    css_start = s.index("<style>") + 7
    css_end = s.index("</style>")
    css = strip_comments(s[css_start:css_end])

    out = []
    n_color_rules = 0
    for sel, body in parse_rules(css):
        kept, changed = pick_colors(body)
        if not kept or not changed:
            continue
        p = prefix(sel)
        if not p:
            continue
        outs = []
        for one in sel.split(","):
            q = prefix(one)
            if q:
                outs.append(q)
        if not outs:
            continue
        n_color_rules += 1
        out.append(",".join(outs) + "{\n  " + ";\n  ".join(kept) + ";\n}")

    head = MARK_B + "\n"
    head += ("/* 浅蓝主题 = 浅色结构 + 冷色重映射。本文件只含颜色声明，\n"
             "   不会覆盖任何尺寸/间距/字体 —— 想调浅蓝的排版请改浅色原样式。 */\n")
    head += ("body.theme-light.theme-ice{"
             "--paper:#E9F1FA;--paper-deep:#DCE8F5;--paper-line:#C6D8EA;"
             "--ink:#17293B;--ink-soft:#42586D;--ink-faint:#7B91A7;"
             "--gold:#2F6FB5;--blue:#2F6FB5;--red:#B5524D;--green:#2E7D6B;}\n")
    block = head + "\n".join(out) + "\n" + FIXUPS + MARK_E + "\n"

    # 自检：ice 块里不许出现布局属性
    bad = re.findall(r"(?m)^\s*(padding|margin|width|height|display|flex|gap|position"
                     r"|font-size|line-height|letter-spacing|transform|border-radius"
                     r"|min-height|max-width|overflow|grid-template[^:]*)[-a-z]*\s*:",
                     block)
    print("规则数:", n_color_rules, " 字符数:", len(block), " 布局属性残留:", len(bad))
    if bad:
        print("!! 仍有布局属性:", sorted(set(bad))[:10])

    if "--write" in sys.argv:
        s = s[:css_end] + block + s[css_end:]
        io.open(SRC, "w", encoding="utf-8", newline="").write(s)
        print("已写入", SRC)
    else:
        print(block[:400])


main()
