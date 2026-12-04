# -*- coding: utf-8 -*-
"""r10d：翻面详情的样式 + 近义词符号 + 易混助记 + toast 变淡"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1); print("ok:", tag)

# ---------------------------------------------- 1) 主题变量也挂到卡片背面
rep(u"""#detailWrap{
  /* 详情页的一整套配色都收在这几个变量里，深浅三套主题各自覆盖，后面不用写三遍 */""",
u"""#detailWrap,.card.is-detail{
  /* 详情页的一整套配色都收在这几个变量里，深浅三套主题各自覆盖，后面不用写三遍 */""",
"变量挂卡片")

rep(u"""body.theme-dark #detailWrap{""", u"""body.theme-dark #detailWrap,body.theme-dark .card.is-detail{""", "深色变量")

rep(u"""body.theme-navy #detailWrap{""", u"""body.theme-navy #detailWrap,body.theme-navy .card.is-detail{""", "深蓝变量")

# ---------------------------------------------- 2) 近义词互换符号 / 易混助记
rep(u""".dt2-syn .c{color:var(--dt-soft);}""",
u""".dt2-syn .c{color:var(--dt-soft);}
/* 近义词前的互换标记：≈ 可替换 / ≈? 部分可换 / ≠ 不能换 */
.dt2-syn .sw{
  display:inline-block;margin-right:6px;padding:0 4px;border-radius:4px;
  font-style:normal;font-size:10px;font-weight:700;line-height:1.55;vertical-align:1.5px;
  border:1px solid var(--dt-chipbd);background:var(--dt-chipbg);color:var(--dt-soft);
}
.dt2-syn .sw.yes{border-color:#BCD8B0;background:#EAF3E6;color:#4E7A44;}
.dt2-syn .sw.no{border-color:#E3B7B1;background:#FBEAE7;color:#A4443C;}
body.theme-dark .dt2-syn .sw.yes,body.theme-navy .dt2-syn .sw.yes{background:#1B2A18;border-color:#3C5A32;color:#8FC27E;}
body.theme-dark .dt2-syn .sw.no,body.theme-navy .dt2-syn .sw.no{background:#2A1A18;border-color:#5A3430;color:#E89287;}
/* 易混词的助记口诀：换到下一行、淡一档，别跟区别说明抢注意力 */
.dt2-conf .dt2-tip{
  display:block;margin-top:5px;font-size:12px;line-height:1.7;color:#8A8374;
}
body.theme-dark .dt2-conf .dt2-tip{color:#8E96A3;}
body.theme-navy .dt2-conf .dt2-tip{color:#8FA3BA;}""", "近义词/易混样式")

# ---------------------------------------------- 3) 卡片翻面的容器样式
rep(u"""/* ================= 词书选择（设置页） ================= */""",
u"""/* ================= 卡片背面 = 详情（点击「详情」整张卡翻过来） =================
   高度本来就跟正面一样（卡片高度是 JS 钉死的），所以翻面不会跳。
   背面自己带一个滚动容器，卡片本身 overflow:hidden 负责裁圆角。 */
.card.is-detail{
  padding:0;display:block;
  background:#FBF7EC;
  transform-style:preserve-3d;backface-visibility:hidden;
}
body.theme-dark .card.is-detail{background:#101318;}
body.theme-navy .card.is-detail{background:#0E1F33;}
.card.is-detail .dtc{
  position:absolute;inset:0;overflow-y:auto;overflow-x:hidden;
  overscroll-behavior:contain;-webkit-overflow-scrolling:touch;
  scrollbar-width:none;
}
.card.is-detail .dtc::-webkit-scrollbar{display:none;}
/* 顶部条跟着滚：单词和关闭钮一直在手边 */
.card.is-detail .dtc-bar{
  position:sticky;top:0;z-index:3;
  display:flex;align-items:center;gap:7px;
  padding:16px 18px 10px;margin:0;
  background:inherit;
}
.card.is-detail{background-clip:padding-box;}
.card.is-detail .dtc-bar{background:#FBF7EC;}
body.theme-dark .card.is-detail .dtc-bar{background:#101318;}
body.theme-navy .card.is-detail .dtc-bar{background:#0E1F33;}
.card.is-detail .dtc-body{padding:2px 18px 30px;}
.card.is-detail .dt2-word{font-size:27px;}

/* ================= 词书选择（设置页） ================= */""", "卡片背面样式")

# ---------------------------------------------- 4) toast 变淡、变短
rep(u""".toast{
  background:var(--ink);color:var(--paper);border-radius:8px;
  padding:9px 16px;font-size:13px;box-shadow:0 4px 14px rgba(0,0,0,.25);
  animation:toast-in .2s ease;
  max-width:88vw;white-space:normal;word-break:break-word;line-height:1.4;text-align:left;
}""",
u"""/* 提示条：以前是实心墨色 + 阴影，存在感太强，还会挡住卡片底部按钮
   （用户 2026-10-23：太碍眼、挡眼）。改成半透明小胶囊，字号再小一档。 */
.toast{
  background:rgba(38,34,28,.74);color:#F6EFDF;border-radius:999px;
  padding:6px 14px;font-size:12px;box-shadow:none;letter-spacing:.2px;
  animation:toast-in .2s ease;
  max-width:84vw;white-space:normal;word-break:break-word;line-height:1.45;text-align:center;
  backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);
}
body.theme-dark .toast,body.theme-navy .toast{background:rgba(240,236,228,.16);color:#EDEFF3;}""",
"toast 变淡")

io.open(P, "w", encoding="utf-8").write(s)
print("完成")
