# -*- coding: utf-8 -*-
"""r8d：滚动提示箭头从「底部居中」挪到「右下角」

用户反馈（2026-10-23）：居中的箭头正好压在第 4/5 行释义上，挡住看。
只保留右下角一个小小的向下箭头，渐隐也收一点，别再糊住文字。
"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1); print("ok:", tag)

# 1) 渐隐层：46px 三层渐变 -> 40px 三层，峰值略降，字不要糊成一团
rep(u""".card .mean .mean-more::before{
  content:"";position:absolute;left:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));right:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));
  bottom:0;height:32px;
  background:linear-gradient(to bottom,rgba(241,234,213,0),rgba(241,234,213,.97));
}""",
u""".card .mean .mean-more::before{
  content:"";position:absolute;left:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));right:calc(-1 * var(--mt-pad,var(--cd-mean-pad)));
  bottom:0;height:40px;
  /* 三层渐变：两层时最后一行的下半截是「硬切」，看着还是半截行；
     三层让字慢慢化掉，同时峰值不到全不透明，底下的字仍看得出轮廓 */
  background:linear-gradient(to bottom,
    rgba(241,234,213,0) 0%,
    rgba(241,234,213,.5) 40%,
    rgba(241,234,213,.86) 72%,
    rgba(241,234,213,.98) 100%);
}""", "渐隐层")

# 2) 箭头：居中 -> 右下角
rep(u""".card .mean .mean-more::after{
  content:"";position:absolute;left:50%;bottom:6px;width:7px;height:7px;
  border-right:1.6px solid #BCAE8E;border-bottom:1.6px solid #BCAE8E;
  border-radius:1px;
  transform:translateX(-50%) rotate(45deg);
  animation:moreHint 1.9s ease-in-out infinite;
}
@keyframes moreHint{
  0%,100%{transform:translateX(-50%) translateY(-1.5px) rotate(45deg);opacity:.5;}
  50%    {transform:translateX(-50%) translateY(1.5px)  rotate(45deg);opacity:.95;}
}""",
u""".card .mean .mean-more::after{
  content:"";position:absolute;right:9px;bottom:7px;width:7px;height:7px;
  border-right:1.6px solid #BCAE8E;border-bottom:1.6px solid #BCAE8E;
  border-radius:1px;
  transform:rotate(45deg);
  animation:moreHint 1.9s ease-in-out infinite;
}
/* 箭头放右下角：居中会正好压住最后一行释义的字（用户 2026-10-23 反馈）。
   右下角这块本来就只有行尾空白，动一动不会挡住内容。 */
@keyframes moreHint{
  0%,100%{transform:translateY(-1.5px) rotate(45deg);opacity:.5;}
  50%    {transform:translateY(1.5px)  rotate(45deg);opacity:.95;}
}""", "箭头移至右下角")

io.open(P, "w", encoding="utf-8").write(s)
print("完成")
