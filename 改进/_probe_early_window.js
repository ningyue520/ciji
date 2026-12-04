/* 2026-11-29 规则 v1.0 · P7 验收探针：提前复习的窗口与池子
   期望值来自 唯一规则/规则_现行版.md 9.9：
     「只在 1 小时档做完 3 小时后、距 5 小时档还剩 2 小时那个窗口出现。」
     「只提前 5 小时档，池子只放这批里还没到点的 L2；L3+ 和检验词都不进来。」
   跑法：cd 改进 && node _shot_eval.js "D:/软件实现/单词记忆软件/下方中文释义版/源码/词记主程序.html" 420 900 _r_probe_early_window.png 1 - - _probe_early_window.js 5000 */
(function(){
  var out={}, errs=[];
  function ok(name,cond,detail){ out[name]=cond?true:(detail===undefined?"FAIL":String(detail)); if(!cond) errs.push(name); }
  var H=3600e3, D=86400e3;
  var realNow=Date.now, realWords=words, realSettings=JSON.stringify(settings), realPlan=planAllWords;
  var T=0, seq=0;

  try{
    saveData=function(){}; toast=function(){}; renderAll=function(){}; renderDeck=function(){};
    renderStartPanel=function(){}; renderAllViews=function(){}; updateMobileHeader=function(){};
    syncUndoBtns=function(){}; bumpStat=function(){}; pushUndo=function(){};
  }catch(e){ errs.push("桩函数安装失败:"+e); }

  function mk(o){
    var w={id:"_pew_"+(++seq), bookIds:["cet6"], word:"pew"+seq, phonetic:"",
      meanings:[{pos:"n.",text:"探针"}], freq:seq, mark:0, stage:0, nextReviewAt:null, reviewCount:1,
      lapseStreak:0, okAt:T, lapseStage:0, relearnOk:0, inspBase:0, inspFail:0, inspStep:0,
      l1Miss:0, lapseTotal:0, archived:false, createdAt:T-30*D, learnedAt:T-30*D, lastResultAt:T-30*D};
    for(var k in o) w[k]=o[k];
    return w;
  }
  function makeSession(list){
    mSessionActive=true;
    mQueue=list.slice();
    mKeyOf=new Map(); mBatchBase=new Map(); mNoSettle=new Set();
  }
  function answer(w,kind){
    T+=60e3;
    if(kind==="ng") forgetWord(w.id); else knowWord(w.id);
    var i=mQueue.findIndex(function(x){return String(x.id)===String(w.id);});
    if(i>=0) mQueue.splice(i,1);
    settleBatch(w.id);
  }
  function pool(){ return earlyReviewPool(); }

  try{
    var t0=dayStartOf(realNow());
    T=t0+9*H;
    Date.now=function(){ return T; };
    settings.studyMode="word";
    settings.resetDay=String(t0);

    /* ---------- A. 造一批 20 个新词，分两轮答完 ---------- */
    var fresh=[];
    for(var i=0;i<20;i++) fresh.push(mk({stage:0, learnedAt:T, lastResultAt:null, nextReviewAt:T, okAt:null}));
    words=fresh.slice();
    planAllWords=function(){ return words; };

    /* 第 1 轮：新词 → 等 1 小时 */
    makeSession(fresh);
    fresh.forEach(function(w){ answer(w,"ok"); });
    var at1=fresh[0].nextReviewAt;
    ok("A 新词答完：整批一个 1 小时时刻", fresh.every(function(w){return w.nextReviewAt===at1;}), at1);

    /* 1 小时轮之前：没有提前复习 */
    T=at1-H;
    ok("A 1 小时轮还没到：没有提前复习", pool().length===0, pool().length);

    /* 第 2 轮：1 小时档 → 等 5 小时、L2 */
    T=at1;
    makeSession(fresh);
    fresh.forEach(function(w){ answer(w,"ok"); });
    var anchor=T;                       /* 1 小时轮最后一张答完的时刻 */
    var r5=fresh[0].nextReviewAt;
    ok("A 1 小时轮答完：整批升 L2", fresh.every(function(w){return (w.stage|0)===1;}), fresh[0].stage);
    ok("A 1 小时轮答完：整批一个 5 小时时刻", fresh.every(function(w){return w.nextReviewAt===r5;}));

    /* ---------- B. 窗口边界 ---------- */
    T=anchor+2*H;
    ok("B +2 小时：没有按钮", pool().length===0, pool().length);
    T=anchor+3*H;
    ok("B +3 小时：出现，20 个", pool().length===20, pool().length);
    T=anchor+4*H+59*60e3;
    ok("B +4h59：仍有 20 个", pool().length===20, pool().length);
    T=anchor+5*H;
    ok("B +5 小时：窗口关闭（已到点进 5 小时轮）", pool().length===0, pool().length);

    /* ---------- C. 池子只放 L2 ---------- */
    var l3=[];
    for(i=0;i<3;i++) l3.push(mk({stage:2, learnedAt:t0, lastResultAt:anchor, nextReviewAt:r5, okAt:anchor}));
    words=fresh.concat(l3);
    T=anchor+3*H+60e3;
    var p=pool();
    ok("C 池子 20 个，不含 L3", p.length===20, p.length);
    ok("C 池子里没有 stage2 的词", p.every(function(w){return (w.stage|0)===1;}), "混进了高档词");

    /* ---------- D. 检验词不进提前复习 ---------- */
    var insp=mk({stage:4, inspBase:4, inspStep:1, learnedAt:t0, lastResultAt:anchor, nextReviewAt:r5, okAt:anchor});
    words=fresh.concat(l3, [insp]);
    T=anchor+3*H+60e3;
    var p2=pool();
    ok("D 检验词不进池子", p2.indexOf(insp)<0 && p2.length===20, p2.length);

    /* ---------- E. 1 小时轮没做完：窗口不开 ---------- */
    /* 20 个词里只有 10 个升了 L2，另外 10 个还卡在等 1 小时 */
    var half=fresh.map(function(w,i){
      if(i<10) return w;
      var x=Object.assign({},w); x.stage=0; return x;
    });
    words=half.slice();
    T=anchor+3*H;
    ok("E 1 小时轮只做了一半：不给提前复习", pool().length===0, pool().length);

    /* ---------- F. 没有今天新词：没有窗口 ---------- */
    var old=[];
    for(i=0;i<5;i++) old.push(mk({stage:1, learnedAt:t0-10*D, lastResultAt:anchor, nextReviewAt:r5, okAt:anchor}));
    words=old.slice();
    T=anchor+3*H;
    ok("F 今天没新词：没有提前复习", pool().length===0, pool().length);

  }catch(e){
    errs.push("异常:"+(e&&e.stack||e)); out["异常"]=String(e&&e.stack||e);
  }finally{
    Date.now=realNow; words=realWords; planAllWords=realPlan;
    try{ settings=JSON.parse(realSettings); }catch(e2){}
    out._errs=errs;
    return out;
  }
})();
