# -*- coding: utf-8 -*-
"""把 renderA4 重写成「三套版式 + 五种字体」。"""
import io, os

p = r'D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html'
s = open(p, encoding='utf-8').read()
start = s.index('function renderA4(){')
end = s.index('function hwTab(t){')

new = r'''/* ===== 手抄 A4：三套版式 + 五种字体 =====
   v1 原版：中文列固定 10vw、英文列固定 12.4vw，英文按字符数缩字号（旧代码原样）
   v2 现行：按内容量算列宽（上限各 1.5 倍）——留给对照
   v3 新版：中文列回到 10vw 不加长；英文列默认 12.4vw，只有内容超过列宽 80%
           才允许加宽（上限 1.5 倍 = 18.6vw），刚好放得下就停；
           中文优先挑短的义项，实在都长才缩字号塞进去。 */
const A4_FONTS=[
  {n:1, name:"系统黑体", fam:'"Roboto","Noto Sans CJK SC","Microsoft YaHei",sans-serif', wc:400, we:500},
  {n:2, name:"细黑体",   fam:'"sans-serif-light","Noto Sans CJK SC","Microsoft YaHei",sans-serif', wc:300, we:400},
  {n:3, name:"宋体",     fam:'"SimSun","Songti SC","Noto Serif CJK SC",serif', wc:400, we:500},
  {n:4, name:"等宽体",   fam:'"Roboto Mono","Noto Sans Mono CJK SC","Courier New",monospace', wc:400, we:500},
  {n:5, name:"窄黑体",   fam:'"sans-serif-condensed","Roboto Condensed","Noto Sans CJK SC",sans-serif', wc:400, we:500}
];
const A4_VER_DESC={
  v1:"<b>\u2460 \u539f\u7248</b>\uff1a\u4e2d\u6587\u5217 10vw\u3001\u82f1\u6587\u5217 12.4vw \u56fa\u5b9a\u4e0d\u53d8\uff0c\u82f1\u6587\u592a\u957f\u53ea\u7f29\u5b57\u53f7\u3002\u548c\u6700\u65e9\u90a3\u7248\u4e00\u6a21\u4e00\u6837\u3002",
  v2:"<b>\u2461 \u73b0\u884c</b>\uff1a\u4e24\u5217\u90fd\u6309\u8fd9\u4e00\u9875\u91cc\u6700\u957f\u7684\u5185\u5bb9\u81ea\u52a8\u6491\u5f00\uff08\u5404\u4e0a\u9650 1.5 \u500d\uff09\u3002\u4e2d\u6587\u5217\u4e5f\u4f1a\u8ddf\u7740\u53d8\u957f\u3002",
  v3:"<b>\u2462 \u65b0\u7248</b>\uff1a\u4e2d\u6587\u5217\u56fa\u5b9a 10vw \u4e0d\u52a0\u957f\uff1b\u82f1\u6587\u5217\u53ea\u6709\u5185\u5bb9\u8d85\u8fc7\u5217\u5bbd 80% \u624d\u52a0\u5bbd\uff0c\u591f\u653e\u5c31\u505c\uff1b\u4e2d\u6587\u4f18\u5148\u53d6\u77ed\u4e49\u9879\u3002"
};
function a4FontCfg(){
  return A4_FONTS.find(f=>String(f.n)===String(settings.a4Font||1)) || A4_FONTS[0];
}
/* 中文：从第一个义项开始按 , ; 、 拆，优先取第一个「长度 <= max」的短义；
   没有短的才退到最短那条，交给字号去缩。 */
function hwCnShort(h, max){
  const w=findWord(h.id);
  const cands=[];
  if(w && w.meanings) w.meanings.forEach(m=>{
    String(m.text||"").split(/[,;\uFF0C\uFF1B\u3001]/).forEach(t=>{ t=t.trim(); if(t) cands.push(t); });
  });
  if(!cands.length && h.cn) cands.push(String(h.cn).trim());
  if(!cands.length) return "";
  for(const c of cands) if(c.length<=max) return c;
  return cands.reduce((a,b)=>b.length<a.length?b:a);
}
function renderA4(){
  const box=document.getElementById("a4Preview");
  if(!box) return;
  renderA4Tools();
  if(!handwrite.length){
    box.innerHTML='<div class="hw-empty">\u8fd8\u6ca1\u6709\u624b\u6284\u8bcd\u3002<br>\u5728\u300c\u5168\u90e8\u5355\u8bcd\u300d\u91cc<b>\u957f\u6309</b>\u4efb\u610f\u4e00\u884c\u5373\u53ef\u52a0\u5165\uFF0F\u53d6\u6d88\u3002</div>';
    return;
  }
  const ver=["v1","v2","v3"].includes(settings.a4Ver) ? settings.a4Ver : "v3";
  const fc=a4FontCfg();
  const esc=s=>String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
  const ROWS_PER_PAGE=33;
  const rows=['<tr class="hdr"><th class="cn">\u4e2d\u6587</th><th class="en">\u82f1\u6587</th><th class="wr">\u6284\u5199\u533a</th></tr>'];
  const charFs = word=>{
    const l=Math.max(1,word.length);
    const need=(10.4/(l*0.54));
    return Math.min(1.5, Math.max(0.9, need)).toFixed(2);
  };
  handwrite.forEach(h=>{
    const cn = hwCnShort(h, 5);
    const enStyle = (ver==="v3") ? '' : ' style="font-size:'+charFs(h.word)+'vw"';
    rows.push('<tr><td class="cn">'+esc(cn)+'</td><td class="en"'+enStyle+'>'+esc(h.word)
      +'</td><td class="wr"></td></tr>');
    for(let i=0;i<(h.extraRows||0);i++){
      rows.push('<tr class="extra"><td class="cn"></td><td class="en"></td><td class="wr"></td></tr>');
    }
    rows.push('<tr class="gap"><td class="cn"></td><td class="en"></td><td class="wr"></td></tr>');
  });
  while(rows.length<ROWS_PER_PAGE+1){
    rows.push('<tr class="blank"><td class="cn"></td><td class="en"></td><td class="wr"></td></tr>');
  }
  const paper=document.createElement("div");
  paper.className="a4-paper";
  paper.style.setProperty("--a4-fam", fc.fam);
  paper.style.setProperty("--a4-w-cn", fc.wc);
  paper.style.setProperty("--a4-w-en", fc.we);
  paper.innerHTML='<table>'+rows.join("")+'</table>';
  box.innerHTML="";
  box.appendChild(paper);
  if(ver==="v1") a4LayoutV1(paper);
  else if(ver==="v2") a4LayoutV2(paper);
  else a4LayoutV3(paper);
}
/* 量一列里最宽的那一格（含内边距），单位 vw */
function a4Need(paper, sel){
  const unit=(window.innerWidth||360)/100;
  const cv=document.createElement("canvas"), cx=cv.getContext("2d");
  let mx=0;
  paper.querySelectorAll(sel).forEach(td=>{
    const t=(td.textContent||"").trim(); if(!t) return;
    const cs=getComputedStyle(td);
    cx.font=cs.fontWeight+" "+cs.fontStyle+" "+cs.fontSize+" "+cs.fontFamily;
    const w=cx.measureText(t).width
      +(parseFloat(cs.paddingLeft)||0)+(parseFloat(cs.paddingRight)||0)+2;
    if(w/unit>mx) mx=w/unit;
  });
  return mx;
}
/* \u2460 \u539f\u7248\uff1a\u5217\u5bbd\u4e00\u5f8b\u4e0d\u52a8\u3002\u65e7\u4ee3\u7801\u91cc\u6709\u4e2a\u300c\u82f1\u6587\u5b9e\u5728\u592a\u957f\u5c31\u628a\u6574\u680f\u653e\u5bbd\u5230 1.25 \u500d\u300d\u7684\u515c\u5e95\uff0c
   \u8fd9\u91cc\u4e00\u5e76\u4fdd\u7559\uff0c\u5426\u5219\u8d85\u957f\u8bcd\u4f1a\u88ab\u5207\u6389\u3002 */
function a4LayoutV1(paper){
  let wide=false;
  handwrite.forEach(h=>{ if((10.4/(Math.max(1,h.word.length)*0.54)) < 0.9) wide=true; });
  if(wide){
    paper.style.setProperty("--en-w","15.5vw");
    paper.style.setProperty("--cn-w","9vw");
  }
}
/* \u2461 \u73b0\u884c\uff1a\u4e24\u5217\u90fd\u6309\u5185\u5bb9\u6491\u5f00 */
function a4LayoutV2(paper){
  let cnW=Math.min(15, Math.max(10, a4Need(paper,"td.cn")));
  let enW=Math.min(18.6, Math.max(12.4, a4Need(paper,"td.en")));
  if(cnW+enW>50){ const k=50/(cnW+enW); cnW*=k; enW*=k; }
  paper.style.setProperty("--cn-w", cnW.toFixed(1)+"vw");
  paper.style.setProperty("--en-w", enW.toFixed(1)+"vw");
}
/* \u2462 \u65b0\u7248\uff1a\u4e2d\u6587\u4e0d\u52a0\u957f\uff1b\u82f1\u6587\u53ea\u6709\u8d85\u8fc7 80% \u5217\u5bbd\u624d\u52a0\u5bbd\uff0c\u591f\u653e\u5c31\u505c */
function a4LayoutV3(paper){
  const unit=(window.innerWidth||360)/100;
  paper.style.setProperty("--cn-w","10vw");
  const EN_BASE=12.4, EN_MAX=18.6;
  const enNeed=a4Need(paper,"td.en");
  if(enNeed > EN_BASE*0.8){
    paper.style.setProperty("--en-w", Math.min(EN_MAX, Math.max(EN_BASE, enNeed+0.4)).toFixed(1)+"vw");
  }else{
    paper.style.setProperty("--en-w", EN_BASE+"vw");
  }
  const cv=document.createElement("canvas"), cx=cv.getContext("2d");
  const fitCol=(sel, baseFs, minFs, colVw)=>{
    paper.querySelectorAll(sel).forEach(td=>{
      const t=(td.textContent||"").trim(); if(!t) return;
      const cs=getComputedStyle(td);
      const avail=colVw*unit-(parseFloat(cs.paddingLeft)||0)-(parseFloat(cs.paddingRight)||0);
      let fs=baseFs;
      while(fs>minFs){
        cx.font=cs.fontWeight+" "+fs+"vw "+cs.fontFamily;
        if(cx.measureText(t).width <= avail) break;
        fs-=0.05;
      }
      td.style.fontSize=fs.toFixed(2)+"vw";
    });
  };
  fitCol("td.en", 1.5, 1.05, parseFloat(getComputedStyle(paper).getPropertyValue("--en-w"))||EN_BASE);
  fitCol("td.cn", 1.5, 1.0, 10);
}
/* \u6253\u5370\u9875\u9876\u90e8\u7684\u4e24\u7ec4\u9009\u62e9\u5668 */
function renderA4Tools(){
  const segV=document.getElementById("a4VerSeg");
  const segF=document.getElementById("a4FontSeg");
  const tip=document.getElementById("a4ToolTip");
  const ver=["v1","v2","v3"].includes(settings.a4Ver) ? settings.a4Ver : "v3";
  if(segV){
    segV.querySelectorAll("button").forEach(b=>b.classList.toggle("active", b.dataset.v===ver));
    segV.onclick=e=>{
      const b=e.target.closest("button"); if(!b) return;
      settings.a4Ver=b.dataset.v; saveData(); renderA4();
    };
  }
  if(segF){
    const cur=String(settings.a4Font||1);
    segF.querySelectorAll("button").forEach(b=>b.classList.toggle("active", b.dataset.v===cur));
    segF.onclick=e=>{
      const b=e.target.closest("button"); if(!b) return;
      settings.a4Font=parseInt(b.dataset.v,10); saveData(); renderA4();
    };
  }
  if(tip){
    const fc=a4FontCfg();
    tip.innerHTML = A4_VER_DESC[ver] + '<br>\u5b57\u4f53 <b>'+fc.n+' \u00b7 '+fc.name+'</b>\uff08\u4e2d\u6587 '+fc.wc+' / \u82f1\u6587 '+fc.we+' \u5b57\u91cd\uff09';
  }
}
'''

s = s[:start] + new + s[end:]
open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok, new length', len(s))
