# -*- coding: utf-8 -*-
"""r10b：详情页拆成「正文 / 头部」两段，新增卡片翻面详情（照 demo 的 flipHalf）"""
import io, sys

P = r"D:\软件实现\单词记忆软件\下方中文释义版\源码\词记主程序.html"
s = io.open(P, encoding="utf-8").read()

i = s.find(u"function renderDetail(){")
if i < 0: print("!! 找不到 renderDetail"); sys.exit(1)
j = s.find(u"\n}\n", i)
old = s[i:j+2]

new = u"""/* 详情正文（元信息胶囊 + 四个分区）。页面版和卡片翻面版共用同一份。 */
function dtBodyHtml(w){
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
  }).join("") || '<div class="dt2-empty">这个词还没有释义，可以在「导入词书」里补。</div>';

  /* ---- 常用搭配 ---- */
  const ph=(d.phrases||d.collocations||[]).map(p=>
    '<div class="dt2-phrase"><span class="en">'+dtEnHtml(p.en||p.phrase||"", w.word)+'</span>'
    +'<span class="cn">'+escHtml(p.cn||p.text||"")+'</span></div>').join("");

  /* ---- 近义词辨析 ----
     swap 来自词条数据：≈ 可替换 / ≈? 部分可换 / ≠ 意思不同不能换。
     用一个小符号标出来，比只看文字说明快。 */
  const swMark=v=>{
    if(!v) return "";
    const cls = v.indexOf("\u2260")>=0 ? "no" : (v.indexOf("?")>=0 ? "part" : "yes");
    return '<i class="sw '+cls+'">'+escHtml(v)+'</i>';
  };
  const syn=(d.synonyms||d.syn||[]).map(p=>
    '<div class="dt2-syn">'+swMark(p.swap)+'<span class="w">'+escHtml(p.word||"")+'</span>'
    +(p.cn?' <span class="c">'+escHtml(p.cn)+'</span>':'')
    +(p.note?'<span class="c"> \u2014\u2014 '+escHtml(p.note)+'</span>':'')
    +'</div>').join("");

  /* ---- 易混提醒 ---- */
  const conf=(d.confuse||d.confusables||[]).map(p=>
    '<div class="dt2-conf"><b class="w">'+escHtml(p.words||p.word||"")+'</b>'
    +escHtml(p.note||p.text||'')
    +(p.tip?'<span class="dt2-tip">'+dtEnHtml(p.tip, w.word)+'</span>':'')
    +'</div>').join("");

  const lv=Math.max(1, Math.min((w.stage||0)+1, MAX_STAGE));
  const meetN=(w.reviewCount||0)+1;
  return '<div class="dt2-chips">'
      +'<span class="dt2-chip lv">\u7b49\u7ea7 L'+lv+'</span>'
      +'<span class="dt2-chip">\u7b2c '+meetN+' \u6b21\u89c1\u9762</span>'
      +dtNextChip(w)
      +(w.archived?'<span class="dt2-chip">\u5df2\u5f52\u6863</span>':'')
    +'</div>'
    +dtSection(hasEx?'\u4e49\u9879\u4e0e\u4f8b\u53e5':'\u4e49\u9879', senseHtml)
    +dtSection('\u5e38\u7528\u642d\u914d', ph)
    +dtSection('\u8fd1\u4e49\u8bcd\u8fa8\u6790', syn)
    +dtSection('\u6613\u6df7\u63d0\u9192', conf);
}
/* 头部：单词 + 音标（点哪都发音）+ 右上角三个圆钮 */
function dtHeadHtml(w, closeAct, closeTitle){
  const hw=handwrite.some(h=>String(h.id)===String(w.id));
  const isFav=(w.mark||0)>0;
  const phon=fmtPhonetic(w.phonetic);
  return '<div class="dt2-head">'
      +'<span class="dt2-word" data-dact="speak">'+escHtml(w.word)+'</span>'
      +(phon?'<span class="dt2-phon" data-dact="speak">'+escHtml(phon)+'</span>':'')
    +'</div>'
    +'<button class="dt2-x'+(isFav?" on":"")+'" data-dact="fav" title="'+(isFav?"\u53d6\u6d88\u6536\u85cf":"\u6536\u85cf")+'">'
      +(isFav?ICO_DT_STAR_ON:ICO_DT_STAR)+'</button>'
    +'<button class="dt2-x'+(hw?" on":"")+'" data-dact="hw" title="'+(hw?"\u79fb\u51fa\u624b\u6284":"\u52a0\u5165\u624b\u6284")+'">'+ICO_DT_PEN+'</button>'
    +'<button class="dt2-x" data-dact="'+closeAct+'" title="'+closeTitle+'">'+ICO_DT_X+'</button>';
}
/* 绑定详情里的点击（页面版 / 卡片版共用，mode 决定关闭行为） */
function bindDtActions(root, w, mode, card){
  root.querySelectorAll("[data-dact]").forEach(b=>{
    b.onclick=()=>{
      const a=b.dataset.dact;
      if(a==="speak") speakWord(w);
      else if(a==="fav"){ cycleMark(w.id); mode===="card"?refreshCardDetail(card,w):renderDetail(); }
      else if(a==="hw"){ toggleHandwrite(w.id); mode==="card"?refreshCardDetail(card,w):renderDetail(); }
      else if(a==="close"){ closeCardDetail(card, w); }
      else if(a==="back"){ if(history.length>1) history.back(); else location.hash="#/all"; }
    };
  });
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
  wrap.innerHTML='<div class="dt2-top">'+dtHeadHtml(w,"back","\u5173\u95ed")+'</div>'+dtBodyHtml(w);
  bindDtActions(wrap, w, "page");
}

/* ================= 卡片翻面看详情 =================
   照 改进/卡片消失方式_demo.html 的 flipHalf：先转 0→90°（200ms），
   侧着的那一瞬间换内容，再 -90°→0（270ms）转回来，看不见跳变。
   卡片高度本来就固定，所以不用像 demo 那样同时改高度。
   perspective 写在 transform 里，避免给 #deckArea 加视角影响退场动画。 */
function flipHalf(card, from, to, dur, ease, cb){
  const a=card.animate(
    [{transform:"perspective(1200px) rotateY("+from+"deg)"},
     {transform:"perspective(1200px) rotateY("+to+"deg)"}],
    {duration:dur, easing:ease, fill:"forwards"});
  let done=false;
  const go=()=>{ if(done) return; done=true; try{ cb&&cb(); }catch(e){} };
  try{ a.finished.then(go,go); }catch(e){}
  setTimeout(go, dur+120);
  return a;
}
function flipTo(card, swap, end){
  flipHalf(card, 0, 90, 200, "cubic-bezier(.45,0,.9,.4)", ()=>{
    try{ swap(); }catch(e){}
    flipHalf(card, -90, 0, 270, "cubic-bezier(.2,.75,.3,1)", ()=>{
      card.style.transform="";
      /* 动画是 fill:forwards，不清掉会一直压着 transform */
      card.getAnimations && card.getAnimations().forEach(a=>{ try{ a.cancel(); }catch(e){} });
      try{ end&&end(); }catch(e){}
    });
  });
}
function detailCardHtml(w){
  return '<div class="dtc">'
    +'<div class="dtc-bar">'+dtHeadHtml(w,"close","\u6536\u8d77\u8be6\u60c5")+'</div>'
    +'<div class="dtc-body">'+dtBodyHtml(w)+'</div>'
    +'</div>';
}
function openCardDetail(card, w){
  if(!card || card.dataset.flipping || card.classList.contains("is-detail")) return;
  card.dataset.flipping="1";
  card.dataset.wasRevealed = card.querySelector(".mean .sense") ? "1" : "";
  flipTo(card, ()=>{
    card.innerHTML=detailCardHtml(w);
    card.classList.add("is-detail");
  }, ()=>{
    delete card.dataset.flipping;
    const sc=card.querySelector(".dtc");
    if(sc) sc.scrollTop=0;
    bindDtActions(card, w, "card", card);
  });
}
function closeCardDetail(card, w){
  if(!card || card.dataset.flipping || !card.classList.contains("is-detail")) return;
  card.dataset.flipping="1";
  const wasRevealed = card.dataset.wasRevealed==="1";
  flipTo(card, ()=>{
    card.classList.remove("is-detail");
    card.innerHTML=cardHtml(w);
    fitCardWord(card);
    if(wasRevealed) revealMean(card, w);
  }, ()=>{
    delete card.dataset.flipping;
  });
}
/* 收藏 / 手抄 切换后原地刷新，不整张重翻 */
function refreshCardDetail(card, w){
  const sc=card.querySelector(".dtc");
  const top=sc?sc.scrollTop:0;
  const bar=card.querySelector(".dtc-bar");
  const body=card.querySelector(".dtc-body");
  if(bar) bar.innerHTML=dtHeadHtml(w,"close","\u6536\u8d77\u8be6\u60c5");
  if(body) body.innerHTML=dtBodyHtml(w);
  if(sc) sc.scrollTop=top;
  bindDtActions(card, w, "card", card);
}
/* 学习动作要打断详情：瞬间复位，不走动画 */
function closeCardDetailSync(card, w){
  if(!card || !card.classList.contains("is-detail")) return false;
  card.classList.remove("is-detail");
  card.getAnimations && card.getAnimations().forEach(a=>{ try{ a.cancel(); }catch(e){} });
  card.style.transform="";
  card.innerHTML=cardHtml(w);
  fitCardWord(card);
  return true;
}"""
s = s[:i] + new + s[j+2:]
io.open(P,"w",encoding="utf-8").write(s)
print("ok: 详情/翻面 已重写")
