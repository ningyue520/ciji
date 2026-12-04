# -*- coding: utf-8 -*-
"""r9b：fitMeanBox 重写 —— 最多 4 行，4 行撑满框，第 5 行整行落到框外"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

i = s.find(u"function fitMeanBox(mean, card){")
if i < 0:
    print("!! 找不到 fitMeanBox"); sys.exit(1)
j = s.find(u"\n}\n", i)
old = s[i:j+2]
print("旧函数 %d 字符" % len(old))

new = u"""/* 一个框最多显示 4 行 —— 5 行虽然压得下，但行行都贴在一起很难看（用户 2026-10-23）。
   超过 4 行时不再让第 5 行露半截（半截行正是他一开始抱怨的东西），
   而是把「4 行 + 4 个间隙 + 上下内边距」均分成 5 份：
     X = (框高 - 4 行高度和) / 5
   上下内边距和每个行间距都取 X，第 5 行正好落在框的下沿之外，一格都不露。
   这样既没有半截行，也不需要渐隐去糊字。 */
const MEAN_MAX_ROWS=4;
function applyMeanCap(mean,x){
  const px=Math.max(4, Math.round(x*10)/10);
  mean.style.setProperty("--mt-pt", px+"px");
  mean.style.setProperty("--mt-pb", px+"px");
  /* 行间距 = margin-top(g) + 1px 虚线 + padding-top(g+1) = 2g+2，要等于 X */
  mean.style.setProperty("--mt-gap", Math.max(0, (px-2)/2)+"px");
  mean.style.setProperty("--mt-sp", "0px");
}
function fitMeanBox(mean, card){
  if(!mean) return;
  const senses=[].slice.call(mean.querySelectorAll(".sense"));
  if(!senses.length){
    mean.classList.remove("has-more","at-end","is-overflow");
    return;
  }
  if(!mean.querySelector(".mean-more")){
    const sp=document.createElement("span");
    sp.className="mean-more";
    mean.appendChild(sp);      /* <span>：不抢 div 的 :last-of-type，内容才会保持居中 */
  }
  const ch=mean.clientHeight||0;
  if(!ch) return;
  const n=senses.length;
  const cap=Math.min(n, MEAN_MAX_ROWS);
  let over=false;

  if(n<=MEAN_MAX_ROWS){
    /* 4 行以内：整段放下，首尾 auto 外边距负责垂直居中 */
    mean.style.removeProperty("--mt-pt");
    mean.style.removeProperty("--mt-pb");
    for(let i=0;i<MEAN_TIERS.length;i++){
      applyMeanTier(mean, MEAN_TIERS[i]);
      /* 容差：溢进底部留白里的那点其实一个字都不少，不算溢出 */
      if(mean.scrollHeight<=ch+Math.min(6, MEAN_TIERS[i].pad)){ over=false; break; }
      over=true;
    }
  }else{
    /* 5 行以上：找出「能让 4 行撑满、又还剩至少 6px 呼吸」的最宽松一档 */
    over=true;
    let done=false;
    for(let i=0;i<MEAN_TIERS.length;i++){
      const t=MEAN_TIERS[i];
      applyMeanTier(mean, t);
      mean.style.setProperty("--mt-pt", t.pad+"px");
      mean.style.setProperty("--mt-pb", t.pad+"px");
      mean.style.setProperty("--mt-sp", "0px");
      const last=senses[cap-1];
      const contentH=last.offsetTop - t.pad + last.offsetHeight;   /* cap 行 + (cap-1) 个行距 */
      const gu=2*t.gap+2;                                          /* 当前行距单位 */
      const rowsH=contentH-(cap-1)*gu;                             /* 只算 cap 行本身 */
      const x=(ch-rowsH)/(cap+1);
      if(x>=6){ applyMeanCap(mean,x); done=true; break; }
    }
    if(!done) applyMeanCap(mean, 6);   /* 极端长句：兜底，允许溢出 */
  }

  mean.classList.toggle("is-overflow", over);
  mean.classList.toggle("has-more", over);
  mean.classList.remove("at-end");
  if(!over) mean.scrollTop=0;
  if(card) card.classList.toggle("mean-over", over);
  if(!mean.dataset.moreBound){
    mean.dataset.moreBound="1";
    mean.addEventListener("scroll",()=>{
      if(!mean.classList.contains("has-more")) return;
      const atEnd=mean.scrollTop+mean.clientHeight>=mean.scrollHeight-8;
      mean.classList.toggle("at-end", atEnd);   /* 滚到底就把箭头淡出 */
    },{passive:true});
  }
}"""

s = s[:i] + new + s[j+2:]
io.open(P, "w", encoding="utf-8").write(s)
print("ok: fitMeanBox 已重写")
