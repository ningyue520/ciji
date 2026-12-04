# -*- coding: utf-8 -*-
"""本轮功能补丁：手抄 toggle / 统计 / 详情 / 长按 / 收藏+熟记 chip / 词书卡 / 粒子 / A4 长词"""
import io, sys, re

P = r'D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html'
s = open(P, encoding='utf-8').read()
orig = s
n_rep = 0

def rep(old, new, cnt=1):
    global s, n_rep
    c = s.count(old)
    assert c == cnt, '期望 %d 处，实际 %d 处：%r' % (cnt, c, old[:80])
    s = s.replace(old, new)
    n_rep += 1

# ---------------- 1) 全局：统计对象 ----------------
rep("let handwrite = [];",
    "let handwrite = [];\n"
    "/* 学习统计：只按天存增量 {ok:认识, ng:回炉, nw:当天新学}，不存词表，几十 KB 撑十年 */\n"
    "let studyStats = {days:{}};")

# ---------------- 2) 读档 ----------------
rep("    handwrite = d.handwrite||[];",
    "    handwrite = d.handwrite||[];\n"
    "    studyStats = (d.stats && d.stats.days) ? d.stats : {days:{}};")

# ---------------- 3) 存档：四档都带上 stats ----------------
rep("JSON.stringify({books, settings, ", "JSON.stringify({books, settings, stats:studyStats, ", 4)

# ---------------- 4) wordRowHtml 重写 ----------------
old_row = '''function wordRowHtml(w, opts){
  opts = opts || {};
  /* 左侧的 ★ 角标已去掉：它在列表里挡着单词看（用户反馈），收藏改为「全部单词」页顶部的「收藏」入口。
     这里保留一个 0 宽占位，grid 的第一列（auto）不会塌掉，四列布局不变。 */
  const flag = '<span class="flag-spacer"></span>';
  const ops=[];
  if(opts.recall){
    ops.push(w.archived
      ? '<button class="op-btn recall" data-act="recall" data-id="'+w.id+'">召回</button>'
      : '<button class="op-btn archive" data-act="archive" data-id="'+w.id+'">熟记归档</button>');
  }
  /* 收藏已是二值语义，不再显示「被标记 N 次」的计数（那是 mark 兼做遗忘次数的遗留） */
  if(opts.hand!==false){
    const inHw = handwrite.some(h=>String(h.id)===String(w.id));
    ops.push(inHw
      ? '<button class="op-btn hand-done" data-act="hand" data-id="'+w.id+'" title="已在手抄词库，设置→手抄词 查看/导出">✓</button>'
      : '<button class="op-btn hand" data-act="hand" data-id="'+w.id+'" title="加入手抄词库，可导出打印表抄写">⊕</button>');
  }
  const masked = opts.cover!==false && settings.coverChinese!==false;
  const pv=(w.meanings||[]).slice(0,3).map(m=>(m.pos?'<b class="pos">'+m.pos+'</b>':'')+keyFirstHtml(m.text)).join('<span class="mp-sep"> · </span>');
  return '<div class="word-row simple'+(w.archived?' stage-done':'')+'" data-id="'+w.id+'">'
    +flag
    +'<div class="word-cell" data-act="speak" data-id="'+w.id+'" style="cursor:pointer;" title="点击朗读">'
      +'<div class="word-en" data-act="speak" data-id="'+w.id+'" style="font-size:'+fitWordFont(w.word.length,16)+'">'+w.word+'</div>'
    +'</div>'
    +'<div class="mean-cell'+(masked?' covered':'')+'" data-act="mask" data-id="'+w.id+'" style="cursor:pointer;" title="点击显示/隐藏释义">'
      +'<div class="mean-preview">'+pv+'</div>'
      +'<div class="mean-full">'+meaningsHtml(w, true)+'</div>'
    +'</div>'
    +'<div class="row-ops">'+ops.join('')+'</div>'
    +'</div>';
}'''

new_row = '''function wordRowHtml(w, opts){
  opts = opts || {};
  /* 行结构：单词(+音标) │ 竖虚线 │ 释义 │ ✍? ›
     ★ 手抄词不再用 ⊕ 按钮：一行只留一个 34px 的「›」（详情），
       多出来的宽度全给释义栏。手抄改为「长按整行」切换，长按有震动反馈。
     ★ 收藏 / 熟记都收进顶部筛选条，行首不再有 ★ 角标。 */
  const inHw = handwrite.some(h=>String(h.id)===String(w.id));
  const ops=[];
  if(opts.recall){
    ops.push(w.archived
      ? '<button class="op-btn recall" data-act="recall" data-id="'+w.id+'">召回</button>'
      : '<button class="op-btn archive" data-act="archive" data-id="'+w.id+'">熟记归档</button>');
  }
  if(opts.handBtn){
    ops.push(inHw
      ? '<button class="op-btn hand-done" data-act="hand" data-id="'+w.id+'" title="再点一次移出手抄词库">✓</button>'
      : '<button class="op-btn hand" data-act="hand" data-id="'+w.id+'" title="加入手抄词库">✍</button>');
  }
  const masked = opts.cover!==false && settings.coverChinese!==false;
  const pv=(w.meanings||[]).slice(0,3).map(m=>(m.pos?'<b class="pos">'+m.pos+'</b>':'')+keyFirstHtml(m.text)).join('<span class="mp-sep"> · </span>');
  const uid=String(w.id).replace(/"/g,'&quot;');
  return '<div class="word-row simple'+(w.archived?' stage-done':'')+'" data-id="'+uid+'">'
    +'<div class="word-cell" data-act="speak" data-id="'+uid+'" title="点击朗读">'
      +'<div class="word-en">'+w.word+'</div>'
      +'<div class="ph">'+fmtPhonetic(w.phonetic)+'</div>'
    +'</div>'
    +'<div class="mean-cell'+(masked?' covered':'')+'" data-act="mask" data-id="'+uid+'" title="点击显示/隐藏释义">'
      +'<div class="mean-preview">'+pv+'</div>'
      +'<div class="mean-full">'+meaningsHtml(w, true)+'</div>'
    +'</div>'
    +'<div class="row-ops">'
      +(inHw?'<span class="hw-flag" title="已在手抄词库">✍</span>':'')
      +ops.join('')
      +'<button class="diff-btn" data-act="detail" data-id="'+uid+'" title="查看单词详情">\\u203a</button>'
    +'</div>'
    +'</div>';
}'''
rep(old_row, new_row)

# ---------------- 5) 列表事件：详情 + 长按切手抄 ----------------
old_ev = '''/* 事件委托：单词列表 */
document.querySelectorAll(".word-list").forEach(list=>{
  list.addEventListener("click", e=>{
    const actEl=e.target.closest("[data-act]");
    if(!actEl) return;
    const act=actEl.dataset.act, id=String(actEl.dataset.id);
    if(act==="speak"){ const w=findWord(id); if(w) speakWord(w); }
    else if(act==="mask") toggleMask(actEl);
    else if(act==="mark") cycleMark(id);
    else if(act==="know") knowWord(id);
    else if(act==="forget") forgetWord(id);
    else if(act==="archive") archiveWord(id);
    else if(act==="recall") recallWord(id);
    else if(act==="hand") addHandwrite(id);
  });
});'''

new_ev = '''/* 事件委托：单词列表 */
let _lpSuppressUntil = 0;      /* 长按刚触发过，紧接着的那次 click 要吞掉 */
document.querySelectorAll(".word-list").forEach(list=>{
  list.addEventListener("click", e=>{
    if(Date.now() < _lpSuppressUntil){ e.preventDefault(); e.stopPropagation(); return; }
    const actEl=e.target.closest("[data-act]");
    if(!actEl) return;
    const act=actEl.dataset.act, id=String(actEl.dataset.id);
    if(act==="speak"){ const w=findWord(id); if(w) speakWord(w); }
    else if(act==="mask") toggleMask(actEl);
    else if(act==="mark") cycleMark(id);
    else if(act==="know") knowWord(id);
    else if(act==="forget") forgetWord(id);
    else if(act==="archive") archiveWord(id);
    else if(act==="recall") recallWord(id);
    else if(act==="hand") toggleHandwrite(id);
    else if(act==="detail") openDetail(id);
  });

  /* 长按整行 = 加入 / 移出手抄词库（480ms，移动超过 10px 视为滚动，取消） */
  let lpTimer=null, lpId=null, sx=0, sy=0;
  const cancelLp=()=>{ if(lpTimer){ clearTimeout(lpTimer); lpTimer=null; } lpId=null; };
  list.addEventListener("touchstart", e=>{
    const row=e.target.closest(".word-row.simple");
    if(!row) return;
    const t=e.touches[0]; sx=t.clientX; sy=t.clientY; lpId=row.dataset.id;
    cancelLp(); lpId=row.dataset.id;
    lpTimer=setTimeout(()=>{
      lpTimer=null;
      _lpSuppressUntil = Date.now()+900;
      try{ if(navigator.vibrate) navigator.vibrate(16); }catch(err){}
      toggleHandwrite(lpId);
    }, 480);
  }, {passive:true});
  list.addEventListener("touchmove", e=>{
    if(!lpTimer) return;
    const t=e.touches[0];
    if(Math.abs(t.clientX-sx)>10 || Math.abs(t.clientY-sy)>10) cancelLp();
  }, {passive:true});
  list.addEventListener("touchend", e=>{
    if(lpTimer){ cancelLp(); return; }
    if(Date.now() < _lpSuppressUntil){ e.preventDefault(); }
  }, {passive:false});
  list.addEventListener("touchcancel", cancelLp);
});'''
rep(old_ev, new_ev)

# ---------------- 6) addHandwrite 静默去重 + toggleHandwrite ----------------
rep('''function addHandwrite(id){
  const w=findWord(id); if(!w) return;
  if(handwrite.some(h=>String(h.id)===String(id))){ toast("该词已在手抄词库（设置 → 手抄词 可查看/导出）"); return; }
  const cn=hwCn({id:id, cn:(w.meanings&&w.meanings.length? w.meanings[0].text : "")});
  handwrite.push({ id: w.id, word: w.word, phonetic: w.phonetic||"", cn: cn, extraRows: 0 });
  saveData(); renderAll();
  toast("已加入手抄词库 ✍（设置 → 手抄词 可管理/导出打印表）");
}''',
'''function addHandwrite(id){
  const w=findWord(id); if(!w) return;
  if(handwrite.some(h=>String(h.id)===String(id))) return;   /* 已在库里，交给 toggleHandwrite */
  const cn=hwCn({id:id, cn:(w.meanings&&w.meanings.length? w.meanings[0].text : "")});
  handwrite.push({ id: w.id, word: w.word, phonetic: w.phonetic||"", cn: cn, extraRows: 0 });
  saveData(); renderAll();
  toast("已加入手抄词库 ✍ 长按可以再点一次取消");
}
/* 手抄词开关：点一下加入，再点一下移出（长按整行 / 详情页按钮都走这里） */
function toggleHandwrite(id){
  const w=findWord(id); if(!w) return;
  const i=handwrite.findIndex(h=>String(h.id)===String(id));
  if(i>=0){
    handwrite.splice(i,1);
    saveData(); renderAll();
    toast("已移出手抄词库");
  }else{
    addHandwrite(id);
  }
}''')

# ---------------- 7) 筛选条：加「熟记」 ----------------
rep('''  const favCnt=words.filter(w=>!w.archived && (w.mark||0)>0).length;
  html+='<button class="chip'+(currentBook==="fav"?" active":"")+'" data-b="fav">收藏 ('+favCnt+')</button>';''',
'''  const favCnt=words.filter(w=>!w.archived && (w.mark||0)>0).length;
  html+='<button class="chip'+(currentBook==="fav"?" active":"")+'" data-b="fav">收藏 ('+favCnt+')</button>';
  /* 「熟记」和「收藏」同级：它本来就是一个 archived 筛选，单独占一个底部 tab 太浪费 */
  const arcCnt=words.filter(w=>w.archived).length;
  html+='<button class="chip'+(currentBook==="archived"?" active":"")+'" data-b="archived">熟记 ('+arcCnt+')</button>';''')

# ---------------- 8) renderAllWords：熟记筛选 ----------------
rep('''  let arr=words.filter(w=>!w.archived);
  if(currentBook==="fav") arr=arr.filter(w=>(w.mark||0)>0);
  else if(currentBook!=="all") arr=arr.filter(w=>inBook(w,currentBook));''',
'''  let arr=words.filter(w=>!w.archived);
  if(currentBook==="fav") arr=arr.filter(w=>(w.mark||0)>0);
  else if(currentBook==="archived") arr=words.filter(w=>w.archived);
  else if(currentBook!=="all") arr=arr.filter(w=>inBook(w,currentBook));''')

rep('''  const shown=arr.slice(0, allShowCount);
  let html=shown.map(w=>wordRowHtml(w,{flags:false, cover:settings.coverChinese!==false, markCount:false})).join("");''',
'''  const shown=arr.slice(0, allShowCount);
  const isArc=currentBook==="archived";
  let html=shown.map(w=>wordRowHtml(w,{cover:settings.coverChinese!==false, recall:isArc})).join("");''')

rep('''  listEl.innerHTML = shown.length ? html :
    (currentBook==="fav"
      ? '<div class="empty"><div class="big">·</div><p>还没有收藏的单词。<br>在卡片上点「收藏」，词就收进这里。</p></div>'
      : '<div class="empty"><div class="big">·</div><p>这里还没有单词。<br>去「导入词书」添加。</p></div>');''',
'''  listEl.innerHTML = shown.length ? html :
    (currentBook==="fav"
      ? '<div class="empty"><div class="big">·</div><p>还没有收藏的单词。<br>在卡片上点「收藏」，词就收进这里。</p></div>'
      : currentBook==="archived"
      ? '<div class="empty"><div class="big">✓</div><p>熟记词库是空的。<br>在卡片上点「已熟」把吃透的词归档到这里。</p></div>'
      : '<div class="empty"><div class="big">·</div><p>这里还没有单词。<br>去「导入词书」添加。</p></div>');''')

# ---------------- 9) renderArchived → 统计 + 详情 ----------------
old_arch = '''function renderArchived(){
  const arr=words.filter(w=>w.archived);
  document.getElementById("archivedList").innerHTML = arr.length ? arr.map(w=>wordRowHtml(w,{flags:true, cover:settings.coverChinese!==false, recall:true})).join("") :
    '<div class="empty"><div class="big">✓</div><p>熟记词库是空的。<br>点单词上的「熟记归档」，把吃透的词移到这里，随时可召回。</p></div>';
  requestAnimationFrame(()=>{ try{ fitWordTexts(document.getElementById("archivedList")); }catch(e){} });
}'''

new_stats = '''/* ================= 学习统计 ================= */
function dayKey(ts){
  const d=new Date(ts||Date.now());
  return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
}
/* 每答一次记一笔（ok=认识 ng=回炉；nw=当天新学的词） */
function bumpStat(kind, isNew){
  if(!studyStats.days) studyStats.days={};
  const k=dayKey();
  const d=studyStats.days[k]||(studyStats.days[k]={ok:0,ng:0,nw:0});
  if(kind==="ok") d.ok=(d.ok||0)+1; else d.ng=(d.ng||0)+1;
  if(isNew) d.nw=(d.nw||0)+1;
  saveData();
}
function statGet(k){ const d=studyStats.days&&studyStats.days[k]; return d?{ok:d.ok||0,ng:d.ng||0,nw:d.nw||0}:{ok:0,ng:0,nw:0}; }
function statSum(keys){
  let ok=0,ng=0,nw=0;
  keys.forEach(k=>{ const d=statGet(k); ok+=d.ok; ng+=d.ng; nw+=d.nw; });
  return {ok,ng,nw,total:ok+ng};
}
function lastDays(n){
  const out=[];
  for(let i=n-1;i>=0;i--){
    const dt=new Date(); dt.setHours(0,0,0,0); dt.setDate(dt.getDate()-i);
    out.push(dayKey(dt.getTime()));
  }
  return out;
}
function renderStats(){
  const wrap=document.getElementById("statsWrap");
  if(!wrap) return;
  const keys14=lastDays(14), keys7=keys14.slice(7);
  const t=statGet(dayKey());
  const w=statSum(keys7);
  const all=statSum(Object.keys(studyStats.days||{}));
  /* 连续打卡：从今天往回数，今天还没开始不算断 */
  let streak=0;
  for(let i=0;i<730;i++){
    const dt=new Date(); dt.setHours(0,0,0,0); dt.setDate(dt.getDate()-i);
    const d=statGet(dayKey(dt.getTime()));
    if(d.ok+d.ng>0) streak++;
    else if(i===0) continue;
    else break;
  }
  const maxV=Math.max(1, ...keys14.map(k=>{ const d=statGet(k); return d.ok+d.ng; }));
  const bars=keys14.map(k=>{
    const d=statGet(k), v=d.ok+d.ng;
    const h=Math.round(v/maxV*100);
    const isToday=k===dayKey();
    return '<div class="st-bar'+(v?"":" zero")+(isToday?" today":"")+'" title="'+k+' · '+(v?v+" 次":"没学")+'">'
      +'<u>'+(v?v:"")+'</u>'
      +'<i style="height:'+(v?Math.max(6,h):3)+'%"></i>'
    +'</div>';
  }).join("");
  const xs=keys14.map(k=>'<span>'+(k.slice(8).replace(/^0/,""))+'</span>').join("");
  /* 掌握分布 */
  const live=words.filter(w=>!w.archived);
  const nTodo=live.filter(w=>!w.learnedAt).length;
  const nLearn=live.filter(w=>w.learnedAt && (w.stage||0)<7).length;
  const nDone=live.filter(w=>w.learnedAt && (w.stage||0)>=7).length;
  const nArch=words.filter(w=>w.archived).length;
  const nMark=live.filter(w=>(w.mark||0)>0).length;
  const tot=Math.max(1,nTodo+nLearn+nDone+nArch);
  const dist=[
    ["待学",nTodo,"#B9AE95"],
    ["学习中",nLearn,"#E0A54B"],
    ["已记熟",nDone,"#74B06A"],
    ["已归档",nArch,"#8FA8C4"]
  ].map(([lbl,n,c])=>'<div class="st-row"><span class="lbl">'+lbl+'</span>'
    +'<span class="track"><i style="width:'+Math.round(n/tot*100)+'%;background:'+c+'"></i></span>'
    +'<span class="num">'+n.toLocaleString()+'</span></div>').join("");

  wrap.innerHTML=
    '<div class="st-hero">'
      +'<div class="st-cell hi"><div class="n">'+(t.ok+t.ng)+'<small>次</small></div><div class="k">今日</div></div>'
      +'<div class="st-cell"><div class="n">'+w.total+'<small>次</small></div><div class="k">近 7 天</div></div>'
      +'<div class="st-cell"><div class="n">'+all.total+'<small>次</small></div><div class="k">累计</div></div>'
    +'</div>'
    +'<div class="st-panel">'
      +'<div class="st-h"><b>最近 14 天</b><span>每天答过的次数</span></div>'
      +'<div class="st-chart">'+bars+'</div>'
      +'<div class="st-x">'+xs+'</div>'
    +'</div>'
    +'<div class="st-panel">'
      +'<div class="st-h"><b>连续学习</b><span>今天答一题就算续上</span></div>'
      +'<div class="st-streak"><div class="big">'+streak+'</div>'
        +'<div class="txt">天<br>'+(streak>=7?"保持住，这个长度已经开始起作用了":"每天几分钟就够，别断")+'</div></div>'
    +'</div>'
    +'<div class="st-panel">'
      +'<div class="st-h"><b>词库掌握情况</b><span>共 '+tot.toLocaleString()+' 词</span></div>'
      +dist
      +'<div class="st-row"><span class="lbl">收藏</span><span class="track"><i style="width:'+Math.round(nMark/tot*100)+'%;background:#D9882A"></i></span><span class="num">'+nMark.toLocaleString()+'</span></div>'
    +'</div>'
    +'<div class="st-panel" style="text-align:center;color:var(--ink-soft);font-size:11px;line-height:1.7;">'
      +'统计从这一版开始记录。<br>之前的进度还在，只是没有按天留底。'
    +'</div>';
}

/* ================= 单词详情 ================= */
let detailId=null;
function openDetail(id){
  detailId=String(id);
  location.hash="#/detail?id="+encodeURIComponent(String(id));
  if((location.hash.split("?")[0])==="#/detail") renderDetail();
}
function renderDetail(){
  const wrap=document.getElementById("detailWrap");
  if(!wrap) return;
  const q=(location.hash.split("?")[1]||"");
  const m=q.match(/id=([^&]+)/);
  let id=m?decodeURIComponent(m[1]):detailId;
  const w=id?findWord(id):null;
  if(!w){
    wrap.innerHTML='<div class="empty"><div class="big">·</div><p>找不到这个单词。<br>可能已从词库里移除。</p></div>';
    return;
  }
  detailId=String(w.id);
  const hw=handwrite.some(h=>String(h.id)===String(w.id));
  const bookName={gk:"高考 3500",cet4:"四级",cet6:"六级",ky:"考研",top2w:"高频词"};
  const tags=(Array.isArray(w.bookIds)?w.bookIds:[w.bookId]).map(t=>bookName[t]).filter(Boolean);
  const means=(w.meanings||[]).map(mi=>'<div class="dt-mean">'
      +(mi.pos?'<b class="pos">'+escHtml(mi.pos)+'</b>':'')+escHtml(mi.text)+'</div>').join("")
    || '<div class="dt-mean">（这个词还没有释义，可以在「导入词书」里补）</div>';
  wrap.innerHTML=
     '<div class="dt-head"><div class="dt-word">'+escHtml(w.word)+'</div>'
     +(fmtPhonetic(w.phonetic)?'<div class="dt-phon">'+escHtml(fmtPhonetic(w.phonetic))+'</div>':'')
     +'</div>'
    +'<div class="dt-means">'+means+'</div>'
    +'<div class="dt-meta">'
      +tags.map(t=>'<span class="dt-tag">'+t+'</span>').join("")
      +(w.learnedAt?'<span class="dt-tag">已学 · L'+(w.stage||0)+'</span>':'<span class="dt-tag">未学</span>')
      +(w.reviewCount?'<span class="dt-tag">复习 '+w.reviewCount+' 次</span>':'')
      +(w.archived?'<span class="dt-tag">已归档</span>':'')
    +'</div>'
    +'<div class="dt-acts">'
      +'<button class="btn" data-dact="speak">朗读</button>'
      +'<button class="btn" data-dact="fav">'+(w.mark>0?'取消收藏':'收藏')+'</button>'
      +'<button class="btn" data-dact="hw">'+(hw?'移出手抄':'加入手抄')+'</button>'
    +'</div>'
    +'<div style="text-align:center;margin-top:20px;">'
      +'<button class="btn" data-dact="back">返回</button>'
    +'</div>';
  wrap.querySelectorAll("[data-dact]").forEach(b=>{
    b.onclick=()=>{
      const a=b.dataset.dact;
      if(a==="speak") speakWord(w);
      else if(a==="fav"){ cycleMark(w.id); renderDetail(); }
      else if(a==="hw"){ toggleHandwrite(w.id); renderDetail(); }
      else if(a==="back"){ if(history.length>1) history.back(); else location.hash="#/all"; }
    };
  });
}'''
rep(old_arch, new_stats)

# ---------------- 10) 路由 ----------------
rep('''  const view=(h.replace("#/","")||"home").split("?")[0];
  document.querySelectorAll(".view").forEach(v=>v.classList.remove("active"));''',
'''  let view=(h.replace("#/","")||"home").split("?")[0];
  /* 熟记库已并进「全部单词」的筛选条，老链接自动转到那个筛选 */
  if(view==="archived"){ currentBook="archived"; view="all"; }
  document.querySelectorAll(".view").forEach(v=>v.classList.remove("active"));''')

rep('''  else if(view==="archived") renderArchived();''',
'''  else if(view==="stats") renderStats();
  else if(view==="detail") renderDetail();''')

# ---------------- 11) applyTheme：状态栏跟着走 ----------------
rep('''function applyTheme(){
  const dark = settings.theme!=="light";
  document.body.classList.toggle("theme-dark", dark);
  document.body.classList.toggle("theme-light", !dark);
  const b=document.getElementById("mhTheme");
  if(b) b.innerHTML = dark ? ICON_SUN : ICON_MOON;
}''',
'''function applyTheme(){
  const dark = settings.theme!=="light";
  document.body.classList.toggle("theme-dark", dark);
  document.body.classList.toggle("theme-light", !dark);
  const b=document.getElementById("mhTheme");
  if(b) b.innerHTML = dark ? ICON_SUN : ICON_MOON;
  /* 状态栏 / 导航栏：壳工程里写死了浅色 #EFE7D2，深色主题下顶部会留一条奶白，
     这里通过 JS 桥让原生跟着换（没有桥就静默跳过，浏览器里跑也不报错） */
  try{
    if(window.WNBars && window.WNBars.setTheme) window.WNBars.setTheme(dark?"dark":"light");
  }catch(e){}
}''')

# ---------------- 12) 粒子 ----------------
rep('''function fxSlash(stage, r, ang, len){''',
'''/* 刀口粒子：沿切线撒一溜亮点，向两侧飞散。
   「切割」那一下之所以爽，就是因为有碎屑跟着刀锋崩出去（水果忍者）。 */
function fxSparks(stage, r, ang, n){
  const cx=r.l+r.w/2, cy=r.t+r.h/2;
  const rad=ang*Math.PI/180;
  const ux=Math.cos(rad), uy=Math.sin(rad);   /* 沿刀口 */
  const nx=-uy, ny=ux;                        /* 刀口法向 */
  const L=Math.hypot(r.w,r.h)*0.46;
  n=n||20;
  for(let i=0;i<n;i++){
    const t=Math.random()*2-1;                /* -1..1 沿刀口的位置 */
    const px=cx+ux*L*t, py=cy+uy*L*t;
    const sz=(1.6+Math.random()*3.6).toFixed(1);
    const el=document.createElement("div");
    el.className="fxspark";
    el.style.width=sz+"px"; el.style.height=sz+"px";
    el.style.left=px+"px"; el.style.top=py+"px";
    el.style.marginLeft=(-sz/2)+"px"; el.style.marginTop=(-sz/2)+"px";
    stage.appendChild(el);
    const side=Math.random()<0.5?-1:1;
    const spd=(30+Math.abs(t)*70)*(0.6+Math.random()*0.9);
    const dx=nx*side*spd + ux*spd*0.5*(t>0?1:-1);
    const dy=ny*side*spd + uy*spd*0.5*(t>0?1:-1) + 30;
    fxAnim(el,[{transform:"translate(0,0) scale(1)",opacity:1},
      {transform:"translate("+dx.toFixed(1)+"px,"+dy.toFixed(1)+"px) scale(.35)",opacity:0}],
      {duration:300+Math.random()*280,easing:"cubic-bezier(.12,.72,.42,1)",delay:Math.random()*50});
  }
}
function fxSlash(stage, r, ang, len){''')

# split：加粒子
rep('''   const a2=fxAnim(top,[{transform:"none",opacity:1},{transform:"translate(9px,-9px)"},
     {transform:"translate(38%,-38%) rotate(-4deg)",opacity:0}],
     {duration:320,easing:"cubic-bezier(.3,.7,.4,1)",offset:[0,.18,1],delay:45});''',
'''   fxSparks(ctx.stage,r,g.ang,24);
   const a2=fxAnim(top,[{transform:"none",opacity:1},{transform:"translate(9px,-9px)"},
     {transform:"translate(38%,-38%) rotate(-4deg)",opacity:0}],
     {duration:320,easing:"cubic-bezier(.3,.7,.4,1)",offset:[0,.18,1],delay:45});''')

# sword：加粒子（更少更利落）
rep('''   const a2=fxAnim(top,[{transform:"none",opacity:1},
     {transform:"translate(5px,-5px) rotate(-.5deg)"},''',
'''   fxSparks(ctx.stage,r,g.ang,16);
   const a2=fxAnim(top,[{transform:"none",opacity:1},
     {transform:"translate(5px,-5px) rotate(-.5deg)"},''')

# 清理时也要收粒子
rep('''  stage.querySelectorAll(".fxcard,.fxcut,.fxfrag,.fxflash").forEach(n=>{ try{ n.remove(); }catch(e){} });''',
'''  stage.querySelectorAll(".fxcard,.fxcut,.fxfrag,.fxflash,.fxspark").forEach(n=>{ try{ n.remove(); }catch(e){} });''')

# ---------------- 13) A4 长词 ----------------
rep('''  handwrite.forEach(h=>{
    /* 长单词自动缩字号，保证完整显示且列宽不变 */
    const l=h.word.length;
    const fs=l>12?0.95 : l>9?1.15 : 1.5;''',
'''  /* 英文列可用宽度约 10.4vw（列 12.4vw 减左右内边距）。
     普通词 1.5vw；长词先按字符数往下缩；缩到 0.9vw 还塞不下，
     就把「英文」这一栏整体放宽到 1.25 倍（15.5vw），中文列让 1vw——版式不变，只动列宽。 */
  let wideEn=false;
  handwrite.forEach(h=>{
    const l=Math.max(1,h.word.length);
    const need=(10.4/(l*0.54));
    if(need < 0.9) wideEn=true;
    const fs=Math.min(1.5, Math.max(0.9, need)).toFixed(2);''')

rep('''  box.innerHTML='<div class="a4-paper"><table>'+rows.join("")+'</table></div>';
}''',
'''  box.innerHTML='<div class="a4-paper"><table'+(wideEn?' class="wide-en"':'')+'>'+rows.join("")+'</table></div>';
}''')

# 空态文案
rep('''还没有手抄词。<br>在「今日学习 / 全部单词」里点击单词行的「⊕ 手抄」按钮加入。''',
'''还没有手抄词。<br>在「全部单词」里<b>长按</b>任意一行即可加入／取消。''', 2)

# ---------------- 14) 统计打点 ----------------
rep('''  if(wasFirst){
    /* 新词首次学完 → 进入 L0，等 1 小时（第 2 次接触） */
    w.nextReviewAt=now+INTERVALS[0];''',
'''  bumpStat("ok", wasFirst);
  if(wasFirst){
    /* 新词首次学完 → 进入 L0，等 1 小时（第 2 次接触） */
    w.nextReviewAt=now+INTERVALS[0];''')

rep('''  w.lastResultAt=Date.now();
  w.markAt=Date.now();
  saveData(); renderAll();''',
'''  w.lastResultAt=Date.now();
  w.markAt=Date.now();
  bumpStat("ng", false);
  saveData(); renderAll();''')

# ---------------- 15) 设置页：词书卡数量 + 剔除胶囊 ----------------
rep('''  const bookSeg=document.getElementById("bookSeg");
  if(bookSeg){
    bookSeg.querySelectorAll("button").forEach(b=>b.classList.toggle("active", b.dataset.v===settings.book));''',
'''  const bookSeg=document.getElementById("bookSeg");
  if(bookSeg){
    bookSeg.querySelectorAll("button").forEach(b=>b.classList.toggle("active", b.dataset.v===settings.book));
    /* 每本书实际可学词量：删过废词之后数字会变，这里实时算，别再显示硬编码的 3500 */
    const cntMap={};
    words.forEach(w=>{
      if(w.archived) return;
      (Array.isArray(w.bookIds)?w.bookIds:[w.bookId]).forEach(t=>{ cntMap[t]=(cntMap[t]||0)+1; });
    });
    bookSeg.querySelectorAll(".bc-c").forEach(el=>{
      const k=el.dataset.cnt;
      const n = k==="top2w" ? words.filter(w=>!w.archived).length : (cntMap[k]||0);
      el.textContent = n.toLocaleString()+" 词";
    });''')

open(P, 'w', encoding='utf-8').write(s)
print('OK  %d 处替换，文件 %d 字符（原 %d）' % (n_rep, len(s), len(orig)))
