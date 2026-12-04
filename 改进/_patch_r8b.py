# -*- coding: utf-8 -*-
"""r8b：详情页渲染重写 + 释义框自适应"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()
orig = s

def rep(old, new, tag):
    global s
    if s.count(old) != 1:
        print("!! 锚点问题(%d): %s" % (s.count(old), tag)); sys.exit(1)
    s = s.replace(old, new, 1)
    print("ok:", tag)

# ---------------------------------------------------- 1) 整段替换 renderDetail()
head = u"function renderDetail(){"
i = s.find(head)
if i < 0:
    print("!! 找不到 renderDetail"); sys.exit(1)
j = s.find(u"\n}\n", i)
if j < 0:
    print("!! 找不到 renderDetail 结尾"); sys.exit(1)
old_body = s[i:j+2]
print("旧 renderDetail 长度 %d，结尾片段: %r" % (len(old_body), old_body[-40:]))

new_render = u"""/* 详情页右上角三个圆钮：星（收藏）/ 铅笔（手抄）/ 叉（关闭） */
const ICO_DT_STAR='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"><path d="M12 3.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.6 9.7l5.8-.8Z"/></svg>';
const ICO_DT_STAR_ON='<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"><path d="M12 3.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.6 9.7l5.8-.8Z"/></svg>';
const ICO_DT_PEN='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20l3.6-.9L19 7.7a2.1 2.1 0 0 0-3-3L4.9 16.1Z"/><path d="M14.8 6.6l2.9 2.9"/></svg>';
const ICO_DT_X='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6.4 6.4l11.2 11.2M17.6 6.4L6.4 17.6"/></svg>';

/* 例句里的目标词标出来（含常见变形 +s/+es/+ed/+ing/+d）。
   词库现在只有释义、还没有例句，用户后续会补整理好的数据；
   数据没到之前这些分区整段不渲染，不会出现空标题或者「暂无」。 */
function dtEnHtml(text, word){
  const esc=escHtml(String(text||""));
  if(!word) return esc;
  const w=String(word).replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&");
  try{
    return esc.replace(new RegExp("\\\\b("+w+"(?:s|es|ed|ing|d)?)\\\\b","gi"),'<b class="hl">$1</b>');
  }catch(e){ return esc; }
}
/* 中文里把对应义项也标出来：拿义项文本按标点拆成候选词，在译文里找最长的那个 */
function dtCnHtml(text, def){
  const esc=escHtml(String(text||""));
  const cands=String(def||"").split(/[\uff1b;\uff0c,\u3001\/]/)
    .map(x=>x.replace(/[\uff08(][^\uff09)]*[\uff09)]/g,"").trim())
    .filter(x=>x.length>=2 && x.length<=8);
  cands.sort((a,b)=>b.length-a.length);
  for(let i=0;i<cands.length;i++){
    const c=escHtml(cands[i]);
    if(esc.indexOf(c)>=0) return esc.replace(c,'<b class="hl">'+c+'</b>');
  }
  return esc;
}
/* 义项：优先用整理好的 w.detail.senses；没有就从 meanings 拼一版（pos + 释义） */
function dtSenses(w){
  const d=w.detail||{};
  if(Array.isArray(d.senses) && d.senses.length) return d.senses;
  return (w.meanings||[]).map(m=>({pos:m.pos||"", def:m.text||"", freq:"", ex:[]}));
}
function dtSection(title, inner){
  if(!inner) return "";
  return '<section class="dt2-sec"><h4 class="dt2-h">'+title+'</h4>'+inner+'</section>';
}
/* 「下次 X 后」：按 nextReviewAt 反算剩余时间 */
function dtNextChip(w){
  if(!w.nextReviewAt) return '<span class="dt2-chip">\u8fd8\u6ca1\u6392\u590d\u4e60</span>';
  const left=w.nextReviewAt-Date.now();
  if(left<=0) return '<span class="dt2-chip due">\u73b0\u5728\u8be5\u590d\u4e60</span>';
  return '<span class="dt2-chip">\u4e0b\u6b21 '+fmtInterval(left)+'\u540e</span>';
}
function renderDetail(){
  const wrap=document.getElementById("detailWrap");
  if(!wrap) return;
  const q=(location.hash.split("?")[1]||"");
  const m=q.match(/id=([^&]+)/);
  let id=m?decodeURIComponent(m[1]):detailId;
  const w=id?findWord(id):null;
  if(!w){
    wrap.innerHTML='<div class="empty"><div class="big">\u00b7</div><p>\u627e\u4e0d\u5230\u8fd9\u4e2a\u5355\u8bcd\u3002<br>\u53ef\u80fd\u5df2\u4ece\u8bcd\u5e93\u91cc\u79fb\u9664\u3002</p></div>';
    return;
  }
  detailId=String(w.id);
  const hw=handwrite.some(h=>String(h.id)===String(w.id));
  const isFav=(w.mark||0)>0;
  const d=w.detail||{};
  const senses=dtSenses(w);
  const hasEx=senses.some(x=>Array.isArray(x.ex)&&x.ex.length);

  /* ---- 义项与例句 ---- */
  const senseHtml=senses.map(x=>{
    const ex=(x.ex||[]).map(e=>
      '<div class="dt2-ex">'
      +'<p class="dt2-en">'+dtEnHtml(e.en, w.word)+'</p>'
      +(e.cn?'<p class="dt2-cn">'+dtCnHtml(e.cn, x.def||"")+'</p>':'')
      +'</div>').join("");
    return '<div class="dt2-sense">'
      +'<div class="dt2-def">'
        +(x.pos?'<b class="pos">'+escHtml(x.pos)+'</b> ':'')
        +escHtml(x.def||"")
        +(x.freq?'<i class="dt2-freq">'+escHtml(x.freq)+'</i>':'')
      +'</div>'+ex+'</div>';
  }).join("") || '<div class="dt2-empty">\u8fd9\u4e2a\u8bcd\u8fd8\u6ca1\u6709\u91ca\u4e49\uff0c\u53ef\u4ee5\u5728\u300c\u5bfc\u5165\u8bcd\u4e66\u300d\u91cc\u8865\u3002</div>';

  /* ---- 常用搭配 ---- */
  const ph=(d.phrases||d.collocations||[]).map(p=>
    '<div class="dt2-phrase"><span class="en">'+escHtml(p.en||p.phrase||"")+'</span>'
    +'<span class="cn">'+escHtml(p.cn||p.text||"")+'</span></div>').join("");

  /* ---- 近义词辨析 ---- */
  const syn=(d.synonyms||d.syn||[]).map(p=>
    '<div class="dt2-syn"><span class="w">'+escHtml(p.word||"")+'</span>'
    +(p.cn?' <span class="c">'+escHtml(p.cn)+'</span>':'')
    +(p.note?'<span class="c"> \u2014\u2014 '+escHtml(p.note)+'</span>':'')
    +'</div>').join("");

  /* ---- 易混提醒 ---- */
  const conf=(d.confuse||d.confusables||[]).map(p=>
    '<div class="dt2-conf"><b class="w">'+escHtml(p.words||p.word||"")+'</b>'
    +escHtml(p.note||p.text||'')+'</div>').join("");

  const lv=Math.max(1, Math.min((w.stage||0)+1, MAX_STAGE));
  const meetN=(w.reviewCount||0)+1;
  const phon=fmtPhonetic(w.phonetic);

  wrap.innerHTML=
     '<div class="dt2-top">'
      +'<div class="dt2-head">'
        +'<span class="dt2-word" data-dact="speak">'+escHtml(w.word)+'</span>'
        +(phon?'<span class="dt2-phon" data-dact="speak">'+escHtml(phon)+'</span>':'')
      +'</div>'
      +'<button class="dt2-x'+(isFav?" on":"")+'" data-dact="fav" title="'+(isFav?"\u53d6\u6d88\u6536\u85cf":"\u6536\u85cf")+'">'
        +(isFav?ICO_DT_STAR_ON:ICO_DT_STAR)+'</button>'
      +'<button class="dt2-x'+(hw?" on":"")+'" data-dact="hw" title="'+(hw?"\u79fb\u51fa\u624b\u6284":"\u52a0\u5165\u624b\u6284")+'">'+ICO_DT_PEN+'</button>'
      +'<button class="dt2-x" data-dact="back" title="\u5173\u95ed">'+ICO_DT_X+'</button>'
    +'</div>'
    +'<div class="dt2-chips">'
      +'<span class="dt2-chip lv">\u7b49\u7ea7 L'+lv+'</span>'
      +'<span class="dt2-chip">\u7b2c '+meetN+' \u6b21\u89c1\u9762</span>'
      +dtNextChip(w)
      +(w.archived?'<span class="dt2-chip">\u5df2\u5f52\u6863</span>':'')
    +'</div>'
    +dtSection(hasEx?'\u4e49\u9879\u4e0e\u4f8b\u53e5':'\u4e49\u9879', senseHtml)
    +dtSection('\u5e38\u7528\u642d\u914d', ph)
    +dtSection('\u8fd1\u4e49\u8bcd\u8fa8\u6790', syn)
    +dtSection('\u6613\u6df7\u63d0\u9192', conf);

  wrap.querySelectorAll("[data-dact]").forEach(b=>{
    b.onclick=()=>{
      const a=b.dataset.dact;
      if(a==="speak") speakWord(w);
      else if(a==="fav"){ cycleMark(w.id); renderDetail(); }
      else if(a==="hw"){ toggleHandwrite(w.id); renderDetail(); }
      else if(a==="back"){ if(history.length>1) history.back(); else location.hash="#/all"; }
    };
  });
}"""

s = s[:i] + new_render + s[j+2:]
print("ok: renderDetail 已重写")

# --------------------------------------------------- 2) mask 展开改用 fitMeanBox
rep(u"""      layoutCards();          /* 卡变高，下方卡片平滑下移 */
      /* 溢出时贴顶显示（第一行必须完整可见），其余靠内部滚动 */
      const _over=mean.scrollHeight>mean.clientHeight+2;
      mean.classList.toggle("is-overflow", _over);
      card.classList.toggle("mean-over", _over);""",
    u"""      layoutCards();          /* 卡变高，下方卡片平滑下移 */
      fitMeanBox(mean, card);  /* 按行数自适应，尽量一屏放完整行 */""",
    "mask 展开改用 fitMeanBox")

# ------------------------------------------------------------ 3) 插入 fitMeanBox
rep(u"""/* 事件绑定：事件委托（只绑一次，杜绝重复监听导致点错卡/卡顿） */
function cancelAllPending(){""",
    u"""/* ===== 释义框：按内容量自适应，尽量「一行不多」=====
   以前内边距固定 29px、行距固定 8px，4-5 个义项时最后一行永远被截掉一半，
   必须先拖一下才知道后面还有（用户 2026-10-23 反馈）。
   现在给五档「内边距 / 行距 / 行内上下留白 / line-height / 字号」，
   从最宽松的开始试，整段放得下就停 —— 多数 5 义项的词一档就够，不用压字号；
   实在放不下才允许滚动，并由 .has-more 给出「下面还有」的淡箭头。 */
const MEAN_TIERS=[
  {pad:29, gap:8, sp:2,   lh:1.62, fs:16},
  {pad:26, gap:7, sp:1.5, lh:1.58, fs:16},
  {pad:22, gap:5, sp:1,   lh:1.52, fs:16},
  {pad:18, gap:4, sp:0,   lh:1.46, fs:15.5},
  {pad:14, gap:3, sp:0,   lh:1.44, fs:15.5}
];
function applyMeanTier(mean,t){
  mean.style.setProperty("--mt-pad", t.pad+"px");
  mean.style.setProperty("--mt-gap", t.gap+"px");
  mean.style.setProperty("--mt-sp",  t.sp+"px");
  mean.style.setProperty("--mt-lh",  t.lh);
  mean.style.setProperty("--mt-fs",  t.fs+"px");
}
function fitMeanBox(mean, card){
  if(!mean) return;
  if(!mean.querySelector(".sense")){
    mean.classList.remove("has-more","at-end","is-overflow");
    return;
  }
  if(!mean.querySelector(".mean-more")){
    const sp=document.createElement("span");
    sp.className="mean-more";
    mean.appendChild(sp);      /* <span>：不抢 div 的 :last-of-type，内容才会保持居中 */
  }
  let over=false;
  for(let i=0;i<MEAN_TIERS.length;i++){
    applyMeanTier(mean, MEAN_TIERS[i]);
    if(mean.scrollHeight<=mean.clientHeight+1){ over=false; break; }   /* 整段放得下，停 */
    over=true;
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
}

/* 事件绑定：事件委托（只绑一次，杜绝重复监听导致点错卡/卡顿） */
function cancelAllPending(){""",
    "fitMeanBox 插入")

io.open(P, "w", encoding="utf-8").write(s)
print("完成 %d -> %d" % (len(orig), len(s)))
