# -*- coding: utf-8 -*-
"""r8c：释义框「刚好放下」判定加容差 —— 允许吃掉底部留白，避免差 2-3px 就误判溢出"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

old = u"""  let over=false;
  for(let i=0;i<MEAN_TIERS.length;i++){
    applyMeanTier(mean, MEAN_TIERS[i]);
    if(mean.scrollHeight<=mean.clientHeight+1){ over=false; break; }   /* 整段放得下，停 */
    over=true;
  }"""
new = u"""  /* 容差：padding-bottom 属于可视区，内容溢进底部留白里其实一行字都不少。
     不加容差时「差 2px」也会判成溢出，白白多出一个箭头（back 这种 5 义项的词就中招）。 */
  const padBot=parseFloat(getComputedStyle(mean).paddingBottom)||0;
  const tol=Math.min(6, padBot);
  let over=false;
  for(let i=0;i<MEAN_TIERS.length;i++){
    applyMeanTier(mean, MEAN_TIERS[i]);
    if(mean.scrollHeight<=mean.clientHeight+tol){ over=false; break; }   /* 整段放得下，停 */
    over=true;
  }"""
assert s.count(old)==1, "锚点不唯一 %d" % s.count(old)
s = s.replace(old,new,1)
io.open(P,"w",encoding="utf-8").write(s)
print("ok: 容差已加")
