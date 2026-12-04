# -*- coding: utf-8 -*-
"""r9：去掉渐隐虚条，只留右下角小箭头；一个框最多 4 行

用户 2026-10-23 第二次反馈：
  1. 那个渐隐的「虚条」看着像被什么东西盖住了 —— 去掉，只留箭头。
  2. 5 行太挤，一个框最多放 4 行。
做法：5 行以上时不再让第 5 行露半截，而是把「前 4 行 + 4 个间隙 + 上下内边距」
均分成 cap+1 份，让 4 行正好撑满框、第 5 行整行落到框外。
这样既没有半截行，也不需要渐隐遮挡。
"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1); print("ok:", tag)

# ---------------------------------------------------------------- 1. 删掉渐隐虚条
rep(u"""/* ---- 底部「下面还有」提示 ----
   以前义项多的时候，最后一行永远被截掉一半，得先拖一下才知道后面还有。
   sticky + bottom:0 让它一直贴在可视区底边（不随内容滚走），
   height:0 不占位置；上面压一层纸色渐隐，把那半截行糊掉，
   视觉上就只看见完整的 4 行 + 一个小箭头。滚到底自动淡出。 */
.card .mean .mean-more{
  position:sticky;bottom:0;flex:0 0 auto;
  display:none;width:100%;height:0;margin:0;
  pointer-events:none;z-index:2;
}
.card .mean.has-more .mean-more{display:block;}
.card .mean .mean-more::before{
  content:"";position:absolute;left:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));right:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));
  bottom:0;height:40px;
  /* 三层渐变：两层时最后一行的下半截是「硬切」，看着还是半截行；
     三层让字慢慢化掉，同时峰值不到全不透明，底下的字仍看得出轮廓 */
  background:linear-gradient(to bottom,
    rgba(241,234,213,0) 0%,
    rgba(241,234,213,.5) 40%,
    rgba(241,234,213,.86) 72%,
    rgba(241,234,213,.98) 100%);
}
.card .mean .mean-more::after{""",
u"""/* ---- 底部「下面还有」提示 ----
   只有一个右下角的淡色小箭头，不加任何渐变遮挡层
   （用户 2026-10-23：渐隐带像被东西盖住，挡着看字）。
   第 5 行起整行排到框外，框里永远是完整的一行不多不少。 */
.card .mean .mean-more{
  position:sticky;bottom:0;flex:0 0 auto;
  display:none;width:100%;height:0;margin:0;
  pointer-events:none;z-index:2;
}
.card .mean.has-more .mean-more{display:block;}
.card .mean .mean-more::after{""", "删除渐隐层")

# 深色/深蓝里的渐隐层覆盖一起删掉
rep(u"""body.theme-dark .card .mean .mean-more::before{
  background:linear-gradient(to bottom,rgba(16,19,24,0),rgba(16,19,24,.97));
}
body.theme-dark .card .mean .mean-more::after{border-color:#5C6472;}""",
u"""body.theme-dark .card .mean .mean-more::after{border-color:#5C6472;}""", "深色渐隐层")

rep(u"""body.theme-navy .card .mean .mean-more::before{
  background:linear-gradient(to bottom,rgba(14,31,51,0),rgba(14,31,51,.97));
}
body.theme-navy .card .mean .mean-more::after{border-color:#54697F;}""",
u"""body.theme-navy .card .mean .mean-more::after{border-color:#54697F;}""", "深蓝渐隐层")

# --------------------------------------------------- 2. 内边距拆成上下 / 左右两套
rep(u"""  margin:0;padding:var(--mt-pad,var(--cd-mean-pad));""",
u"""  margin:0;
  /* 上下内边距由 JS 按行数算（--mt-pt/--mt-pb），左右固定 15px ——
     左右跟着收紧会让「a. 后面的」贴着边框，很难看 */
  padding:var(--mt-pt,var(--mt-pad,var(--cd-mean-pad))) 15px var(--mt-pb,var(--mt-pad,var(--cd-mean-pad)));""",
"内边距拆上下左右")

io.open(P, "w", encoding="utf-8").write(s)
print("CSS 部分完成")
