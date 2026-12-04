# -*- coding: utf-8 -*-
"""r9d：修正 4 行均分的计算 —— 盒间距要按 margin 算，不是「可见行距」

上一版把「可见行距（margin+border+padding-top）」当成了盒间距离，
导致第 5 行还是露出小半行。现在把 padding-top 拆成独立变量 --mt-gpt，
封顶模式下置 0，让「盒间距 = margin = X」，X 才能算准。
"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1); print("ok:", tag)

# 1) .sense+.sense 的 padding-top 变成可独立控制的变量
rep(u"""/* 行距由 --mt-gap 统一控制（+1px 是虚线自己的高度，补回来间距才均匀） */
.card .mean .sense + .sense{
  border-top:1px dashed #D0C3A3;
  margin-top:var(--mt-gap,8px);
  padding-top:calc(var(--mt-gap,8px) + 1px);
}""",
u"""/* 行距由 --mt-gap 控制；padding-top 单独用 --mt-gpt，
   因为「4 行撑满」模式下要让它为 0，才能让盒间距正好等于 --mt-gap */
.card .mean .sense + .sense{
  border-top:1px dashed #D0C3A3;
  margin-top:var(--mt-gap,8px);
  padding-top:var(--mt-gpt,calc(var(--mt-gap,8px) + 1px));
}""", "padding-top 独立变量")

# 2) applyMeanCap / 均分计算重写
i = s.find(u"const MEAN_MAX_ROWS=4;")
if i < 0: print("!! 找不到 MEAN_MAX_ROWS"); sys.exit(1)
j = s.find(u"\n}\n", s.find(u"function fitMeanBox(mean, card){"))
new = u"""const MEAN_MAX_ROWS=4;
/* 让「前 cap 行」正好撑满释义框、下一行整行落到框外。
   以「盒子」为准做等式（offsetTop/offsetHeight 量的都是 border box）：
     ch = 上内边距 X + cap 行高 + cap 个盒间距 X = (cap+1)X + rowsH
     →  X = (ch - rowsH) / (cap + 1)
   所以封顶模式下把 --mt-gpt 置 0（虚线那 1px 还会让视觉行距比 X 大 1，可忽略），
   并让下内边距为 0 —— 它在第 cap+1 行后面，属于框外，算进来会把 X 算小。 */
function applyMeanCap(mean,x){
  const px=Math.max(3, Math.round(x*10)/10);
  mean.style.setProperty("--mt-pt", px+"px");
  mean.style.setProperty("--mt-pb", "0px");
  mean.style.setProperty("--mt-gap", px+"px");
  mean.style.setProperty("--mt-gpt", "0px");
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
    mean.style.removeProperty("--mt-gpt");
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
        mean.style.setProperty("--mt-gpt","0px");
        mean.style.setProperty("--mt-sp", "0px");
        let rowsH=0;
        for(let k=0;k<cap;k++) rowsH+=senses[k].offsetHeight;
        /* 框高会随内容轻微伸缩，算两轮让它收敛 */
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
print("ok: 完成")
