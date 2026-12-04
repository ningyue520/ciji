/* 2026-12-01 规则 v1.5 · P17 验收探针：20 格三行各算各的
   规则依据（7.2）：每一行右边各有一排 20 格，三行各算各的；
     遗留分母 = 当天首次遗留数、新词分母 = 今天要记的新词总数、到期分母 = 这一场总数。
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_home_cells.png 1 - - _probe_home_cells.js 5000 */
(function(){
  var out={}, errs=[];
  function ok(n,c,d){ out[n]=c?true:(d===undefined?"FAIL":String(d)); if(!c) errs.push(n); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings), seq=0, T=0;

  function mk(o){
    var w={id:"_hc_"+(_hct=++seq), bookIds:["cet6"], word:"hc"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  var _hct=0;
  function paint(){
    document.querySelectorAll(".view").forEach(function(v){ v.classList.remove("active"); });
    var vh=document.getElementById("view-home")||document.getElementById("view-today");
    if(vh) vh.classList.add("active");
    try{ renderStartPanel(); }catch(e){ errs.push("渲染:"+e); }
  }
  function rowCells(kind){
    var it=document.querySelector('.sp2-item[data-tk="'+kind+'"]');
    if(!it) return -1;
    return it.querySelectorAll(".sp2-cells i.on").length;
  }
  function rowText(kind){
    var it=document.querySelector('.sp2-item[data-tk="'+kind+'"]');
    if(!it) return "(不画)";
    return it.querySelector(".sp2-v").textContent;
  }

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderAllViews=function(){}; updateMobileHeader=function(){}; syncUndoBtns=function(){};
    bumpStat=function(){}; pushUndo=function(){};
    ensureDailyNew=function(){}; ensurePhDaily=function(){};
  }catch(e){ errs.push("桩:"+e); }

  try{
    T=dayStartOf(realNow())+15*H;
    Date.now=function(){ return T; };
    settings.resetDay=""; settings.stage2OpenAt=0; settings.studyMode="word";
    settings.dailyQuota={d:String(todayStart()),baseM:0};
    planAllWords=function(){ return words; };

    /* ============ A. 三行都有货、分母各不相同 → 三行格数不一样 ============ */
    var carry=[], fresh=[], due=[], i;
    for(i=0;i<10;i++) carry.push(mk({stage:3, learnedAt:T-20*D, lastResultAt:T-5*D, nextReviewAt:T-2*D, okAt:T-5*D}));
    for(i=0;i<10;i++) fresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    /* 用「检验第 1 步」当到期货：它不受三道门约束，能和新词同时在首页出现。
       （段一不行——新词没答完时段一门是关的，这是规则 4.2 的另一条，别混。） */
    for(i=0;i<2;i++) due.push(mk({stage:3, learnedAt:T-10*D, lastResultAt:T-10*D,
      nextReviewAt:T-2*H, okAt:T-10*D, inspBase:3, inspStep:0, inspFail:0}));
    words=carry.concat(fresh, due);
    /* 手动把三个分母摆成 10 / 20 / 5，看格数是不是各按各的算 */
    settings.segDenom={d:String(todayStart()), carry:10, fresh:20, s1:5};

    paint();
    var c1=rowCells("carry"), c2=rowCells("new"), c3=rowCells("review");
    ok("A 遗留 10/10 → 20 格", c1===20, c1+" 格（"+rowText("carry")+"）");
    ok("A 新词 10/20 → 10 格", c2===10, c2+" 格（"+rowText("new")+"）");
    ok("A 到期 2/5 → 8 格", c3===8, c3+" 格（"+rowText("review")+"）");
    ok("A 三行格数不一样（不再共用一个长度）", !(c1===c2 && c2===c3), c1+"/"+c2+"/"+c3);

    /* ============ B. 到期那一行清空 → 整行不画（连格子消失） ============ */
    due.forEach(function(w){ w.stage=3; w.nextReviewAt=dueDayAt(T,2); });
    paint();
    ok("B 到期行清空 → 整行不画", rowCells("review")===-1, rowCells("review"));
    ok("B 另外两行照旧", rowCells("carry")===20 && rowCells("new")===10,
       rowCells("carry")+"/"+rowCells("new"));

    /* ============ C. 答掉一半 → 格数减、分母不动 ============ */
    carry.slice(0,5).forEach(function(w){ w.stage=4; w.nextReviewAt=dueDayAt(T,6); });
    paint();
    ok("C 遗留 5/10 → 10 格", rowCells("carry")===10, rowCells("carry"));
    ok("C 分母没跟着缩（仍是 10）", rowText("carry")==="5", rowText("carry")+"（分数行只显示分子）");

    /* ============ C2. DOM 结构：格子必须真的并排 ============
       2026-12-01 抓到过一个隐藏很久的 bug：条件为假时生成 '<i</i>'（少 '>'），
       浏览器容错把后面全当属性吞掉，20 个格子叠成一块。
       只数 i.on 的数量是发现不了的 —— 必须量宽度。 */
    (function(){
      var c=document.querySelector('.sp2-item[data-tk="carry"] .sp2-cells');
      if(!c){ ok("C2 找到格子容器", false, "没找到"); return; }
      var is=c.querySelectorAll("i");
      var cw=c.getBoundingClientRect().width;
      var w0=is[0]?is[0].getBoundingClientRect().width:0;
      ok("C2 20 个格子元素都在", is.length===20, is.length);
      ok("C2 每格并排（宽度远小于整条，没被撑成一块）",
         w0>0 && w0 < cw/8, w0.toFixed(1)+"px，整条 "+cw.toFixed(1)+"px");
    })();

    /* ============ D. 分母只增不减：门开、段一加进来时同步加 ============ */
    /* 造：新词答完 → 段一开门，10 个段一加进「到期复习」 */
    fresh.forEach(function(w){ w.lastResultAt=T-H; w.nextReviewAt=T+H; });
    var seg1=[];
    for(i=0;i<10;i++) seg1.push(mk({stage:2, learnedAt:T-10*D, lastResultAt:T-10*D, nextReviewAt:T-2*H, okAt:T-10*D}));
    words=carry.concat(fresh, seg1);
    settings.segDenom={d:String(todayStart()), carry:10, fresh:20, s1:0};
    paint();
    ok("D 段一开门 10 个 → 到期行出现", rowCells("review")>0, rowCells("review"));
    ok("D 到期 10/10 → 20 格", rowCells("review")===20, rowCells("review")+" 格");

    /* ============ E. 跨天重置：分母不沿用昨天的 ============ */
    settings.segDenom={d:"1999-01-01", carry:99, fresh:99, s1:99};
    /* 用 carry 里「没被 C 段答掉」的那 5 个（下标 5 起） + 2 个段一 */
    words=carry.slice(5).concat(seg1.slice(0,2));
    paint();
    ok("E 跨天 → 遗留分母按今天实际 5/5 算（满格）", rowCells("carry")===20, rowCells("carry"));
    ok("E 跨天 → 到期分母按今天实际 2/2 算（满格）", rowCells("review")===20, rowCells("review"));

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs; out._pass=(errs.length===0);
    return out;
  }
})();
