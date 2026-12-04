# -*- coding: utf-8 -*-
"""r9c：4 行封顶 + 行距均分（修正框高取值时机 + 行数自动降级）"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

i = s.find(u"const MEAN_MAX_ROWS=4;")
if i < 0: print("!! 找不到 MEAN_MAX_ROWS"); sys.exit(1)
j = s.find(u"\n}\n", s.find(u"function fitMeanBox(mean, card){"))
new = u"""const MEAN_MAX_ROWS=4;
/* 让「前 cap 行」正好撑满释义框、下一行整行落到框外。
   框高按 ch = 上内边距 + cap 行 + cap 个行距 拆分（下内边距设 0，
   因为它在第 cap+1 行后面，属于框外，算进来会把行距算小）：
     ch = X + rowsH + cap*X  →  X = (ch - rowsH) / (cap + 1)
   行距单位 = margin-top(g) + 1px 虚线 + padding-top(g+1) = 2g+2，令其等于 X。 */
function applyMeanCap(mean,x){
  const px=Math.max(3, Math.round(x*10)/10);
  mean.style.setProperty("--mt-pt", px+"px");
  mean.style.setProperty("--mt-pb", "0px");
  mean.style.setProperty("--mt-gap", Math.max(0, (px-2)/2)+"px");
  mean.style.setProperty("--mt-sp", "0px");
  return px;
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
  const n=senses.length;
  let over=false;

  if(n<=MEAN_MAX_ROWS){
    /* 4 行以内：整段放下，首尾 auto 外边距负责垂直居中 */
    mean.style.removeProperty("--mt-pt");
    mean.style.removeProperty("--mt-pb");
    for(let i=0;i<MEAN_TIERS.length;i++){
      applyMeanTier(mean, MEAN_TIERS[i]);
      /* 容差：溢进底部留白里的那点其实一个字都不少，不算溢出 */
      if(mean.scrollHeight<=mean.clientHeight+Math.min(6, MEAN_TIERS[i].pad)){ over=false; break; }
      over=true;
    }
  }else{
    /* 5 行以上：先尽量排 4 行；4 行塞不下（义项太长）就降到 3 行 —— 
       宁可少显示一行，也不留半截行 */
    over=true;
    let done=false;
    for(let cap=MEAN_MAX_ROWS; cap>=2 && !done; cap--){
      for(let i=0;i<MEAN_TIERS.length;i++){
        const t=MEAN_TIERS[i];
        applyMeanTier(mean, t);
        mean.style.setProperty("--mt-pt", t.pad+"px");
        mean.style.setProperty("--mt-pb", t.pad+"px");
        mean.style.setProperty("--mt-sp", "0px");
        const last=senses[cap-1];
        const contentH=last.offsetTop - t.pad + last.offsetHeight;  /* cap 行 + (cap-1) 个行距 */
        const rowsH=contentH - (cap-1)*(2*t.gap+2);                 /* 只算 cap 行本身 */
        /* 框高会随内容轻微伸缩，所以算两轮让它收敛 */
        let x=0;
        for(let pass=0; pass<2; pass++) x=applyMeanCap(mean, (mean.clientHeight-rowsH)/(cap+1));
        if(x>=5){ done=true; break; }
      }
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
io.open(P,"w",encoding="utf-8").write(s)
print("ok: 重写完成")
